"""An App Lab app as a folder tree, with where each of its two programs runs.

Electronics guide, chapter 5. The `blink` app hanging from the folder on
the board that holds every app: app.yaml, python/main.py, sketch/sketch.ino
and sketch/sketch.yaml. Arrows lead from the two programs to where they run;
the two settings files get a short grey note.

Invariants (asserted below): the tree is exactly the files of the blink
example app in docs/electronics/apps/blink (checked against the folder when
it is there); exactly two files run somewhere, main.py on Linux and
sketch.ino on the microcontroller.
"""
from pathlib import Path

from figkit import LAB, SVG
from figkit.svg import _f

PROFILES = {"web": 2.2}

APPS_DIR = "/home/arduino/ArduinoApps/"
APP = "blink"
# (depth, name, kind, note): kind is "dir", "code" or "config"
TREE = (
    (0, APPS_DIR, "root", "on the board: your apps are stored here"),
    (1, f"{APP}/", "dir", None),
    (2, "app.yaml", "config", "name and icon"),
    (2, "python/", "dir", None),
    (3, "main.py", "code", "runs on Linux"),
    (2, "sketch/", "dir", None),
    (3, "sketch.ino", "code", "runs on the microcontroller"),
    (3, "sketch.yaml", "config", "the sketch’s libraries"),
)
RUNS_ON = {"python/main.py": "runs on Linux", "sketch/sketch.ino": "runs on the microcontroller"}
EXAMPLE = Path(__file__).resolve().parents[2] / "docs" / "electronics" / "apps" / APP


def paths(tree):
    """Each file's path inside the app folder, with its kind and note."""
    out, stack = {}, []
    for depth, name, kind, note in tree:
        if depth < 1:
            continue
        del stack[depth - 1:]
        stack.append(name)
        if kind != "dir":
            out["".join(stack[1:])] = (kind, note)
    return out


def draw(p, theme=LAB):
    s = SVG(p, theme)
    t, fs, W, H = theme, p.fs, p.W, p.H
    small = max(p.min_fs, fs * 0.86)

    # ---- the facts ---------------------------------------------------------------
    files = paths(TREE)
    assert set(files) == {"app.yaml", "python/main.py", "sketch/sketch.ino", "sketch/sketch.yaml"}
    if EXAMPLE.is_dir():
        on_disk = {q.relative_to(EXAMPLE).as_posix() for q in EXAMPLE.rglob("*") if q.is_file()}
        assert set(files) == on_disk, f"the tree is not the {APP} app: {sorted(on_disk)}"
    assert {k: note for k, (kind, note) in files.items() if kind == "code"} == RUNS_ON, \
        "exactly two files run somewhere: main.py on Linux, sketch.ino on the microcontroller"

    # ---- layout --------------------------------------------------------------------
    indent = fs * 2.1
    lh = fs * 2.25                                  # row pitch
    weight = {"root": "normal", "dir": "semibold", "code": "semibold", "config": "normal"}
    colour = {"root": t.muted_strong, "dir": t.ink, "code": t.primary, "config": t.ink}
    name_w = [s.measure(name, weight=weight[kind]) for _, name, kind, _ in TREE]
    ends = [d * indent + w for (d, *_), w in zip(TREE, name_w)]
    col = max(e for e, row in zip(ends, TREE) if row[0] > 0) + fs * 6.0    # notes and targets
    box_h = fs * 2.3
    box_w = {note: s.measure(note, weight="semibold") + fs * 1.8 for note in RUNS_ON.values()}
    right = col + max(max(box_w.values()),
                      max(s.measure(n, small) for _, _, k, n in TREE if k == "config"))
    x0 = (W - right) / 2                            # centre the whole composition
    y0 = (H - lh * (len(TREE) - 1)) / 2             # baseline-centre of the first row
    assert x0 > fs and y0 > fs * 1.2, "the tree does not fit"

    def row_y(i):
        return y0 + i * lh

    # ---- the branches: one elbow from each entry to its parent -------------------------
    lines = []
    for i, (depth, *_) in enumerate(TREE):
        if depth == 0:
            continue
        parent = max(j for j in range(i) if TREE[j][0] == depth - 1)
        bx = x0 + (depth - 1) * indent + fs * 0.45
        lines.append(f"M{_f(bx)},{_f(row_y(parent) + fs * 0.75)} V{_f(row_y(i))} "
                     f"H{_f(x0 + depth * indent - fs * 0.45)}")
    s.add(f'<path d="{" ".join(lines)}" fill="none" stroke="{t.muted}" '
          f'stroke-width="{_f(p.stroke * 0.8)}" stroke-linejoin="round" stroke-linecap="round"/>')

    # ---- the names, and what each file is ------------------------------------------------
    clear = fs * 0.5
    for i, ((depth, name, kind, note), w) in enumerate(zip(TREE, name_w)):
        x, y = x0 + depth * indent, row_y(i)
        s.text(x, y + fs * 0.36, name, weight=weight[kind], fill=colour[kind])
        if kind == "code":                          # an arrow to where it runs
            bw = box_w[note]
            s.arrow(x + w + clear, y, x0 + col - clear, y, t.primary, p.stroke * 1.3)
            s.rect(x0 + col, y - box_h / 2, bw, box_h, fill=t.primary_soft, r=fs * 0.6)
            s.text(x0 + col + bw / 2, y + fs * 0.36, note, anchor="middle", weight="semibold",
                   fill=t.primary)
            assert x0 + col + bw < W - fs * 0.5
        elif note:                                  # a thin leader to a grey note
            nx = x0 + col if kind == "config" else x + w + fs * 3.2
            s.line(x + w + clear, y, nx - clear, y, t.muted, p.stroke * 0.7,
                   dash=f"{fs * 0.12:.2f},{fs * 0.3:.2f}")
            s.text(nx, y + small * 0.36, note, small, fill=t.muted_strong)
            assert nx + s.measure(note, small) < W - fs * 0.5, f"{note!r} runs off the figure"
    assert row_y(len(TREE) - 1) + fs < H
    return s
