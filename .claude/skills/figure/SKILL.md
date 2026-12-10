---
name: figure
description: Make a figure for this project (paper, grant, talk or slide) by drawing it in code with figkit, the Gormley Lab figure toolkit (SVG rendered to PNG, TIFF and vector PDF at the right physical size, in the lab house style). Use when asked for a figure, schematic, diagram, workflow, architecture, mechanism, comparison or loop figure, a chemical structure in a figure, or a chart in the house style; or to resize a figure for a journal column, grant page or slide.
---

# Making a figure with figkit

figkit is installed in this project's venv from Adam's `GormleyLab/figures`
repo. Figures live in `figs/<name>/figure.py` here; outputs in
`figs/<name>/out/`. The full contract is the figures repo's AGENTS.md; find
it, and two worked examples to copy from, with:

```bash
python -c "import figkit, pathlib; r = pathlib.Path(figkit.__file__).parents[1]; print(r / 'AGENTS.md'); print(r / 'figs'); print(r / 'figkit' / 'assets' / 'README.md')"
```

(That works for the editable install. If it points into site-packages, the
docs are at github.com/GormleyLab/figures.) Read that AGENTS.md once per
session before the first figure. The last path is the asset library, which
shows every drawn object (biology, chemistry, electronics, instruments, labware, materials) and icon. Check it
before drawing something new.

## 0. Bring figkit and this skill up to date (once per session)

The figures clone is the folder above the AGENTS.md path printed above. If
that path is in site-packages, figkit is pinned (a submitted paper): skip
this step. Otherwise, from this project's root:

```bash
git -C <figures clone> pull --ff-only   # newest figkit; editable install needs no reinstall
figures-init --no-example               # refreshes the AGENTS.md section; never overwrites the skill
```

If the pull refuses (local changes, diverged branch), stop and tell Adam;
do not stash, reset or merge in that clone. If `pyproject.toml` changed in
the pull, re-run the project's `pip install -e` line. If `figures-init`
reports this skill `STALE`, compare it with the template using
`git diff --no-index .agents/skills/figure/SKILL.md <figures clone>/figkit/templates/SKILL.md`
(works the same on macOS and Windows) and ask Adam before `figures-init --force`. If
the pull brought figkit changes, existing figures may render differently:
check the diff of `figs/*/out/` after the next `figures-render`.

## 1. Settle what it is for

- **Where it goes** sets the profiles: `paper_1col` (89 mm) or `paper_2col`
  (183 mm) at 7 pt; `grant` (6.5 in) at 9 pt; `slide` (12 in) at 16 pt;
  `talk` (12.8 x 6 in) at 16 pt with `THEME = "talk"`, for the talks repo's slot;
  `web` (552 pt, a web page's 552 px text column, 16:9 by default) at 10.5 pt,
  PNG 1472 px wide.
- **What it must show**, in one sentence, and the one structural fact to
  assert in code.
- **Facts and sources** from this project's text or the literature, not
  memory. Write all three into `figs/<name>/notes.md` before drawing.

## 2. Method

Code by default: `figkit.diagram` (panels, tags, icons, arrows, the DBTL
loop), `figkit.shapes` (particles, scatter, polymer chains),
`figkit.assets` (drawn objects: membranes, microplates, liquid handler,
lightbox, plate reader, robot arm, DNA, polymers, polyplexes, the lab's
polymer chemistry, timing diagrams, motors and driver modules), `figkit.chem` (RDKit, all
ink), `figkit.mpl` for anything with axes (`draw()` returns the Figure from `mpl.figure(p, theme)`). An
image model (`figures-ai`) only for molecular or biological illustrations
(molecules, membranes, particles, cells) where no exact count or data
matters, prompted per the figures repo's docs/FIGURE_PROMPTS.md (the
drug-delivery register: "Modern, clean scientific illustration of ...",
numbered stages, colour and hex per element). Never a photograph or
photoreal scene: draw those in code (`figkit.assets`).

## 3. Write `figs/<name>/figure.py`

```python
from figkit import SVG, LAB
from figkit.diagram import panel, tag, labeled_icon, loop

PROFILES = {"slide": 2.2, "paper_2col": 2.7}      # profile -> aspect W/H
# defaults only: the caller may override at render time with
# figures-render <name> --profile grant --width 3.6in --aspect 1.4 (or (aspect, width_in) here)

def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    ...                        # positions as fractions of W/H, sizes in fs
    assert ..., "the invariant"
    return s
```

Rules: colours by role (`t.primary` subject, `t.accent` once or twice,
`t.muted` baseline, `*_soft` fills), never hex; no title, tagline or footer
inside the figure; flat, no gradients or shadows; text through `s.text` and
`s.block`; seeded RNG for any scatter.

To adapt an asset for this figure, use the first of these that does the job:

1. **Pass a parameter**, if the asset already supports the change.
2. **Add an option to the asset**, if other figures could use the change. Its
   default must reproduce the old drawing, so existing figures do not move.
3. **Paste the function into that figure's `figure.py`**, if the change is a
   true one-off, with a comment naming the asset and the reason in `notes.md`.
   It keeps the theme and profile, but no longer receives fixes.

**Stuck on the composition?** An image-model candidate can serve as an example,
for layout and visual language only, never to copy: see "Using a generated image
as an example for a code figure" in the figures repo's docs/FIGURE_PROMPTS.md.

## 4. Render, read, fix (2 to 4 rounds)

```bash
figures-render <name>            # from this project's root (uses ./figs)
```

Read every PNG in `figs/<name>/out/`, each profile. Fix text colliding with
arrows or icons, orphan words, labels off the edge, arrowheads touching
shapes, misaligned rows, a sparse paper version (lower its aspect) or a
cramped slide. Then `figures-render <name> --check` (byte-identical twice).

## Animate it (optional: a talk video)

A figure can also become an MP4. Give its moving parts ids in `draw()`
(`with s.group("gen-1"):`, `loop(..., group="loop")`), then write
`figs/<name>/animate.js`, which calls `figkit.scene({duration, seek(t)})`
with `seek` a pure function of time that changes elements only through
`figkit.opacity / shift / rotate / draw / set / arm` (runtime: `figkit/anim.js`).
Compute positions in `figure.py` (and assert them), hand them to the script
as JSON, keep only times in the script. Worked examples, in the figures
repo: `figs/scnp_sdl/` (a loop and a data plot) and `figs/scnp_workcell/`
(a robot bench running one round). Full reference: docs/ANIMATION.md in
the figures repo.

```bash
figures-animate <name>             # slide profile, 1920 px, 30 fps -> out/<name>_slide.mp4
figures-animate <name> --profile web --px 1472   # a web figure: video the size of its PNG
figures-animate <name> --check     # byte-identical twice
```

It writes `out/<name>_<profile>.html` (plays in a browser, for previewing)
and the MP4 (H.264, plays in PowerPoint and Keynote), and fails unless the
last frame is the static figure. Read frames as you would renders:
`ffmpeg -ss 5 -i out/<name>_slide.mp4 -frames:v 1 frame.png`. Needs the
`[anim]` extra (`pip install -e "<figures clone>[chem,anim]"`),
`python -m playwright install chromium`, and ffmpeg.

## 5. Hand over

Show Adam the slide and paper PNGs. Say which file to use: `.pdf` in LaTeX
or Word at the profile width, `.tif` where a journal demands it, `.png` on
slides. If a new object or primitive would help other projects, propose adding
it to figkit in the figures repo (`figkit/assets/<type>/<object>.py` with a
`preview(s)`, then `figures-render assets` from that repo's root).

## Shared agent configuration

Read this project's `AGENTS.md` first. `figures-init` requires a migrated
target, installs this workflow in `.agents/skills/figure/`, and refreshes
Claude's generated mirror through the target sync tool. Review stale skill
differences and ask Adam before using `--force`; local skill edits are lost.
