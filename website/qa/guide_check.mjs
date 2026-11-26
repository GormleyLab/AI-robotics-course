// Checks every page of the guides that have no TA review (src/lib/guides.mjs), in an installed
// browser, against a running preview or the live site. Takes screenshots into qa/out/.
//
//   node qa/guide_check.mjs [base-url, default the local preview]
//
// The browser is Microsoft Edge, or the one named in QA_CHANNEL (QA_CHANNEL=chrome). It has to
// be an installed one: Playwright's own Chromium can't play the animations (no H.264).
// Exits non-zero on any failed check, console error, broken picture or dead link.
import { chromium } from "playwright";
import fs from "node:fs";
import { guides } from "../src/lib/guides.mjs";

const base = (process.argv[2] ?? "http://127.0.0.1:4321/AI-robotics-course").replace(/\/$/, "");
const site = new URL(base).pathname + "/";
const out = new URL("./out/", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
fs.mkdirSync(out, { recursive: true });

const failures = [];
const check = (ok, what) => {
  console.log(`${ok ? "ok  " : "FAIL"} ${what}`);
  if (!ok) failures.push(what);
};

const browser = await chromium.launch({ channel: process.env.QA_CHANNEL ?? "msedge" });
const open = async (options) => {
  const context = await browser.newContext({ baseURL: base, ...options });
  await context.addInitScript(() => localStorage.setItem("spr-gate", "ok")); // past the class gate
  const page = await context.newPage();
  page.on("console", (m) => { if (m.type() === "error") failures.push(`console: ${m.text()} (${page.url()})`); });
  page.on("pageerror", (e) => failures.push(`page error: ${e.message} (${page.url()})`));
  return page;
};
const goto = async (page, url) => {
  const answer = await page.goto(url);
  await page.evaluate(() => { document.documentElement.style.scrollBehavior = "auto"; });
  return answer;
};

const desktop = await open({ viewport: { width: 1360, height: 900 }, permissions: ["clipboard-read", "clipboard-write"] });
const still = await open({ viewport: { width: 1360, height: 900 }, reducedMotion: "reduce" });
const phone = await open({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });

const playing = (v) => !v.paused && v.currentTime > 0 && v.videoWidth > 0;
const crossLinks = new Set();
let videos = 0;
let blocks = 0;

for (const guide of Object.values(guides).filter((g) => !g.review)) {
  const pages = [{ name: `${guide.route} overview`, url: `${base}/${guide.route}/` },
    ...guide.chapters.map((c) => ({ name: `${guide.route}/${c.slug}`, url: `${base}/${guide.route}/${c.slug}/`, chapter: c }))];

  for (const { name, url, chapter } of pages) {
    const answer = await goto(desktop, url);
    check(answer.ok(), `${name}: the page opens`);
    if (!answer.ok()) continue;
    check(!(await desktop.locator("[data-review-slot], #review-download").count()), `${name}: no review forms or review bar`);
    check(!(await desktop.locator("article h1").count()), `${name}: the title block is gone`);
    if (chapter) {
      const marked = await desktop.locator('nav[aria-label="Guide contents"] a[aria-current="page"]').textContent();
      check(marked === `${chapter.number}. ${chapter.title}`, `${name}: the sidebar marks the current chapter`);
    }

    // Pictures.
    const images = desktop.locator("article img");
    const count = await images.count();
    for (let i = 0; i < count; i++) await images.nth(i).scrollIntoViewIfNeeded();
    await desktop.waitForLoadState("networkidle");
    const broken = await images.evaluateAll((all) => all.filter((i) => !i.complete || !i.naturalWidth).map((i) => i.src));
    check(broken.length === 0, `${name}: all pictures load (${count}, broken ${broken.length})`);

    // Links: in the page, in the sidebar and in the header.
    const hrefs = await desktop.locator("header a, aside a, main a").evaluateAll((all) => all.map((a) => a.getAttribute("href")));
    hrefs.filter((h) => h.startsWith(site)).forEach((h) => crossLinks.add(h));
    const local = hrefs.filter((h) => !/^(https?:|mailto:|#)/.test(h) && !h.startsWith(site));
    check(local.length === 0, `${name}: no link points at a file the site doesn't have (${local.join(", ")})`);
    const missing = [];
    for (const h of new Set(hrefs.filter((x) => x.startsWith("#")))) {
      if (await desktop.locator(`main [id="${h.slice(1)}"]`).count() !== 1) missing.push(h);
    }
    check(missing.length === 0, `${name}: every anchor on the page exists (${missing.join(", ")})`);

    // Code blocks: styled as blocks, each with a Copy button that copies the code exactly.
    const code = await desktop.locator("article pre").evaluateAll((all) => all.map((pre) => {
      const inner = getComputedStyle(pre.querySelector("code"));
      return {
        plain: inner.backgroundColor === "rgba(0, 0, 0, 0)" && inner.paddingLeft === "0px",
        scrolls: getComputedStyle(pre).overflowX === "auto",
        button: pre.parentElement.matches("div.code") && pre.parentElement.querySelectorAll("button[data-copy]").length === 1,
      };
    }));
    blocks += code.length;
    if (code.length) {
      check(code.every((c) => c.plain), `${name}: code in a block has no inline-code background`);
      check(code.every((c) => c.scrolls), `${name}: long lines scroll inside the block`);
      check(code.every((c) => c.button), `${name}: every code block has a Copy button (${code.length})`);
      const wrong = [];
      for (const block of await desktop.locator("article div.code").all()) {
        await block.scrollIntoViewIfNeeded();
        await block.hover();
        await block.locator("button[data-copy]").click();
        const copied = await desktop.evaluate(() => navigator.clipboard.readText());
        if (copied !== await block.locator("pre code").evaluate((c) => c.textContent)) wrong.push(copied.slice(0, 40));
      }
      check(wrong.length === 0, `${name}: Copy puts exactly the code on the clipboard (${wrong.join(" | ")})`);
      const last = desktop.locator("article div.code button[data-copy]").last();
      check(await last.textContent() === "Copied", `${name}: the button says Copied`);
      await desktop.waitForFunction((b) => b.textContent === "Copy", await last.elementHandle(), { timeout: 4000 }).then(
        () => check(true, `${name}: and goes back to Copy`),
        () => check(false, `${name}: and goes back to Copy`),
      );
    }

    // Animations: play in view, pause out of view, and stay still when reduced motion is asked for.
    const count2 = await desktop.locator("video[data-anim]").count();
    videos += count2;
    for (let i = 0; i < count2; i++) {
      const video = desktop.locator("video[data-anim]").nth(i);
      const poster = await desktop.request.get(await video.evaluate((v) => v.poster));
      check(poster.ok(), `${name}: animation ${i + 1} has its still picture`);
      await video.evaluate((v) => v.scrollIntoView({ block: "center" }));
      const handle = await video.elementHandle();
      const played = await desktop.waitForFunction(playing, handle, { timeout: 10000 }).then(() => true, () => false);
      check(played, `${name}: animation ${i + 1} plays when it is on screen`);
      await desktop.evaluate(() => window.scrollTo(0, 0));
      const paused = await desktop.waitForFunction((v) => v.paused, handle, { timeout: 4000 }).then(() => true, () => false);
      check(paused, `${name}: animation ${i + 1} pauses off screen`);
    }
    if (count2) {
      await goto(still, url);
      const moved = [];
      for (let i = 0; i < count2; i++) {
        const video = still.locator("video[data-anim]").nth(i);
        await video.evaluate((v) => v.scrollIntoView({ block: "center" }));
        await still.waitForTimeout(700);
        if (!(await video.evaluate((v) => v.paused && v.currentTime === 0))) moved.push(i + 1);
      }
      check(moved.length === 0, `${name}: animations stay still with reduced motion (${moved.join(", ")})`);
      check(await still.locator("video[data-anim][controls]").count() === count2, `${name}: and keep their controls`);
    }

    // Phone: nothing wider than the screen.
    await goto(phone, url);
    const overflow = await phone.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    check(overflow <= 0, `${name}: no sideways scroll on a phone (${overflow}px over)`);
    const header = await phone.evaluate(() => {
      const nav = document.querySelector("header nav");
      return nav.getBoundingClientRect().right <= window.innerWidth && nav.scrollWidth <= nav.clientWidth;
    });
    check(header, `${name}: the header's links fit on a phone`);
  }
}

// Every link into the site, from any page above, opens and finds its heading.
for (const link of crossLinks) {
  const [where, anchor] = link.split("#");
  const answer = await desktop.goto(new URL(where, base).href);
  check(answer.ok(), `link ${where} opens`);
  if (anchor && answer.ok()) check(await desktop.locator(`main [id="${anchor}"]`).count() === 1, `link ${link} finds its heading`);
}

// Pictures of the first guide checked, for a look by eye.
const first = Object.values(guides).find((g) => !g.review);
if (first) {
  await goto(desktop, `${base}/${first.route}/`);
  await desktop.screenshot({ path: `${out}guide_desktop_overview.png` });
  await goto(phone, `${base}/${first.route}/${first.chapters[0].slug}/`);
  await phone.screenshot({ path: `${out}guide_phone_chapter.png` });
}

await browser.close();
console.log(`\n${blocks} code blocks and ${videos} animations checked`);
for (const f of failures.filter((x) => x.startsWith("console") || x.startsWith("page error"))) console.log("FAIL", f);
console.log(failures.length ? `\n${failures.length} FAILED` : "\nPASS");
process.exit(failures.length ? 1 : 0);
