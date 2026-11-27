// Turns a guide's Markdown (the files listed in guides.mjs) into the site's pages, so each file
// stays the one copy of its text and the site can't drift from it:
//
// - drops the title block (the layout supplies it), keeping the overview's draft notice;
// - points links to other guide pages at those pages, and links to other repo files at GitHub,
//   since those files aren't on the site. A link to a file that doesn't exist fails the build;
// - marks TO CONFIRM so it stands out;
// - turns a picture into a looping video when an MP4 of the same name sits beside the PNG
//   (see media.mjs);
// - gives each code block a Copy button, and marks tables too wide for the column;
// - wraps each system's version of a step, marked in the Markdown with <!-- os: windows -->
//   ... <!-- /os -->, and puts a "Show commands for" switch at the top of the page;
// - in a guide under TA review, puts an empty form slot at the end of each step, and one at the
//   end of each chapter for the whole chapter. src/scripts/review.ts fills the slots from
//   src/data/review-questions.json. To remove the review for students, set the guide's `review`
//   to false in guides.mjs.
//
// The build fails if a step has no questions, or questions have no step, so a renumbered
// guide can't quietly file answers under the wrong step.
import fs, { readFileSync } from "node:fs";
import path from "node:path";
import { chapters } from "./chapters.mjs";
import { pages } from "./guides.mjs";
import { ROOT, animationFor, pngSize, repoPath } from "./media.mjs";

const REPO = "https://github.com/GormleyLab/AI-robotics-course/blob/main/";
const SITE_BASE = "/AI-robotics-course/";
const WIDE_TABLE = 6; // columns: from here a table no longer fits the text column at 7rem each
const LONG_CELL = 24; // characters: a column with a cell longer than this holds sentences

const questions = JSON.parse(readFileSync(new URL("../data/review-questions.json", import.meta.url), "utf8"));

const stepPattern = /^Step (\d+):/;

// Every step in every chapter against the questions file. Each page only sees its own steps,
// so this reads the files directly. It runs once, as the build starts.
function checkAllSteps() {
  const found = chapters.flatMap((c) => {
    const text = readFileSync(new URL(`../../../CAD/docs/${c.file}`, import.meta.url), "utf8");
    return [...text.matchAll(/^## (Step \d+:)/gm)].map((m) => m[1].match(stepPattern)[1]);
  });
  const wanted = Object.keys(questions.steps);
  const problems = [
    ...found.filter((s, i) => found.indexOf(s) !== i).map((s) => `step ${s} appears twice in the guide`),
    ...found.filter((s) => !wanted.includes(s)).map((s) => `step ${s} has no entry in review-questions.json`),
    ...wanted.filter((s) => !found.includes(s)).map((s) => `review-questions.json has step ${s}, the guide doesn't`),
    ...chapters.filter((c) => !questions.chapterOverall[c.slug]).map((c) => `chapter ${c.slug} has no chapterOverall in review-questions.json`),
  ];
  if (problems.length) throw new Error(problems.join("; "));
}
checkAllSteps();

const textOf = (node) =>
  node.type === "text" ? node.value : (node.children ?? []).map(textOf).join("");
const isTag = (node, ...tags) => node.type === "element" && tags.includes(node.tagName);
const element = (tagName, properties, children = []) => ({ type: "element", tagName, properties, children });
const hasScheme = (url) => /^[a-z][a-z0-9+.-]*:/i.test(url);

/** Calls `visit` on every element below `node`, parents before children. */
function each(node, visit) {
  for (const child of node.children ?? []) {
    if (child.type === "element") visit(child);
    each(child, visit);
  }
}

// The title block is everything down to the first rule: the layout shows the title instead.
function dropTitleBlock(root, name, isOverview) {
  const rule = root.children.findIndex((n) => isTag(n, "hr"));
  const section = root.children.findIndex((n) => isTag(n, "h2"));
  if (rule < 0 || (section >= 0 && section < rule)) {
    throw new Error(`${name}: expected a title block ending in a rule (---) before the first section`);
  }
  const notice = isOverview ? root.children.filter((n, i) => i < rule && isTag(n, "blockquote")) : [];
  root.children = [...notice, ...root.children.slice(rule + 1)];
}

// Where a relative link goes, given the folder of the file it's written in.
function resolveLink(href, dir, name) {
  const [target, ...rest] = href.split("#");
  const anchor = rest.length ? `#${rest.join("#")}` : "";
  const file = decodeURI(target.split("?")[0]);
  const inRepo = file.startsWith("/") ? path.posix.normalize(file.slice(1)) : path.posix.normalize(path.posix.join(dir, file));
  if (inRepo.startsWith("..") || !fs.existsSync(path.join(ROOT, inRepo))) {
    throw new Error(`${name}: the link to ${href} points at a file that doesn't exist`);
  }
  const page = pages.get(inRepo);
  return page ? `${SITE_BASE}${page.route}${anchor}` : `${REPO}${inRepo}${anchor}`;
}

function rewrite(root, dir, name) {
  each(root, (node) => {
    if (node.tagName === "a") {
      const href = node.properties?.href ?? "";
      if (href && !href.startsWith("#") && !hasScheme(href)) node.properties.href = resolveLink(href, dir, name);
    }
    if (node.tagName === "strong" && textOf(node).includes("TO CONFIRM")) {
      node.properties = { ...node.properties, className: ["to-confirm"] };
    }
    if (node.tagName === "table") markWide(node);
  });
}

// A table of six columns or more gets class "wide", and its cells in columns of sentences get
// class "long": global.css lets the other columns go narrow, so a pin table fits the page.
function markWide(table) {
  const rows = (section) =>
    (table.children.find((n) => isTag(n, section))?.children ?? [])
      .filter((n) => isTag(n, "tr"))
      .map((tr) => tr.children.filter((n) => isTag(n, "th", "td")));
  const [head] = rows("thead");
  if (!head || head.length < WIDE_TABLE) return;
  table.properties = { ...table.properties, className: ["wide"] };
  const body = rows("tbody");
  head.forEach((_, column) => {
    const cells = body.map((row) => row[column]).filter(Boolean);
    if (cells.some((cell) => textOf(cell).length > LONG_CELL)) {
      for (const cell of cells) cell.properties = { ...cell.properties, className: ["long"] };
    }
  });
}

// ![alt](x.png) with x.mp4 beside it becomes a video with the PNG as its poster. This runs before
// Astro's own image step, which would otherwise optimise the PNG as a picture: a PNG that is now
// only a poster is taken off the list that step works from (file.data.astro.localImagePaths).
function upgradeAnimations(root, dir, file) {
  const upgraded = new Set();
  const stillPictures = new Set();
  each(root, (node) => {
    if (node.tagName !== "img" || typeof node.properties?.src !== "string") return;
    const src = decodeURI(node.properties.src);
    if (hasScheme(src) || src.startsWith("/")) return;
    const png = path.posix.normalize(path.posix.join(dir, src));
    const mp4 = animationFor(png);
    if (!mp4) {
      stillPictures.add(src);
      return;
    }
    const { width, height } = pngSize(png);
    const alt = node.properties.alt || undefined;
    node.tagName = "video";
    node.properties = {
      dataAnim: "",
      controls: true,
      muted: true,
      loop: true,
      playsInline: true,
      preload: "none",
      poster: `${SITE_BASE}media/${encodeURI(png)}`,
      width,
      height,
      ariaLabel: alt,
    };
    node.children = [element("source", { src: `${SITE_BASE}media/${encodeURI(mp4)}`, type: "video/mp4" })];
    upgraded.add(src);
  });
  const astro = file.data.astro;
  if (upgraded.size && astro?.localImagePaths) {
    astro.localImagePaths = astro.localImagePaths.filter((p) => !upgraded.has(p) || stillPictures.has(p));
  }
}

// <pre> becomes <div class="code"><pre>…</pre><button>Copy</button></div>. The click handler is
// in src/layouts/Guide.astro.
function addCopyButtons(node) {
  if (!node.children) return;
  node.children = node.children.map((child) => {
    if (!isTag(child, "pre")) {
      addCopyButtons(child);
      return child;
    }
    const button = element("button", { type: "button", className: ["code-copy"], dataCopy: "" }, [{ type: "text", value: "Copy" }]);
    return element("div", { className: ["code"] }, [child, button]);
  });
}

// A block for one system or more, in the Markdown:
//
//     <!-- os: windows -->
//
//     **Windows (PowerShell):**
//     ...
//
//     <!-- /os -->
//
// The comments need blank lines around them, and the same indent as the text they wrap (inside a
// numbered step, three spaces). GitHub shows every version, each under its label; the site shows
// the one picked in the switch (global.css), and the layout remembers the choice.
const SYSTEMS = { windows: "Windows", macos: "macOS", linux: "Linux" };
const OS_OPEN = /^<!--\s*os:\s*([a-z ]+?)\s*-->$/;
const OS_CLOSE = /^<!--\s*\/os\s*-->$/;
const commentText = (node) =>
  node.type === "raw" ? node.value.trim() : node.type === "comment" ? `<!--${node.value}-->` : null;

function groupSystems(node, name) {
  let found = false;
  if (!node.children) return found;
  const out = [];
  let open = null;
  for (const child of node.children) {
    const text = commentText(child);
    const start = text?.match(OS_OPEN);
    if (start) {
      if (open) throw new Error(`${name}: <!-- os: ${start[1]} --> starts before the previous os block ends`);
      const systems = start[1].split(/\s+/);
      const unknown = systems.filter((s) => !SYSTEMS[s]);
      if (unknown.length) throw new Error(`${name}: unknown system "${unknown.join(" ")}" in <!-- os: ${start[1]} -->`);
      open = element("div", { className: ["platform"], dataOs: systems.join(" ") });
      out.push(open);
      found = true;
      continue;
    }
    if (text && OS_CLOSE.test(text)) {
      if (!open) throw new Error(`${name}: <!-- /os --> without an <!-- os: ... --> before it`);
      open = null;
      continue;
    }
    if (child.type === "element" && groupSystems(child, name)) found = true;
    (open ? open.children : out).push(child);
  }
  if (open) throw new Error(`${name}: an <!-- os: ... --> block is not closed with <!-- /os -->`);
  node.children = out;
  return found;
}

// Three radios with labels, styled as buttons; global.css hides the other systems' blocks.
function systemSwitch() {
  const options = Object.entries(SYSTEMS).flatMap(([id, label], i) => [
    element("input", { type: "radio", name: "os", id: `os-${id}`, value: id, checked: i === 0 }),
    element("label", { htmlFor: `os-${id}` }, [{ type: "text", value: label }]),
  ]);
  return element("fieldset", { className: ["os-switch"] }, [
    element("legend", {}, [{ type: "text", value: "Show commands for" }]),
    element("div", { className: ["os-options"] }, options),
  ]);
}

const slot = (id) => element("section", { "data-review-slot": id });

function addReviewSlots(root, chapter) {
  const out = [];
  let open = null; // the step whose form is still to be placed
  const close = () => {
    if (open !== null) out.push(slot(open));
    open = null;
  };
  for (const node of root.children) {
    if (isTag(node, "h2", "hr")) close();
    out.push(node);
    const match = isTag(node, "h2") && textOf(node).match(stepPattern);
    if (match) open = match[1];
  }
  close();
  if (chapter) out.push(slot(`overall:${chapter.slug}`));
  root.children = out;
}

export default function rehypeGuide() {
  return (root, file) => {
    if (!file.path) return;
    const name = repoPath(String(file.path));
    const page = pages.get(name);
    if (!page) return;
    const dir = path.posix.dirname(name);
    dropTitleBlock(root, name, !page.chapter);
    if (groupSystems(root, name)) root.children.unshift(systemSwitch());
    rewrite(root, dir, name);
    upgradeAnimations(root, dir, file);
    addCopyButtons(root);
    if (page.guide.review) addReviewSlots(root, page.chapter);
  };
}
