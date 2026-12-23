"""When did the rate jump? Tries every day in daily.csv as the date of the jump
(steady growth, weekend effect, negative binomial counts).

uv run --no-project --with scipy python jump.py"""
import csv
from datetime import date

import numpy as np
from scipy.optimize import minimize
from scipy.special import gammaln

with open("daily.csv") as f:
    rows = [(date.fromisoformat(r["day"]), int(r["prs"])) for r in csv.DictReader(f)]
days = [d for d, _ in rows]
y = np.array([n for _, n in rows], float)
t = np.arange(len(y)) / 365.25
weekend = np.array([d.weekday() >= 5 for d in days], float)


def fit(k, start, y=y):
    X = np.column_stack([np.ones(len(y)), t, weekend, np.arange(len(y)) >= k])

    def f(p):
        mu, r = np.exp(X @ p[:4]), np.exp(p[4])
        g = r * (y - mu) / (r + mu)
        from scipy.special import digamma
        dr = digamma(y + r) - digamma(r) + np.log(r / (r + mu)) + 1 - (y + r) / (r + mu)
        ll = gammaln(y + r) - gammaln(r) - gammaln(y + 1) + r * np.log(r / (r + mu)) + y * np.log(mu / (r + mu))
        return -ll.sum(), -np.append(X.T @ g, r * dr.sum())
    return minimize(f, start, jac=True, method="BFGS")


def locate(y=y, start=(0., .13, -.5, 1.1, .5)):
    ks = [k for k, d in enumerate(days) if date(2026, 7, 1) <= d <= date(2026, 11, 30)]
    out, p = [], np.array(start)
    for k in ks:
        o = fit(k, p, y)
        out.append(o.fun)
        p = o.x if np.all(np.isfinite(o.x)) else np.array(start)
    return ks, np.array(out)


ks, v = locate()
w = np.exp(v.min() - v)
w /= w.sum()
best = ks[int(v.argmin())]
p = fit(best, [0, .13, -.5, 1.1, .5]).x
print(f"best day {days[best]}, x{np.exp(p[3]):.2f}, growth {100 * (np.exp(p[1]) - 1):.0f}%/year")
order = np.argsort(-w)
print("most likely days:", ", ".join(f"{days[ks[i]]} {100 * w[i]:.0f}%" for i in order[:10]))
c = np.cumsum(w)
print("95% range:", days[ks[int(np.searchsorted(c, .025))]], "to", days[ks[int(np.searchsorted(c, .975))]])
