"""How long a lot stays, by how often it can leave: the table of section 07.

    python code/examples/holding_calls.py
    python code/examples/holding_calls.py --sigma 0.25

The first row lets a lot leave at the moment the price reaches the strike, from
eq:first-touch and eq:touch-by averaged over the entry depths.  The others follow
the survival curve, eq:survival-step, for calls of one, four and thirteen weeks; the
puts stay weekly, so every row starts from the same entry depths.

The simulation walks lots one by one on the same call dates.  It shares nothing with
the survival curve but the entry law and the drift.
"""

import os
import sys

from math import ceil, sqrt
from random import Random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dataclasses import replace                               # noqa: E402

from examples._harness import Case, need_stationary, resolve, run_cli   # noqa: E402
import model                                                  # noqa: E402

TITLE = "Holding time by the length of the calls"
SECTION = "sec:holding"
EQ = []     # the formulas are holding_touch.py's and holding_time.py's

SEED = 20270101
DAYS = 252                      # trading days in a year
CALLS = (1, 4, 13)              # the calls' lengths, in put periods

EXTRA = [("--sim-lots", dict(type=int, default=60000, help="lots to simulate a row"))]

FIELDS = [
    ("any_mean", "leaving at any moment: mean holding time (years)", ".2f"),
    ("any_median", "  median (trading days)", ".1f"),
    ("weeks", "leaving when a call expires, calls of this many weeks", ".0f"),
    ("mean", "  mean holding time (years)", ".2f"),
    ("median_wk", "  median holding time (weeks)", ".0f"),
    ("sim_mean", "  simulated mean (years)", ".2f"),
    ("times", "four-week calls against any moment, the means", ".1f"),
]


def _by_calls(cfg):
    """One Config a row: the same puts, calls of CALLS put periods."""
    return [replace(cfg, n=n) for n in CALLS]


def _needs(cfg, measure):
    """The survival curve of each row.  The coarse grid is at most 0.45 of a call's jostle:
    the default 0.025 is that at four weeks, and at one week it would read 0.60 for 0.61."""
    out = []
    for c in _by_calls(cfg):
        cells = max(800, ceil(20.0 / (0.45 * cfg.world(measure)[1] * sqrt(c.tau_c))))
        out.append(need_stationary(c, measure, h=20.0 / cells))
    return out


def requires(cfg, measure="P", horizon=None, **kw):
    return _needs(cfg, measure)


def _any_moment_median(cfg, measure, nu, sigma):
    """The time, in years, by which half of the new lots' prices have reached the strike."""
    dens = model.entry_law(cfg, measure)[3]
    h = model.entry_mean(cfg, measure) / 40
    xs = [(i + 0.5) * h for i in range(400)]
    w = [dens(x) for x in xs]
    total = sum(w)

    def reached(t):
        return sum(a * sum(model.first_touch_terms(x, nu, sigma, t))
                   for a, x in zip(w, xs)) / total

    lo, hi = 1e-6, 100.0
    for _ in range(50):
        mid = sqrt(lo * hi)
        lo, hi = (mid, hi) if reached(mid) < 0.5 else (lo, mid)
    return hi


def _simulate(cfg, measure, lots, seed=SEED):
    """The mean holding time, in years, of `lots` lots walked call by call."""
    m, s = cfg.world(measure)
    nu = m - s ** 2 / 2
    ln_k = model.log(model.strike(cfg, measure))
    drift, jostle = nu * cfg.tau_c, s * sqrt(cfg.tau_c)
    rng = Random(seed)
    done = calls = 0
    while done < lots:
        move = nu * cfg.tau_p + s * sqrt(cfg.tau_p) * rng.gauss(0.0, 1.0)
        if move >= ln_k:                      # the put expired worthless
            continue
        x = ln_k - move
        while x > 0:
            x += -drift + jostle * rng.gauss(0.0, 1.0)
            calls += 1
        done += 1
    return calls * cfg.tau_c / lots


def compute(cfg=None, measure="P", horizon=None, ctx=None, sim_lots=60000, **kw):
    cfg = cfg if cfg is not None else model.Config()
    m, sigma = cfg.world(measure)
    nu = m - sigma ** 2 / 2
    if nu < 0.01:
        raise SystemExit("nu = %.4f: with so little drift, or none, the mean holding time is "
                         "too long to sum or infinite; see holding_trapped.py" % nu)
    rows = _by_calls(cfg)
    walks = [resolve(ctx, need) for need in _needs(cfg, measure)]
    means = [c.tau_c * w["E[J]"] for c, w in zip(rows, walks)]
    any_mean = model.entry_mean(cfg, measure) / nu
    return {
        "any_mean": any_mean,
        "any_median": DAYS * _any_moment_median(cfg, measure, nu, sigma),
        "weeks": [52 * c.tau_c for c in rows],
        "mean": means,
        "median_wk": [52 * c.tau_c * model.median_periods(w) for c, w in zip(rows, walks)],
        "sim_mean": [_simulate(c, measure, sim_lots, SEED + c.n) for c in rows],
        "times": means[CALLS.index(4)] / any_mean,
    }


# The holding time's standard deviation is 2.8 to 4.4 years, so 60,000 lots give the
# simulated means a standard error of 0.011 to 0.018.
CASES = [
    Case("", {
        "any_mean": (0.28, 0.005),
        "any_median": (2.1, 0.05),      # "2 trading days"
        "mean": ([0.6055, 0.969, 1.603], 0.001),    # "0.61 ... 0.97 ... 1.60 years"
        "median_wk": ([3, 8, 26], 1e-9),
        "sim_mean": ([0.61, 0.97, 1.60], 0.05),
        "times": (3.44, 0.02),          # "more than three times as long"
    }, note="the running example, the calls' length changed and nothing else"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
