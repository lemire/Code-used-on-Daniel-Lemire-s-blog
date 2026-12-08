# Figures for post.md: the page-boundary loop, and the before/after layout.
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

SURFACE = "#fff7ef"
INK = "#1c2430"
GRID = "#f0d9c8"
TEAL = "#0f766e"
ROSE = "#e11d48"
MUTED = "#8a7568"
PAGE = "#f3e0d0"
NEXT_PAGE = "#e4f0ee"

HERE = Path(__file__).resolve().parent


def font_family():
    have = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Avenir Next", "Helvetica Neue", "Helvetica"):
        if name in have:
            return name
    return "sans-serif"


def main():
    names = ["Across a page", "-falign-loops=8"]
    values = [0.45, 0.23]
    colors = [ROSE, TEAL]
    fig, ax = plt.subplots(figsize=(13.5, 4.6))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ypos = [1, 0]
    drawn = ax.barh(ypos, values, height=0.62, color=colors, zorder=3)
    for bar, value in zip(drawn, values):
        yc = bar.get_y() + bar.get_height() / 2
        ax.text(
            value - 0.018, yc, f"{value:.2f} ns",
            va="center", ha="right", color="white",
            fontsize=26, fontweight="bold", zorder=4,
        )
    ax.set_yticks(ypos)
    ax.set_yticklabels(names, fontsize=26, fontweight="bold", color=INK)
    ax.set_xlim(0, 0.62)
    ax.set_xlabel("Nanoseconds per iteration", fontsize=28, color=INK, labelpad=12)
    ax.grid(axis="x", color=GRID, lw=1.3, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=22, colors=INK, length=0, pad=8)
    ax.tick_params(axis="y", length=0, pad=12)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.subplots_adjust(left=0.30, right=0.97, top=0.90, bottom=0.22)
    png = HERE / "page.png"
    webp = HERE / "page.webp"
    fig.savefig(png, dpi=160)
    plt.close(fig)
    subprocess.run(
        ["cwebp", "-quiet", "-q", "85", str(png), "-o", str(webp)],
        check=True,
    )


def insn(ax, x, y, w, h, line1, line2, face, edge, text_color, lw=0):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0,rounding_size=0.18",
        facecolor=face, edgecolor=edge, linewidth=lw, zorder=3,
    ))
    ax.text(
        x + w / 2, y + h * 0.64, line1,
        ha="center", va="center", color=text_color,
        fontsize=26, fontweight="bold", zorder=4,
    )
    ax.text(
        x + w / 2, y + h * 0.30, line2,
        ha="center", va="center", color=text_color,
        fontsize=18, fontweight="bold", zorder=4, alpha=0.92,
    )


def down_arrow(ax, x, y_top, y_bot, color, lw=4):
    ax.add_patch(FancyArrowPatch(
        (x, y_top), (x, y_bot),
        arrowstyle="-|>", mutation_scale=26, linewidth=lw,
        color=color, zorder=5, shrinkA=0, shrinkB=0,
    ))


def loop_arrow(ax, x_edge, y_from, y_to, color):
    # Out to the right of the branch, up, then back into the target.
    elbow = x_edge + 1.05
    ax.plot(
        [x_edge, elbow, elbow], [y_from, y_from, y_to],
        color=color, lw=4.2, solid_capstyle="round", solid_joinstyle="round", zorder=5,
    )
    ax.add_patch(FancyArrowPatch(
        (elbow, y_to), (x_edge + 0.02, y_to),
        arrowstyle="-|>", mutation_scale=26, linewidth=4.2,
        color=color, zorder=5, shrinkA=0, shrinkB=0,
    ))
    return elbow


# Addresses grow downward. The page boundary is y = BOUNDARY.
BOUNDARY = 7.35
BOX_H = 1.32
BOX_X = 2.05
BOX_W = 4.85


def panel(ax, title, title_color, rows, hops, loop, time_label, side_note=None):
    """rows are (y, line1, line2, face, edge, text, lw).

    hops are downward arrows (y_top, y_bot, color). loop is
    (y_from, y_to, color) and bows out to the right of the boxes.
    """
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 14.15)
    ax.axis("off")
    ax.add_patch(Rectangle((0.25, BOUNDARY), 8.55, 5.55, facecolor=PAGE, edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((0.25, 0.72), 8.55, BOUNDARY - 0.72, facecolor=NEXT_PAGE, edgecolor="none", zorder=0))
    ax.plot([0.15, 10.15], [BOUNDARY, BOUNDARY], color=INK, lw=2.6, zorder=2, solid_capstyle="round")
    ax.text(
        1.05, BOUNDARY, "16 KB\npage",
        ha="center", va="center", color=INK, fontsize=14, fontweight="bold", zorder=6,
        linespacing=0.88,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=SURFACE, edgecolor="none"),
    )
    ax.text(0.48, 12.45, "this page", ha="left", va="center", color=MUTED, fontsize=16, fontweight="bold")
    ax.text(0.48, 1.05, "next page", ha="left", va="center", color=MUTED, fontsize=16, fontweight="bold")
    ax.text(
        4.7, 13.55, title, ha="center", va="center",
        color=title_color, fontsize=30, fontweight="bold",
    )
    for y, line1, line2, face, edge, text_color, lw in rows:
        insn(ax, BOX_X, y, BOX_W, BOX_H, line1, line2, face, edge, text_color, lw)
    mid = BOX_X + BOX_W / 2
    for y_top, y_bot, color in hops:
        down_arrow(ax, mid, y_top, y_bot, color)
    if loop is not None:
        y_from, y_to, color = loop
        elbow = loop_arrow(ax, BOX_X + BOX_W, y_from, y_to, color)
        ax.text(
            elbow + 0.48, (y_from + y_to) / 2, "every\niteration",
            ha="left", va="center", color=color, fontsize=15, fontweight="bold",
            linespacing=0.95,
        )
    if side_note is not None:
        y, text = side_note
        ax.text(
            BOX_X + BOX_W + 0.28, y, text,
            ha="left", va="center", color=MUTED, fontsize=15, fontweight="bold",
        )
    ax.text(
        4.5, 0.28, time_label, ha="center", va="center",
        color=title_color, fontsize=22, fontweight="bold",
    )


def layout():
    fig, axes = plt.subplots(1, 2, figsize=(16.6, 11.4))
    fig.patch.set_facecolor(SURFACE)
    for ax in axes:
        ax.set_facecolor(SURFACE)

    # One instruction sits on the last bytes of the page. The next page
    # starts far enough below the line that the arrow crossing it is visible.
    above = BOUNDARY + 0.16
    step = BOX_H + 0.58
    first = BOUNDARY - 0.72 - BOX_H
    below = [first - i * step for i in range(3)]

    def link(y_upper, y_lower, color):
        return (y_upper, y_lower + BOX_H, color)

    # Before: add is the last instruction of the page, and the branch returns to it.
    panel(
        axes[0], "Before", ROSE,
        [
            (above, "add  x8, x8, #1", "0x100007ffc", ROSE, ROSE, "white", 0),
            (below[0], "subs  x0, x0, #1", "0x100008000", ROSE, ROSE, "white", 0),
            (below[1], "b.ne", "0x100008004", ROSE, ROSE, "white", 0),
        ],
        [link(above, below[0], ROSE), link(below[0], below[1], ROSE)],
        (below[1] + BOX_H / 2, above + BOX_H / 2, ROSE),
        "0.45 ns per iteration",
    )
    # After: the nop takes the old slot and is not the branch target.
    panel(
        axes[1], "-falign-loops=8", TEAL,
        [
            (above, "nop", "0x100007ffc", SURFACE, MUTED, MUTED, 2.6),
            (below[0], "add  x8, x8, #1", "0x100008000", TEAL, TEAL, "white", 0),
            (below[1], "subs  x0, x0, #1", "0x100008004", TEAL, TEAL, "white", 0),
            (below[2], "b.ne", "0x100008008", TEAL, TEAL, "white", 0),
        ],
        [link(below[0], below[1], TEAL), link(below[1], below[2], TEAL)],
        (below[2] + BOX_H / 2, below[0] + BOX_H / 2, TEAL),
        "0.23 ns per iteration",
        side_note=(above + BOX_H * 0.5, "not in\nthe loop"),
    )

    fig.subplots_adjust(left=0.012, right=0.988, top=0.99, bottom=0.012, wspace=0.10)
    png = HERE / "layout.png"
    webp = HERE / "layout.webp"
    fig.savefig(png, dpi=160)
    plt.close(fig)
    subprocess.run(
        ["cwebp", "-quiet", "-q", "85", str(png), "-o", str(webp)],
        check=True,
    )


if __name__ == "__main__":
    plt.rcParams.update({
        "font.family": font_family(),
        "font.size": 22,
    })
    main()
    layout()
