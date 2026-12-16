"""simdjson On-Demand instructions per cycle, from the raw bench_ondemand outputs in results/."""
import re
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = Path(__file__).parent
CPUS = [  # label, files, color
    ("AMD Zen 4", [f"zen4_epyc9r14-{i}.txt" for i in (1, 2, 3)], "#16a34a"),
    ("AMD Zen 5", [f"zen5_epyc9r45-{i}.txt" for i in (1, 2, 3)], "#257de0"),
    ("AMD Zen 6c", ["zen6c_epyc9996.txt"], "#f47230"),
]
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def ipc(name):
    out = {}
    for line in (HERE / "results" / name).read_text(errors="replace").splitlines():
        m = re.match(r"(\S+)/manual_time\s+[\d.]+ ns", line)
        if m and not m[1].startswith("accessor"):
            out[m[1]] = float(re.search(r"best_instructions_per_cycle=([\d.]+)", line)[1])
    return out


def median_ipc(files):
    runs = [ipc(f) for f in files]
    return {k: statistics.median(r[k] for r in runs) for k in runs[0]}


def bars(filename, title, groups, values):
    """values[g][c]: group g, processor c"""
    n = len(CPUS)
    fig, ax = plt.subplots(figsize=(9, 0.9 * len(groups) + 1.6), dpi=200)
    h = 0.72 / n
    for c, (label, _, color) in enumerate(CPUS):
        ys = [g + (c - (n - 1) / 2) * h for g in range(len(groups))]
        xs = [v[c] for v in values]
        ax.barh(ys, xs, height=h * 0.82, color=color, label=label, zorder=3)
        for y, x in zip(ys, xs):
            ax.text(x + 0.06, y, f"{x:.1f}", va="center", fontsize=12, color=INK)
    ax.set_yticks(range(len(groups)), groups, fontsize=12, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 6)
    ax.set_xlabel("instructions per cycle (higher is better)", color=MUTED, fontsize=11)
    ax.tick_params(length=0, labelcolor=MUTED, axis="x")
    ax.tick_params(length=0, axis="y")
    ax.grid(axis="x", color=GRID, zorder=0)
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#b0b0b0")
    fig.suptitle(title, fontsize=14, color=INK, weight="bold")
    fig.legend(loc="upper center", bbox_to_anchor=(0.5, 1 - 0.38 / fig.get_figheight()),
               ncols=n, frameon=False, fontsize=12, handlelength=1.4, handleheight=1)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.55 / fig.get_figheight()))
    fig.savefig(HERE / f"{filename}.png", facecolor="white")
    plt.close(fig)
    Image.open(HERE / f"{filename}.png").convert("RGB").save(HERE / f"{filename}.webp", quality=90)
    for g, v in zip(groups, values):
        print(f"{filename:10} {g:22}", *[f"{x:.2f}" for x in v])


data = [median_ipc(files) for _, files, _ in CPUS]

TASKS = ["json2msgpack", "partial_tweets", "find_tweet", "kostya", "large_random"]
bars("simdjson", "simdjson (On-Demand): instructions per cycle", TASKS,
     [[d[f"{t}<simdjson_ondemand>"] for d in data] for t in TASKS])
