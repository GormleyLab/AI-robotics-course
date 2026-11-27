# Project instructions

This file provides shared guidance to coding agents working in this repository.

## What this repository is

Course materials for **14:125:444 Smart Prosthetics and Robotic Systems** (Rutgers BME senior elective, instructor Dr. Adam Gormley). It is mainly a documentation/content repo: outside `website/` and `CAD/`, the only test tooling is the standard-library agent-configuration checker and regression suite in `scripts/`. The root `.gitignore` is the stock Python template.

Students build a multi-axis robotic arm (Arduino + Python, machine vision via OpenCV/Roboflow, natural-language control via an LLM API). The course is being updated for **Spring 2027** (Tuesdays, 2–5 PM); see the note in `README.md`.

## Files

- `README.md` — syllabus: course description, format, 5-phase schedule, grading breakdown.
- `Assignments.md` — weekly assignment table (week, due date, topic, resources). Due dates are from the previous offering and need to be re-dated for each new semester.
- `docs/electronics/electronics-guide.md` — overview of the electronics and programming guide (stepper and servo motors, the Arduino Uno Q, wiring through the CNC shield, App Lab, Python control, SSH); each chapter is its own file, `docs/electronics/electronics-<n>-*.md`. `docs/electronics/apps/` holds its example App Lab apps, the files that were run on the board; `docs/electronics/laptop-project/` holds the starter `AGENTS.md` and `CLAUDE.md` that Chapter 9 has students copy into their own project folder (instructions for their AI agent, not for this repo). See "Electronics guide conventions" below. `arduino_motor_control_handout.md` is the Spring 2026 handout it replaced, now only a pointer to it.
- `figs/` — the guide's figures and animations, drawn in code with figkit (see "Figures (figkit)" below): `figs/<name>/figure.py`, `animate.js` for an animation, `notes.md`, and the tracked outputs in `out/`.
- `inventory.md` — purchased-parts inventory from the Amazon order history, linked to the CAD parts, with per-arm counts and a 9-set count for 40 students (8 teams of 5 plus a spare set); §6 lists spares that are not in the CAD. `inventory.xlsx` is the counting sheet built from it (same rows, plus Actual count and To order columns); keep the two in step when items change.
- `CAD/` — text-to-cad project for the robotic arm (`CAD/README.md`: layout and how to print). `src/` holds the Python models (catalog in `CAD/src/README.md`), `tools/print_parts.py` builds print sets into `tmp/print/` from the configs in `print_configs/`, `STEP/` the generated outputs (committed so students can use them without cadgen), `STEP/imported/fusion/` the original Fusion 360 exports (belt drive arm, joints 1–2, two-stage 16:1 planetary gearbox) that serve as the replica reference, and `STEP/imported/vendor/` the step.parts downloads. Earlier Fusion 360 `.f3z` versions remain in git history.
- `CAD/docs/claude-code-guide.md` — user guide for preparing prints and editing parts with Claude Code (how the project works, example prompts); keep it in step with the print tool and the CAD rules below.
- `CAD/docs/assembly-guide.md` — overview of the illustrated, step-by-step guide to building the arm from parts; each chapter is its own file, `CAD/docs/assembly-<n>-*.md` (gearbox, base and joint 1, hinge and joint 2, arm segments, final assembly). Its pictures in `CAD/docs/img/assembly/` come from `CAD/tools/render_assembly.py` and a step list per chapter in `CAD/tools/assembly_steps/` (`gearbox`, `joint1`, `joint2`, `segment`, `final`; step numbers run through the whole guide); check a chapter with `CAD/checks/assembly_steps.py`. Re-render when a design change affects them.
- `website/` — course site (Astro static, same stack as the drug delivery site; `website/README.md`), deployed to GitHub Pages at https://gormleylab.github.io/AI-robotics-course/ by `.github/workflows/site.yml` on pushes to `main`. Its guide pages render the Markdown files directly, one page per chapter; the guides are registered in `website/src/lib/guides.mjs` (a new assembly chapter also goes in `website/src/lib/chapters.mjs`, a new electronics chapter in `guides.mjs`). The assembly pages have TA review forms from `website/src/data/review-questions.json`; if a step is added, removed or renumbered, update that file too or the build fails. Returned review files name the TA: don't commit them, because this repo is public.
- `CAD/docs/design.md` — design documentation for the Fusion baseline: parts, interfaces, gear and belt data, issue log. `CAD/docs/migration-log.md` tracks the multi-session Fusion → text-to-cad migration; read its "Next session" section before continuing.

## CAD work (text-to-cad plugin)

The arm is being recreated as Python models with the text-to-cad `cad` skill (cadgen + build123d). Load that skill before any CAD work.

- Run Python through cadgen's pinned launcher, not the project `.venv`: `PYTHONPATH=src ~/.local/bin/cadgen +0.8.2 run ...`, from `CAD/` (the same for `cadgen +0.8.2 inspect|snapshot|export`). If 0.8.2 is not installed, run `uvx --no-config --managed-python --python 3.13 --from cadgen==0.8.2 cadgen doctor` once. The project pins 0.8.2 even where the text-to-cad plugin's skill names another version; move the pin as its own step, and compare every rebuilt STEP with the committed ones.
- Models keep `@step(out=...)`: every run rewrites that part's STEP, and an assembly's run rewrites its children's. An assembly composes a child as `child().shape`. The full arm's mechanism is build123d joints built from `full_arm/common.JOINTS` and `POSES` (mechanism states); pose a snapshot with `--pose pick`.
- Checks address parts by their 0.7 tree position (`#o1.12.9`) through `checks/scene.py` (`read_scene`, `resolve`, `leaves`), over cadgen's `read_step`.
- Every printed part gets an entry in `CAD/checks/fusion_map.json` and must pass `checks/compare_to_fusion.py --map checks/fusion_map.json` (bbox ±0.1 mm, volume ±0.5 %, symmetric difference ≤0.5 %). Helical gears need `"method": "sliced"` in their map entry: the 3D boolean always fails on their flanks. Gate slow parts in parallel, one process per `--only` filter.
- Replica first: recreated parts must match the Fusion STEP files. Model each subassembly in one clean frame that maps onto the Fusion assembly by a single transform (the gearbox does this; see `CAD/src/gearbox/common.py`), and compare with `"frame": "world"`. Don't fix the issues in `design.md` §8 during recreation; fix them later, one per commit.
- Print fits: every fit feature (bearing seat, printed shaft in a bearing, pin or bushing hole, hex socket, screw clearance) is sized from the part's own profile, `FIT = profile("<part>")` from `lib/tolerances.py` (`hole`, `shaft`, `hex_socket_r` with a `FIT` class; `FIT.m3_clear`, `FIT.insert_m3`, ...), never as a bare nominal number; a new printed part goes in `PARTS` and in `PRINTED` (with its count per arm) in `tools/print_parts.py`. Never edit `DEFAULT` (`FUSION`) or `PART_PROFILES` (empty) to print; the gate does not reliably catch a profile left switched. See `CAD/README.md` (Printing the parts) and `design.md` §6.
- Print sets: build them with `tools/print_parts.py` from a JSON config (notes, default profile, per-part profiles, adjusted or added profiles, parts to build), `~/.local/bin/cadgen +0.8.2 run tools/print_parts.py print_configs/<name>.json`. It writes STL + STEP + `manifest.json` + `print_list.txt` (a per-arm print checklist for students) to `tmp/print/<name>/` and never touches `STEP/` or the committed profiles. Configs validated with the fit coupon are committed in `CAD/print_configs/` (one per printer and material; `form4_grey_v5.json` and `x1c_pla.json` are validated): use them as they are for that printer, and pass `--only` for single parts rather than editing them. When someone asks to print a part on a printer ("print a new planet gear on the Form 4"), list `print_configs/` and pick the config whose printer and material match. If the material isn't named and more than one config fits the printer, ask which material is loaded. If the only match isn't validated, or nothing matches, say so and offer the fit coupon before building arm parts. Report the config used and its `notes` (handling advice such as pressing bushings with a vise). Drafts and tuning go in `CAD/tmp/print/`; once a coupon validates a config, move it to `print_configs/` with the results in `notes`. When the user asks to change print parameters, edit the config, not `tolerances.py`.
- Assembly know-how (how a fit is assembled, tools, order of steps, results from test prints) goes in `design.md` §6 "Assembly notes (for the build guide)", the source for the arm's future build guide. Record it there when the user reports it, with the date and the printer and material.
- Locked interfaces are listed in `design.md` §5. Changing one is a breaking change and must be called out.
- Every design change must update `CAD/docs/design.md` in the same commit: the affected part rows, interface table (§5), ratios and link lengths (§1), and issue log (§8, marking issues fixed with the commit that fixed them). If a change makes a snapshot in `CAD/docs/img/` out of date, re-render it.
- Exploratory scripts and snapshots go in `CAD/tmp/` (git-ignored); reusable checks go in `CAD/checks/`.

## Cross-file consistency

- The phase/week structure appears in both `README.md` (Class Schedule) and `Assignments.md` (Assignment Categories), and the two currently disagree (e.g., Phase 2 is Weeks 3–6 in the README but 3–7 in Assignments). Keep them in sync when editing either.
- Course number, instructor name, and course title are repeated in the header of each Markdown file.

## Electronics guide conventions

Target hardware is the **Arduino Uno Q** with a **CNC Shield V3** carrying four **A4988** drivers, **NEMA17** steppers, and an **MG996R** servo. Every example shares one pin map, fixed by the shield; new or revised examples reuse it:

| Signal | Pin | Shield |
|--------|-----|--------|
| J1 `STEP_PIN`, `DIR_PIN` | 2, 5 | X socket |
| J2 STEP, DIR | 3, 6 | Y socket |
| J3 STEP, DIR | 4, 7 | Z socket |
| J4 STEP, DIR | 12, 13 | A socket (D12/D13 jumpers) |
| `ENABLE_PIN` (all drivers, low = on) | 8 | EN |
| `SERVO_PIN` (hardware PWM) | 9 | X endstop |
| Limit switches J1–J4 (`LIMIT_PIN` is J1's) | 10, 11, A0, A1 | Y, Z endstop, Abort, Hold |

- Quarter-step is set with the MS2 jumper under each driver, not from a pin: 800 steps per motor revolution. Joint ratios are 8:1 (J1) and 16:1 (J2–J4), from `CAD/docs/design.md` §1.
- The Uno Q is not a classic Uno: 3.3 V pins (A0–A5 and D3 never above 3.3 V), no LED on D13 (`LED_BUILTIN` is LED 3 red, active low), no barrel jack, programmed from **Arduino App Lab** (an app is `sketch/sketch.ino` + `python/main.py`), `Arduino_HardwareServo` instead of `Servo`. Check a fact against the Arduino docs before writing it; the docs.arduino.cc pages are JavaScript-rendered, so read their source in the `arduino/docs-content` GitHub repo.
- Bridge rules, measured on a course board (Arduino_RouterBridge 0.4.4, Zephyr core 1.1.0): with the Bridge running, `loop()` repeats about 900 times a second, so a move runs in a `while` loop of its own; `Bridge.call` times out after 10 s; functions given to `Bridge.provide` or `provide_safe` can run during a move, so they only write a `volatile` note that `loop()` acts on; each call answered during a move delays one step pulse by about 0.5 ms, so Python sends nothing while the arm moves and the sketch reports the end with `Bridge.notify` (see `apps/arm/`); keep step rates at or below 4000 steps/s.
- **Code in a chapter is the file that ran.** A block preceded by `<!-- code: apps/<app>/... -->` must equal that file: edit the file under `docs/electronics/apps/`, run it on a board, then `python3 scripts/sync_guide_code.py --write`; `--check` before committing. Never edit a marked block in the Markdown.
- Anything not verified on hardware is marked **TO CONFIRM** in the text and listed in the chapter's "Open items" table; remove both when it is confirmed, and say on which hardware. The guide has not yet been tested on a wired arm.
- Chapters follow the assembly guide's form: a title block ending in a blank line and `---`, `## Step N:` procedures (step numbers run through the whole guide), `> **Caution:**` blockquotes, a **Check:** after each procedure. Chapter titles, slugs and blurbs for the site are in `website/src/lib/guides.mjs`.
- Students use Windows, macOS and Linux laptops. Where a command differs by system, give each version in a block between `<!-- os: windows -->` (or `macos`, `linux`, or several, `macos linux`) and `<!-- /os -->`, with blank lines around the comments, the same indent as the text, and a label such as `Windows (PowerShell):` as the block's first line. Windows first. The site wraps the blocks and shows a "Show commands for" switch (`website/src/lib/rehype-guide.mjs`), as on the lab website's guides; GitHub shows every version under its label. Windows commands are PowerShell. Commands that are the same everywhere stay unmarked.
- A figure is a plain Markdown image of `../../figs/<name>/out/<name>_web.png`; if `<name>_web.mp4` sits beside it, the site plays that instead, so commit both. Figures use `PROFILES = {"web": ...}`; render with `.venv/bin/figures-render <name>` and `.venv/bin/figures-animate <name> --profile web --px 1472`, and run both with `--check` before committing. The root `.venv` holds figkit only (CAD uses cadgen's launcher). Reusable drawing code goes in figkit (`../figures`, a separate repo: ask before committing there).
- Every course board uses the login `arduino` / `iloverobots`. The instructor chose to publish it in the guide (overview, "The board login") so students don't have to ask; keep the guide's mentions of it in step. Don't write an individual board's name or IP address into the repo: use `<boardname>`.

## Agent configuration

`AGENTS.md` is the authoritative project-instruction file. Keep `CLAUDE.md` as the exact `@AGENTS.md` compatibility import followed by a newline, as a regular file. Author any future repository development skills in `.agents/skills/`, then run `python3 scripts/sync_agent_config.py --write` to refresh `.claude/skills/` and the generated manifest. Run `python3 scripts/sync_agent_config.py --check` before committing. Do not edit generated mirrors directly. Keep Claude-specific settings and plugin configuration in `.claude/settings.json`.

Run the configuration regression suite from the repository root with `python3 -m unittest discover -s scripts -p test_sync_agent_config.py`. These tools require Python 3.10+ and only the standard library; CI uses Python 3.11. Repository skills and their manifest are optional while no repository development skills exist.

Detailed CAD operational history remains in `CAD/docs/migration-log.md`; use its existing scope and keep current design and assembly information in the documents listed above.

<!-- figkit:start -->
## Figures (figkit)

Figures for this project are drawn in code with **figkit**, the Gormley Lab
figure toolkit (`GormleyLab/figures`), so slides, papers and grants share one
house style and each size is exact. Use the **`figure` skill** (`/figure`)
for any figure, schematic, diagram or chart.

- Source: `figs/<name>/figure.py` (+ `notes.md`); outputs in
  `figs/<name>/out/` are tracked and reproducible.
- Render: `figures-render <name>` from the project root;
  `figures-render all --check` before committing.
- Size: `PROFILES` in `figure.py` are defaults. When the document decides the
  size, pass it at render time (`--profile grant --width 3.6in --aspect 1.4`)
  instead of hard-coding it in `figure.py`.
- Default theme for this project: **lab**.
- Before drawing a new object, check the asset library,
  `figkit/assets/README.md` in the figures repo. Adapt an asset by parameter,
  then by a new option in figkit, and only then by pasting it into `figure.py`.
- Use an image model (`figures-ai`) only for molecular or biological
  illustrations, never photographs; prompts per docs/FIGURE_PROMPTS.md in
  the figures repo.
- Talk video: add `figs/<name>/animate.js` and run `figures-animate <name>`
  (MP4 + browser preview in `out/`; needs the `[anim]` extra,
  `python -m playwright install chromium` and ffmpeg). Reference:
  docs/ANIMATION.md in the figures repo.
- Install or update figkit in this project's venv:
  `pip install -e "<path to figures clone>[chem]"`, or without a local
  clone `pip install "figkit[chem] @ git+ssh://git@github.com/GormleyLab/figures.git"`.
- After updating figkit, run `figures-init` again: it refreshes this section
  and reports `STALE` if `.agents/skills/figure/SKILL.md` is older than
  figkit's template. Then tell the user and, with their OK, re-run
  `figures-init --force` to take the new skill.

- `figures-init` requires shared agent configuration and refreshes generated
  Claude skills through this project's sync tool. Never edit mirrors directly.
<!-- figkit:end -->
