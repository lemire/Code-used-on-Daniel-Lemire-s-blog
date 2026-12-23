"""Fit curves to weekly.csv by maximum likelihood (negative binomial counts:
the weeks vary more than a Poisson would), compare them, and plot the best one (growth plus a
jump).

uv run --no-project --with scipy --with matplotlib python fit.py"""
import csv
from datetime import date, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, gammaln

with open("weekly.csv") as f:
    rows = [(date.fromisoformat(r["week"]), int(r["prs"])) for r in csv.DictReader(f)]
weeks = [w for w, _ in rows]
y = np.array([n for _, n in rows], float)
t = np.arange(len(y)) / 52.18                      # years since January 2020
T = t[-1]
e = np.exp

MODELS = {                                         # parameters -> weekly mean
    "constant": (lambda p, t: e(p[0]) + 0 * t, [[2.5]]),
    "exponential": (lambda p, t: e(p[0] + p[1] * t), [[1.8, .2]]),
    "baseline + exponential": (lambda p, t: e(p[0]) + e(p[1] + e(p[2]) * (t - T)),
                               [[2.4, 3.8, k] for k in (-1, 0, 1, 2)]),
    "exponential + S-curve": (lambda p, t: e(p[0] + p[1] * t) + e(p[2]) * expit((t - p[3]) * e(p[4])),
                              [[2, .1, 3.5, c, k] for c in (6.3, 6.6, 6.75) for k in (1, 2, 3, 4)]),
}


def nll(p, f):
    mu, r = np.maximum(f(p[:-1], t), 1e-9), e(p[-1])
    return -np.sum(gammaln(y + r) - gammaln(r) - gammaln(y + 1)
                   + r * np.log(r / (r + mu)) + y * np.log(mu / (r + mu)))


def fit(f, starts):
    best = None
    for s in starts:
        o = minimize(nll, s + [1.5], args=(f,), method="Nelder-Mead",
                     options=dict(maxiter=20000, maxfev=20000, xatol=1e-6, fatol=1e-6))
        if best is None or o.fun < best.fun:
            best = o
    return best


fits = {}
for name, (f, starts) in MODELS.items():
    o = fits[name] = fit(f, starts)
    mu = f(o.x[:-1], t)
    print(f"{name:24} AIC {2 * o.fun + 2 * len(o.x):7.1f}  last-12-week mean {mu[-12:].mean():5.1f} "
          f"(actual {y[-12:].mean():.1f})  params {np.round(o.x, 3)}")
# Sudden step on top of an exponential, trying every week.
steps = []
for k in range(20, len(y) - 3):
    g = lambda p, t, k=k: e(p[0] + p[1] * t + p[2] * (np.arange(len(t)) >= k))
    if k > len(y) - 40 or k % 10 == 0:
        o = fit(g, [[2, .1, 1.]])
        steps.append((2 * o.fun + 2 * (len(o.x) + 1), k, o.x))
a, k, p = min(steps, key=lambda s: s[0])
print(f"exponential + step       AIC {a:7.1f}  step at {weeks[k]}, x{e(p[2]):.2f}, growth {100 * (e(p[1]) - 1):.0f}%/year")

# Growth on each side of the jump, with rough 95% intervals (profile likelihood).
def slope(lo, hi):
    tt, yy = t[lo:hi] - t[lo], y[lo:hi]
    def at(b):
        h = lambda q: -np.sum(gammaln(yy + e(q[1])) - gammaln(e(q[1])) + e(q[1]) * np.log(e(q[1]) / (e(q[1]) + e(q[0] + b * tt)))
                              + yy * np.log(e(q[0] + b * tt) / (e(q[1]) + e(q[0] + b * tt))))
        return minimize(h, [np.log(yy.mean()), 2.], method="Nelder-Mead").fun
    grid = np.linspace(-4, 4, 321)
    v = np.array([at(b) for b in grid])
    ok = grid[v < v.min() + 1.92]
    return grid[v.argmin()], ok.min(), ok.max()

for name, lo, hi in (("before", 0, k), ("since", k, len(y))):
    print(f"{name} the jump: growth per year x" + " [{1:.2f}, {2:.2f}]".format(*e(slope(lo, hi))) + f", best x{e(slope(lo, hi)[0]):.2f}")

INK, MUTED, GREY, HOT = "#191919", "#666666", "#c3d0de", "#f8b48f"
plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
fig, ax = plt.subplots(figsize=(11, 6.8), dpi=200)
x = [w + timedelta(days=3) for w in weeks]
ax.bar(x, y, width=5.6, color=[HOT if i >= k else GREY for i in range(len(y))], zorder=2)
mu = e(p[0] + p[1] * t + p[2] * (np.arange(len(t)) >= k))
ax.plot(x, mu, color=INK, linewidth=2.2, zorder=4, label=f"growth of {100 * (e(p[1]) - 1):.0f}% a year, then a jump (×{e(p[2]):.1f})")
ax.text(0, 1.14, "Pull requests I have to review per week", transform=ax.transAxes, fontsize=29, fontweight="bold", color=INK)
ax.text(0, 1.04, "excluding mine and the automated ones", transform=ax.transAxes, fontsize=21, color=MUTED)
ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="none", framealpha=1, fontsize=20, labelcolor=INK)
ax.annotate("around October 1, 2026", (x[k], 60), xytext=(-12, 0), textcoords="offset points", ha="right", va="center",
            fontsize=20, fontweight="bold", color=INK, bbox=dict(facecolor="white", edgecolor="none", pad=3))
ax.set_ylim(0, y.max() * 1.05)
ax.set_xlim(weeks[0] - timedelta(days=10), weeks[-1] + timedelta(days=16))
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.grid(axis="y", color="#e6e6e6", linewidth=0.8, zorder=0)
ax.tick_params(length=0, labelsize=20, labelcolor=MUTED, pad=8)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color("#bbbbbb")
fig.tight_layout()
fig.savefig("fit.png")
fig.savefig("fit.webp")
