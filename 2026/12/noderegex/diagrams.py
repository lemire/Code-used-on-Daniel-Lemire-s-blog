# The four ways /^(a+)+$/ can split "aaab". Every split leaves the b.
# python3 diagrams.py
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

SURFACE = "#fff7ef"
INK = "#1c2430"
MUTED = "#8a6f5c"
BLUE = "#1d4ed8"
BLUE_FACE = "#dbeafe"
TEAL = "#0f766e"
TEAL_FACE = "#ccfbf1"
AMBER = "#c2410c"
AMBER_FACE = "#ffedd5"
RED = "#be123c"
RED_FACE = "#fecdd3"

HERE = Path(__file__).resolve().parent
GROUP_COLORS = (
    (BLUE_FACE, BLUE),
    (TEAL_FACE, TEAL),
    (AMBER_FACE, AMBER),
)
# Greedy order: the first group gives characters back from the right.
SPLITS = (
    ("aaa",),
    ("aa", "a"),
    ("a", "aa"),
    ("a", "a", "a"),
)


def font_family():
    have = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Avenir Next", "Helvetica Neue", "Helvetica"):
        if name in have:
            return name
    return "sans-serif"


def mono_family():
    have = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Menlo", "DejaVu Sans Mono", "Courier New"):
        if name in have:
            return name
    return "monospace"


def save(fig, stem):
    png = HERE / f"{stem}.png"
    webp = HERE / f"{stem}.webp"
    fig.savefig(png, dpi=160)
    plt.close(fig)
    subprocess.run(
        ["cwebp", "-quiet", "-q", "85", str(png), "-o", str(webp)],
        check=True,
    )


def rounded(ax, x, y, w, h, face, edge):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0,rounding_size=0.16",
        facecolor=face, edgecolor=edge, linewidth=2.6,
        joinstyle="round", zorder=2,
    ))


CELL = 1.16
INNER = 0.08
BETWEEN = 0.42
PAD = 0.11
X0 = 2.15
# The b column sits just past the widest split, three single letters.
B_X = X0 + 3 * CELL + 2 * BETWEEN + 0.48


def letter(ax, x, y, ch, color, mono):
    ax.text(
        x, y, ch,
        ha="center", va="center", fontsize=34, fontweight="bold",
        family=mono, color=color, zorder=3,
    )


def draw_split(ax, y, groups, mono):
    x = X0
    for i, group in enumerate(groups):
        face, edge = GROUP_COLORS[i]
        width = len(group) * CELL + (len(group) - 1) * INNER
        rounded(
            ax, x - PAD, y - PAD, width + 2 * PAD, CELL + 2 * PAD, face, edge,
        )
        cx = x
        for ch in group:
            letter(ax, cx + CELL / 2, y + CELL / 2, ch, INK, mono)
            cx += CELL + INNER
        x += width + BETWEEN
    rounded(ax, B_X, y - PAD, CELL + 2 * PAD, CELL + 2 * PAD, RED_FACE, RED)
    letter(ax, B_X + (CELL + 2 * PAD) / 2, y + CELL / 2, "b", RED, mono)


def main():
    assert len(SPLITS) == 2 ** (3 - 1)
    for groups in SPLITS:
        assert "".join(groups) == "aaa"

    mono = mono_family()
    plt.rcParams.update({
        "font.family": font_family(),
        "font.size": 20,
        "figure.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "text.color": INK,
    })
    fig, ax = plt.subplots(figsize=(12.2, 7.5))
    ax.set_xlim(0, 9.55)
    ax.set_ylim(0, 8.15)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)

    # The input, once, so the four rows below are groupings of this string.
    ax.text(0.35, 7.15, "input", ha="left", va="center",
            fontsize=22, color=MUTED, fontweight="medium")
    # The input letters sit on the same centers as the first split.
    x = X0
    for _ in range(3):
        letter(ax, x + CELL / 2, 7.15, "a", INK, mono)
        x += CELL + INNER
    letter(ax, B_X + (CELL + 2 * PAD) / 2, 7.15, "b", RED, mono)

    ys = (5.35, 3.7, 2.05, 0.4)
    for n, (y, groups) in enumerate(zip(ys, SPLITS), start=1):
        ax.text(
            0.55, y + 0.58, str(n),
            ha="center", va="center", fontsize=26, color=MUTED, fontweight="bold",
        )
        draw_split(ax, y, groups, mono)

    fig.subplots_adjust(0, 0, 1, 1)
    save(fig, "splits")


if __name__ == "__main__":
    main()
