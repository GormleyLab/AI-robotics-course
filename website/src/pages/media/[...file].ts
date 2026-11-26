// Serves the guides' animations: each MP4 that has a PNG of the same name beside it, and that
// PNG as its poster, at media/<path in the repo> (see src/lib/media.mjs). The files stay where
// the figures are made, so there is no copy of them in this folder.
import type { APIRoute } from "astro";
import { mediaFiles, readMedia } from "../../lib/media.mjs";

const TYPES: Record<string, string> = { mp4: "video/mp4", png: "image/png" };

export function getStaticPaths() {
  return mediaFiles().map((file: string) => ({ params: { file } }));
}

export const GET: APIRoute = ({ params }) => {
  const file = params.file!;
  const type = TYPES[file.split(".").pop()!.toLowerCase()];
  return new Response(readMedia(file), { headers: { "Content-Type": type } });
};
