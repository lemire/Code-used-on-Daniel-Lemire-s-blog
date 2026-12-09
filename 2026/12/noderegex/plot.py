# Milliseconds to reject "a"*k + "b" with /^(a+)+$/.
# Medians from results.txt. Each extra letter doubles the time,
# so the bars are the lengths where a linear axis still shows the steps.
# python3 plot.py
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager

SURFACE = "#fff7ef"
INK = "#1c2430"
GRID = "#f0d9c8"
ROSE = "#e11d48"

HERE = Path(__file__).resolve().parent

# k from 25 to 30. Earlier rows are in the post's table; on a linear
# axis they shrink to a line.
ROWS = (
    (25, 144.736),
    (26, 288.922),
    (27, 579.905),
    (28, 1171.668),
    (29, 2345.584),
    (30, 4715.412),
)


def font_family():
    have = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Avenir Next", "Helvetica Neue", "Helvetica"):
        if name in have:
            return name
    return "sans-serif"


def label(ms):
    if ms < 100:
        return f"{ms:.1f}"
    return f"{round(ms):,}"


def main():
    ratios = [ROWS[i][1] / ROWS[i - 1][1] for i in range(1, len(ROWS))]
    for ratio in ratios:
        if not 1.9 <= ratio <= 2.15:
            raise SystemExit(f"expected a doubling, got {ratio}")

    plt.rcParams.update({
        "font.family": font_family(),
        "font.size": 20,
        "figure.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
    })

    labels = [f"{k} a's" for k, _ in ROWS]
    values = [ms for _, ms in ROWS]
    # 30 at the bottom, so the long bar closes the figure.
    ypos = list(range(len(ROWS) - 1, -1, -1))

    fig, ax = plt.subplots(figsize=(13.2, 7.4))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    bars = ax.barh(ypos, values, height=0.66, color=ROSE, zorder=3)
    span = 6400
    for bar, ms in zip(bars, values):
        yc = bar.get_y() + bar.get_height() / 2
        text = label(ms)
        # Inside the bar once the bar is wide enough to hold the label.
        if ms > span * 0.22:
            ax.text(
                ms - span * 0.025, yc, text,
                va="center", ha="right", color="white",
                fontsize=26, fontweight="bold", zorder=4,
            )
        else:
            ax.text(
                ms + span * 0.018, yc, text,
                va="center", ha="left", color=INK,
                fontsize=26, fontweight="bold", zorder=4,
            )
    ax.set_yticks(ypos)
    ax.set_yticklabels(labels, fontsize=26, fontweight="bold", color=INK)
    ax.set_xlim(0, span)
    ax.set_xlabel("Milliseconds", fontsize=26, color=INK, labelpad=12)
    ax.set_xticks([0, 1000, 2000, 3000, 4000, 5000, 6000])
    ax.set_xticklabels(["0", "1,000", "2,000", "3,000", "4,000", "5,000", "6,000"])
    ax.grid(axis="x", color=GRID, lw=1.3, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=20, colors=INK, length=0, pad=8)
    ax.tick_params(axis="y", length=0, pad=10)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.subplots_adjust(left=0.20, right=0.97, top=0.94, bottom=0.14)

    png = HERE / "times.png"
    webp = HERE / "times.webp"
    fig.savefig(png, dpi=160)
    plt.close(fig)
    subprocess.run(
        ["cwebp", "-quiet", "-q", "85", str(png), "-o", str(webp)],
        check=True,
    )


if __name__ == "__main__":
    main()
