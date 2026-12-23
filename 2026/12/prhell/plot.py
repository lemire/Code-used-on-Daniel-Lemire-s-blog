"""Pull requests per week, from weekly.csv (Monday of the week, count)."""
import csv
from datetime import date, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

SURGE = date(2026, 9, 28)
INK, MUTED, GREY, HOT = "#191919", "#666666", "#9db4cc", "#f47230"

with open("weekly.csv") as f:
    rows = [(date.fromisoformat(r["week"]), int(r["prs"])) for r in csv.DictReader(f)]
weeks, prs = zip(*rows)

plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
fig, ax = plt.subplots(figsize=(11, 5.6), dpi=200)
ax.bar([w + timedelta(days=3) for w in weeks], prs, width=5.6,
       color=[HOT if w >= SURGE else GREY for w in weeks], zorder=2)

before = [n for w, n in rows if date(2025, 12, 29) <= w < SURGE]
after = [n for w, n in rows if w >= SURGE]
peak_week, peak = max(rows, key=lambda r: r[1])
ax.annotate(f"{peak} pull requests\nin the week of October {peak_week.day}", (peak_week, peak),
            xytext=(-14, -4), textcoords="offset points", ha="right", va="top",
            fontsize=12, fontweight="bold", color=INK,
            bbox=dict(facecolor="white", edgecolor="none", pad=3))
ax.text(0, 1.10, "Pull requests I receive, per week", transform=ax.transAxes,
        fontsize=19, fontweight="bold", color=INK)
ax.text(0, 1.035, f"In 2026: about {sum(before) / len(before):.0f} a week until late September, "
        f"about {sum(after) / len(after):.0f} a week since (orange)",
        transform=ax.transAxes, fontsize=12.5, color=MUTED)

ax.set_ylim(0, peak * 1.05)
ax.set_xlim(weeks[0] - timedelta(days=10), weeks[-1] + timedelta(days=16))
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.grid(axis="y", color="#e6e6e6", linewidth=0.8, zorder=0)
ax.tick_params(length=0, labelsize=12, labelcolor=MUTED, pad=8)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#bbbbbb")
fig.tight_layout()
fig.savefig("prs.png")
fig.savefig("prs.webp")
