// Animations: an MP4 beside a PNG of the same name, under one of MEDIA_ROOTS. A guide's Markdown
// shows the PNG, so GitHub shows a still; rehype-guide.mjs turns it into a video on the site, and
// src/pages/media/[...file].ts serves the MP4 and the PNG (its poster) at media/<path in the repo>.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { MEDIA_ROOTS } from "./guides.mjs";

// The repo's root folder. This file is three levels below it, but once it is bundled into the
// site's build import.meta.url is the bundle's, so astro.config.mjs passes the root in as well.
/* global __REPO_ROOT__ */
export const ROOT =
  typeof __REPO_ROOT__ === "string" ? __REPO_ROOT__ : fileURLToPath(new URL("../../../", import.meta.url));

const posix = (p) => p.split(path.sep).join("/");

/** The path inside the repo, with forward slashes ("docs/electronics/x.md"). */
export const repoPath = (absolute) => posix(path.relative(ROOT, absolute));

/** The MP4 that animates this PNG (both as paths inside the repo), or undefined. */
export function animationFor(png) {
  if (!/\.png$/i.test(png) || !MEDIA_ROOTS.some((root) => png.startsWith(`${root}/`))) return undefined;
  const mp4 = png.replace(/\.png$/i, ".mp4");
  return fs.existsSync(path.join(ROOT, mp4)) ? mp4 : undefined;
}

/** A PNG's size in pixels, from its header. */
export function pngSize(png) {
  const head = Buffer.alloc(24);
  const fd = fs.openSync(path.join(ROOT, png), "r");
  try {
    fs.readSync(fd, head, 0, 24, 0);
  } finally {
    fs.closeSync(fd);
  }
  if (head.toString("latin1", 12, 16) !== "IHDR") throw new Error(`${png} is not a PNG`);
  return { width: head.readUInt32BE(16), height: head.readUInt32BE(20) };
}

function walk(dir, found) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name.startsWith(".") || entry.name === "node_modules") continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(full, found);
    else if (/\.mp4$/i.test(entry.name)) found.push(full);
  }
}

/** Every file the media route serves: each MP4 that has a PNG beside it, and that PNG. */
export function mediaFiles() {
  const mp4s = [];
  for (const root of MEDIA_ROOTS) {
    const dir = path.join(ROOT, root);
    if (fs.existsSync(dir)) walk(dir, mp4s);
  }
  return mp4s
    .map(repoPath)
    .sort()
    .flatMap((mp4) => {
      const png = mp4.replace(/\.mp4$/i, ".png");
      return fs.existsSync(path.join(ROOT, png)) ? [mp4, png] : [];
    });
}

/** The bytes of one of mediaFiles(). */
export const readMedia = (file) => fs.readFileSync(path.join(ROOT, file));
