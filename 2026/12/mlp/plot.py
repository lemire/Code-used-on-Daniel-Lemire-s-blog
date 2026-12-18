"""Bandwidth-versus-lanes panels for the December 2026 memory-level parallelism post.

Blue lines are the July AWS runs (1 GiB pointer chase, lanes 1-99).
Zen 6c, Zen 5c and the Xeon 6990E+ are the December runs, drawn through lane 99.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
JULY = HERE.parents[1] / "07" / "25" / "results" / "pass2-1GiB"

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
RAMP5 = ["#86b6ef", "#5598e7", "#2a78d6", "#1c5cab", "#0d366b"]
RAMP4 = ["#86b6ef", "#3987e5", "#1c5cab", "#0d366b"]

SYS = {
    "m4.large": "Broadwell",
    "m5.large": "Cascade Lake",
    "m6i.large": "Ice Lake",
    "m7i.large": "Sapphire Rapids",
    "m8i.large": "Xeon 6 (GNR)",
    "m5a.large": "Zen 1 (Naples)",
    "m6a.large": "Zen 3 (Milan)",
    "m7a.large": "Zen 4 (Genoa)",
    "m8a.large": "Zen 5 (Turin)",
    "a1.large": "Graviton1",
    "m6g.large": "Graviton2",
    "m7g.large": "Graviton3",
    "m8g.large": "Graviton4",
    "m9g.large": "Graviton5",
}
GROUPS = {
    "Intel": ["m4.large", "m5.large", "m6i.large", "m7i.large", "m8i.large"],
    "AMD": ["m5a.large", "m6a.large", "m7a.large", "m8a.large"],
    "Graviton": ["a1.large", "m6g.large", "m7g.large", "m8g.large", "m9g.large"],
}
NEW = {
    "Intel": [("mlp-6990e+.csv", "Xeon 6990E+", "#6d28d9")],
    "AMD": [
        ("mlp-9845.csv", "Zen 5c (Turin Dense)", "#0f766e"),
        ("mlp-9996.csv", "Zen 6c (Venice Dense)", "#e85d04"),
    ],
}


def load_csv(path):
    rows = [r for r in csv.reader(path.open()) if r]
    lanes = [int(x) for x in rows[0][1:]]
    bw = [float(x) for x in rows[1][1:]]
    n = min(len(lanes), len(bw))
    return lanes[:n], bw[:n]


def through_99(lanes, bw):
    keep = [(lane, sample) for lane, sample in zip(lanes, bw) if lane <= 99]
    return [lane for lane, _ in keep], [sample for _, sample in keep]


def declutter(ys, gap):
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    out = list(ys)
    for k in range(1, len(order)):
        prev, cur = order[k - 1], order[k]
        if out[cur] - out[prev] < gap:
            out[cur] = out[prev] + gap
    top = 33.2
    if out[order[-1]] > top:
        shift = out[order[-1]] - top
        for i in order:
            out[i] -= shift
    return out


def main():
    july = {}
    for name in SYS:
        lanes, bw = load_csv(JULY / f"{name}.csv")
        july[name] = (lanes, bw)
    december = {}
    for group in NEW.values():
        for filename, _label, _color in group:
            lanes, bw = load_csv(HERE / filename)
            december[filename] = through_99(lanes, bw)

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "text.color": INK,
        "axes.labelcolor": INK2,
        "axes.edgecolor": AXIS,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelcolor": INK2,
        "ytick.labelcolor": INK2,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 10,
    })

    fig, axes = plt.subplots(3, 1, figsize=(9.2, 13.2), sharey=True)
    fresh_names = {"Zen 6c (Venice Dense)", "Zen 5c (Turin Dense)", "Xeon 6990E+"}
    for ax, (vendor, members) in zip(axes, GROUPS.items()):
        ramp = RAMP5 if len(members) >= 5 else RAMP4
        ends = []
        for i, name in enumerate(members):
            lanes, bw = july[name]
            y = [sample / 1024.0 for sample in bw]
            ax.plot(lanes, y, lw=2.6, color=ramp[i], zorder=3, solid_capstyle="round")
            ends.append((y[-1], SYS[name], ramp[i]))
        for filename, label, color in NEW.get(vendor, []):
            lanes, bw = december[filename]
            y = [sample / 1024.0 for sample in bw]
            ax.plot(lanes, y, lw=2.6, color=color, zorder=4, solid_capstyle="round")
            ends.append((y[-1], label, color))
        gap = 3.1 if vendor == "Intel" else 2.2
        lab_y = declutter([end[0] for end in ends], gap)
        for (yv, name, col), ly in zip(ends, lab_y):
            fresh = name in fresh_names
            ax.annotate(
                name, xy=(102, ly), va="center", ha="left", fontsize=13,
                color=col if fresh else INK2,
                fontweight="bold" if fresh else "regular",
                annotation_clip=False,
            )
            if abs(ly - yv) > 0.25:
                ax.plot([99.4, 101.4], [yv, ly], lw=0.9, color=AXIS,
                        zorder=2, clip_on=False)
        ax.set_title(vendor, color=INK, fontweight="bold", loc="left",
                     pad=10, fontsize=21)
        ax.set_ylabel("bandwidth (GiB/s)", fontsize=17)
        ax.set_xlim(0, 168)
        ax.set_xticks([1, 25, 50, 75, 99])
        ax.set_ylim(0, 34)
        ax.tick_params(labelsize=15)
        ax.grid(axis="both", alpha=0.9)
        ax.set_axisbelow(True)
    axes[-1].set_xlabel("independent memory lanes", fontsize=17)
    fig.text(
        0.005, 0.004,
        "Blue lines: AWS EC2 *.large, July 2026.  "
        "Zen 6c, Zen 5c and the Xeon 6990E+: December 2026, other machines.  "
        "All drawn through lane 99.",
        ha="left", fontsize=11, color=MUTED,
    )
    fig.tight_layout(rect=[0, 0.028, 1, 1])
    fig.subplots_adjust(hspace=0.28)
    png = HERE / "mlp-panels.png"
    fig.savefig(png, bbox_inches="tight", dpi=160)
    print("wrote", png.name)


if __name__ == "__main__":
    main()
