# Charts for the FTLC post. python3 plot.py
# Reads results_big4_compile_j1.tsv and results/ (through analyze.py).
import math
import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
sys.argv = ["analyze", str(HERE / "results")]
import analyze  # noqa: E402

SURFACE, INK, GRID = "#fff7ef", "#1c2430", "#e7d2c0"
SLOW, FAST = "#be123c", "#1d4ed8"
NAMES = {"SIMDCompAndInter": "SIMDCompressionAndIntersection"}


def geomean(v):
    return math.exp(sum(map(math.log, v)) / len(v))


def base64_ratios():
    out = []
    for way in ("enc", "dec"):
        t = {}
        for cc in ("gcc", "ftlc"):
            for r in (1, 2, 3):
                for line in (HERE / f"results/fb64_{way}.{cc}.r{r}.txt").read_text().splitlines():
                    p = line.split()
                    if len(p) == 8 and p[0].isdigit() and int(p[0]) >= 64:
                        for codec in range(2, 8):  # column 1 is memcpy
                            k = (cc, int(p[0]), codec)
                            t[k] = min(t.get(k, 1e9), float(p[codec]))
        for codec in range(2, 8):
            sizes = {k[1] for k in t}
            out.append(geomean([t["gcc", s, codec] / t["ftlc", s, codec] for s in sizes]))
    return out


def speed(lib):
    if lib == "fastbase64":
        return geomean(base64_ratios())
    g, f = analyze.load(lib, "gcc"), analyze.load(lib, "ftlc")
    assert set(g) == set(f) and g, lib
    return geomean([f[k][0] / g[k][0] if g[k][1] else g[k][0] / f[k][0] for k in g])


def style():
    have = {f.name for f in font_manager.fontManager.ttflist}
    font = next((n for n in ("Avenir Next", "Helvetica Neue", "Helvetica") if n in have), "sans-serif")
    plt.rcParams.update({"font.family": font, "font.size": 17, "figure.facecolor": SURFACE,
                         "savefig.facecolor": SURFACE, "axes.facecolor": SURFACE, "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})


def finish(fig, ax, stem):
    ax.xaxis.grid(True, color=GRID, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0)
    fig.tight_layout()
    fig.savefig(HERE / f"{stem}.png", dpi=160)
    plt.close(fig)
    subprocess.run(["cwebp", "-quiet", "-q", "85", str(HERE / f"{stem}.png"), "-o", str(HERE / f"{stem}.webp")], check=True)


def main():
    style()
    t = {}
    for line in (HERE / "results_big4_compile_j1.tsv").read_text().splitlines():
        lib, cc, _, best, *_ = line.split("\t")
        t[lib, cc] = float(best)
    libs = sorted({k[0] for k in t}, key=lambda n: t[n, "gcc"] / t[n, "ftlc"], reverse=True)
    ratio = [t[n, "gcc"] / t[n, "ftlc"] for n in libs]
    print("total", sum(t[n, "gcc"] for n in libs), sum(t[n, "ftlc"] for n in libs))
    fig, ax = plt.subplots(figsize=(11.2, 7.6))
    bars = ax.barh([NAMES.get(n, n) for n in libs], ratio, height=0.62, color=FAST, zorder=3)
    ax.bar_label(bars, [f"{r:.0f}×" for r in ratio], padding=6, fontsize=15)
    ax.invert_yaxis()
    ax.set_xlabel("GCC 16 time divided by FTLC time, one core")
    ax.set_title("FTLC compiles 15 to 72 times faster", loc="left", pad=14, fontsize=22, fontweight="medium")
    finish(fig, ax, "compile")

    s = {n: speed(n) for n in libs}
    libs = sorted(libs, key=s.get, reverse=True)
    for n in libs:
        print(f"{n}\t{s[n]:.3f}")
    print("geomean of libraries", geomean(list(s.values())))
    delta = [100 * (s[n] - 1) for n in libs]
    fig, ax = plt.subplots(figsize=(11.2, 7.6))
    bars = ax.barh([NAMES.get(n, n) for n in libs], delta, height=0.62,
                   color=[FAST if d >= 0 else SLOW for d in delta], zorder=3)
    ax.bar_label(bars, [f"{d:+.0f}%".replace("-", "−").replace("−0%", "0%") for d in delta], padding=6, fontsize=15)
    ax.axvline(0, color=INK, lw=1, zorder=4)
    ax.invert_yaxis()
    ax.set_xlim(-38, 12)
    ax.set_xlabel("speed relative to GCC 16, in percent (geometric mean)")
    ax.set_title("The code runs a little slower, most of the time", loc="left", pad=14, fontsize=22, fontweight="medium")
    finish(fig, ax, "speed")


if __name__ == "__main__":
    main()
