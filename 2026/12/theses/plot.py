# Charts for the Quebec-thesis vocabulary post.
# The yearly bounds are read off the published figure
# https://theses-ia.ca/medias/borne-par-annee-en.svg
# and rounded to the nearest percent. The labeled years on that
# figure are 24, 49 and 68, and the 2026 interval in the technical
# report is 64 to 71. Discipline figures are the labels on
# https://theses-ia.ca/medias/disciplines-2026-en.svg
# python3 plot.py
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager

SURFACE = "#fff7ef"
INK = "#1c2430"
GRID = "#f0d9c8"
ROSE = "#e11d48"
SLATE = "#64748b"
PALE = "#cbd5e1"
BLUE = "#2563eb"
BAND = "#f3e0d2"

HERE = Path(__file__).resolve().parent

# Lower bound, body text in French, percent. 2026 is an incomplete year.
YEARS = (
    (2015, 2),
    (2016, -4),
    (2017, -2),
    (2018, -1),
    (2019, 0),
    (2020, 0),
    (2021, -1),
    (2022, 0),
    (2023, 0),
    (2024, 24),
    (2025, 49),
    (2026, 68),
)

# Body text in English, 2015 to 2026. Counts are theses that contain the
# word; EN_N is the number of English theses. The trend is the published
# 2015–2022 fit, in percent, from https://theses-ia.ca/data.json
# (section prose, language en). 2026 is an incomplete year.
EN_N = [2368, 2374, 2335, 2404, 2525, 2590, 2565, 2589, 2859, 2799, 2840, 2409]
WORDS = (
    (
        "underscore",
        [238, 239, 243, 261, 279, 254, 295, 287, 492, 980, 1369, 1257],
        [10.069, 10.221, 10.372, 10.524, 10.675, 10.827, 10.978, 11.130, 11.282, 11.433, 11.585, 11.736],
    ),
    (
        "delve",
        [131, 101, 131, 141, 161, 159, 155, 155, 348, 677, 516, 223],
        [5.141, 5.309, 5.476, 5.644, 5.811, 5.979, 6.146, 6.313, 6.481, 6.648, 6.816, 6.983],
    ),
    (
        "align",
        [614, 644, 706, 721, 814, 879, 905, 1018, 1331, 1702, 2017, 1808],
        [25.573, 27.338, 29.104, 30.870, 32.635, 34.401, 36.166, 37.932, 39.698, 41.463, 43.229, 44.995],
    ),
)


# 2026 lower bound, body text in French. The last two intervals contain zero.
DISCIPLINES = (
    ("Management and economics", 93, False),
    ("Psychology and sexology", 84, False),
    ("Communication", 82, False),
    ("Health and kinesiology", 79, False),
    ("Education", 76, False),
    ("Law and political science", 72, False),
    ("Computing, mathematics, engineering", 70, False),
    ("Sociology, social work, geography", 67, False),
    ("Natural and environmental sciences", 65, False),
    ("History, philosophy, religion", 38, False),
    ("Arts and design", 32, True),
    ("Literature and linguistics", 6, True),
)


def font_family():
    have = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Avenir Next", "Helvetica Neue", "Helvetica"):
        if name in have:
            return name
    return "sans-serif"


def save(fig, stem):
    png = HERE / f"{stem}.png"
    webp = HERE / f"{stem}.webp"
    fig.savefig(png, dpi=160)
    plt.close(fig)
    subprocess.run(
        ["cwebp", "-quiet", "-q", "85", str(png), "-o", str(webp)],
        check=True,
    )


def style():
    family = font_family()
    plt.rcParams.update({
        "font.family": family,
        "font.size": 20,
        "figure.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
    })


def bound_chart():
    labels = [f"{year}" + ("*" if year == 2026 else "") for year, _ in YEARS]
    values = [v for _, v in YEARS]
    colors = [ROSE if year >= 2024 else SLATE for year, _ in YEARS]
    # 2015 at the top, 2026 at the bottom.
    ypos = list(range(len(YEARS) - 1, -1, -1))

    fig, ax = plt.subplots(figsize=(13.2, 9.6))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    bars = ax.barh(ypos, values, height=0.68, color=colors, zorder=3)
    ax.axvline(0, color=INK, lw=1.2, zorder=2)

    for bar, value in zip(bars, values):
        yc = bar.get_y() + bar.get_height() / 2
        text = f"{value}%"
        if value >= 18:
            ax.text(
                value - 1.6, yc, text,
                va="center", ha="right", color="white",
                fontsize=26, fontweight="bold", zorder=4,
            )
        elif value >= 0:
            ax.text(
                value + 1.4, yc, text,
                va="center", ha="left", color=INK,
                fontsize=22, fontweight="bold", zorder=4,
            )
        else:
            ax.text(
                value - 1.4, yc, text,
                va="center", ha="right", color=INK,
                fontsize=22, fontweight="bold", zorder=4,
            )

    ax.set_yticks(ypos)
    ax.set_yticklabels(labels, fontsize=24, fontweight="bold", color=INK)
    ax.set_xlim(-18, 84)
    ax.set_xlabel(
        "Lower bound, body text in French (%)",
        fontsize=24, color=INK, labelpad=12,
    )
    ax.set_xticks([-10, 0, 20, 40, 60, 80])
    ax.grid(axis="x", color=GRID, lw=1.3, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=20, colors=INK, length=0, pad=8)
    ax.tick_params(axis="y", length=0, pad=10)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.subplots_adjust(left=0.12, right=0.97, top=0.96, bottom=0.10)
    save(fig, "bound")


def discipline_chart():
    labels = [name for name, _, _ in DISCIPLINES]
    values = [v for _, v, _ in DISCIPLINES]
    colors = [PALE if pale else ROSE for _, _, pale in DISCIPLINES]
    ypos = list(range(len(DISCIPLINES) - 1, -1, -1))

    fig, ax = plt.subplots(figsize=(16.4, 10.4))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    bars = ax.barh(ypos, values, height=0.68, color=colors, zorder=3)

    for bar, value in zip(bars, values):
        yc = bar.get_y() + bar.get_height() / 2
        text = f"{value}%"
        if value >= 48:
            ax.text(
                value - 1.5, yc, text,
                va="center", ha="right", color="white",
                fontsize=26, fontweight="bold", zorder=4,
            )
        else:
            ax.text(
                value + 1.4, yc, text,
                va="center", ha="left", color=INK,
                fontsize=26, fontweight="bold", zorder=4,
            )

    ax.set_yticks(ypos)
    ax.set_yticklabels(labels, fontsize=22, fontweight="bold", color=INK)
    ax.set_xlim(0, 112)
    ax.set_xlabel(
        "Lower bound in 2026, body text in French (%)",
        fontsize=24, color=INK, labelpad=12,
    )
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.grid(axis="x", color=GRID, lw=1.3, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=20, colors=INK, length=0, pad=8)
    ax.tick_params(axis="y", length=0, pad=8)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.subplots_adjust(left=0.42, right=0.98, top=0.96, bottom=0.09)
    save(fig, "disciplines")


def word_chart(word, counts, trend):
    years = list(range(2015, 2027))
    obs = [100.0 * k / n for k, n in zip(counts, EN_N)]
    # 2015–2022 solid, then the same line extended as a dash.
    fig, ax = plt.subplots(figsize=(13.2, 7.4))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.axvspan(2022.5, 2023.5, color=BAND, zorder=0)
    ax.fill_between(
        years[9:], trend[9:], obs[9:],
        color=ROSE, alpha=0.28, zorder=2, linewidth=0,
    )
    ax.plot(
        years[:8], trend[:8], color=BLUE, lw=3.2, solid_capstyle="round", zorder=3,
    )
    ax.plot(
        years[7:], trend[7:], color=BLUE, lw=3.2,
        linestyle=(0, (7, 5)), solid_capstyle="round", zorder=3,
    )
    ax.plot(years, obs, color=INK, lw=2.4, zorder=4)
    ax.scatter(
        years[:9], obs[:9], s=150, color=INK, zorder=5,
        edgecolors=SURFACE, linewidths=2.2,
    )
    ax.scatter(
        years[9:], obs[9:], s=190, color=ROSE, zorder=5,
        edgecolors=SURFACE, linewidths=2.2,
    )

    # 2022, then the three surplus years. Early years sit on the trend.
    for index in (7, 9, 10, 11):
        value = obs[index]
        above = index == 11 or obs[index] >= trend[index]
        ax.annotate(
            f"{value:.0f}%",
            (years[index], value),
            xytext=(0, 12 if above else -16),
            textcoords="offset points",
            ha="center",
            va="bottom" if above else "top",
            fontsize=18,
            fontweight="bold",
            color=ROSE if index >= 9 else INK,
            zorder=6,
        )

    top = max(max(obs), max(trend))
    ax.set_xlim(2014.55, 2026.55)
    ax.set_ylim(0, top * 1.28)
    ax.set_xticks(years)
    ax.set_xticklabels(
        [f"{year}" + ("*" if year == 2026 else "") for year in years],
        fontsize=16, fontweight="bold", color=INK,
    )
    ax.set_ylabel(
        "English theses containing the word (%)",
        fontsize=22, color=INK, labelpad=12,
    )
    ax.set_title(
        word, loc="left", fontsize=34, fontweight="bold",
        fontstyle="italic", color=INK, pad=12,
    )
    ax.grid(axis="y", color=GRID, lw=1.3, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", labelsize=18, colors=INK, length=0, pad=6)
    ax.tick_params(axis="x", length=0, pad=8)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.subplots_adjust(left=0.10, right=0.98, top=0.88, bottom=0.12)
    save(fig, word)


def main():
    style()
    bound_chart()
    discipline_chart()
    for word, counts, trend in WORDS:
        word_chart(word, counts, trend)


if __name__ == "__main__":
    main()
