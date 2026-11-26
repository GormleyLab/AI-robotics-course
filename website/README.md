# Course website

Astro static site for 14:125:444, on the same stack and look as the Principles of Drug
Delivery site. It hosts two guides: the assembly guide, under TA review, and the electronics
guide.

## Build and view

Needs Node 24 (`.node-version`).

```bash
cd website
npm install
npx astro build
npx astro preview --port 4321 --host 127.0.0.1   # http://127.0.0.1:4321/AI-robotics-course/
npm run qa                                        # with preview running; uses installed Edge
```

`npm run qa` runs both scripts in `qa/`: `review_check.mjs` walks the assembly guide's TA review,
and `guide_check.mjs` checks every page of the guides without a review (pictures, links, code
blocks and their Copy buttons, animations, phone width). Both drive an installed browser, Edge
unless `QA_CHANNEL` names another (`QA_CHANNEL=chrome npm run qa`): Playwright's own Chromium
can't play the animations.

## The guides

The pages are the Markdown files themselves, read at build time, so there is no second copy:
edit the Markdown and rebuild. `src/lib/guides.mjs` lists the guides and their chapters:

| Guide | Markdown | Pages | Chapters listed in |
|---|---|---|---|
| Assembly | `CAD/docs/assembly-guide.md`, `assembly-<n>-*.md` | `src/pages/assembly/` | `src/lib/chapters.mjs` |
| Electronics | `docs/electronics/electronics-guide.md`, `electronics-<n>-*.md` | `src/pages/electronics/` | `src/lib/guides.mjs` |

In each, `index.astro` is the overview and `[slug].astro` the chapters. To add a chapter, write
its file and add it to the list. `src/layouts/Guide.astro` is the shared page, and
`src/lib/rehype-guide.mjs` adapts the Markdown for the site:

- **Title block:** everything down to the first `---` is dropped, because the page supplies the
  title. The build fails if a file has no such rule before its first `##` heading.
- **Links:** a link to another guide file, in either guide, goes to its page. A link to any other
  file in the repo goes to GitHub. A link to a file that doesn't exist fails the build.
- **Animations:** write a plain picture of the still, `![alt](../../figs/<name>/out/<name>_web.png)`.
  GitHub shows the PNG. If an MP4 of the same name sits beside the PNG, under `figs/` or `docs/`,
  the site shows a video instead, with the PNG as its poster. It plays while it is on screen, and
  only from its controls for readers who ask for reduced motion. `src/pages/media/[...file].ts`
  puts those MP4s and PNGs on the site at `media/<path in the repo>`.
- **Code blocks:** highlighted by Shiki (`astro.config.mjs`; `ino` and `arduino` mean C++), each
  with a Copy button. Its click handler is in `Guide.astro`.
- **Tables** of six columns or more let their columns go narrower, so a pin table fits the page.

## The TA review

Only for guides with `review: true` in `src/lib/guides.mjs`, which today is the assembly guide.

- **Questions:** `src/data/review-questions.json`, one list per step. Every step also gets
  the standard questions in `src/lib/review.ts`. The build fails if the guide's steps and
  this file disagree.
- **Answers:** saved in the reviewer's browser (`src/scripts/review.ts`). The site has no
  server, so nothing is sent anywhere. **Download my answers** makes one Markdown file to
  send to Dr. Gormley, and **Restore** loads that file on another device. Each download holds
  everything so far, so TAs send one after every session and the newest replaces the rest.
  Restore replaces the browser's answers, so it asks first if the browser already has some.
- **Keep returned files out of this repo.** It's public, and the files hold the reviewer's name.
- **One store:** answers from every chapter save together, so one file covers the whole guide.
  The reviewer's details are on the overview page, and each chapter ends with its own overall
  review (`chapterOverall` and `overall` in the questions file).
- **Students:** set the guide's `review` to `false` in `src/lib/guides.mjs`, which removes the
  forms and the review bar (`src/components/ReviewBar.astro`), then remove the review box from
  the overview page and the draft labels.

The password gate in `src/layouts/Base.astro` only turns away passers-by: its password is in
this public repo.

## Hosting

GitHub Pages, at https://gormleylab.github.io/AI-robotics-course/. A push to `main` that
touches the site, a guide or a figure deploys it through `.github/workflows/site.yml`. The site sits
under the repo's name, so build internal URLs from `import.meta.env.BASE_URL`, never a bare `/...`.
