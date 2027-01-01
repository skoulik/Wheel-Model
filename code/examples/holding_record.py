"""An account's own records: the holding time read off lots that are partly still held.

    python code/examples/holding_record.py
    python code/examples/holding_record.py --years 10

Backs eq:kaplan-meier in section 07.  An account of a given age has bought a lot at
every put date it was assigned on, and sees each lot only until today.  Averaging the
lots that have left misses the slow ones, which are still held; the Kaplan-Meier
estimator counts those too, at every call they have completed.

The expected figures come from the survival curve.  The simulation beside them buys
lots at random put dates, walks each one's price to today, and applies the average, the
median and the estimator to what an operator would then see, so it checks that the
estimator recovers the curve it is never shown.
"""

import os
import sys

from math import sqrt
from random import Random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, need_occupation, resolve, run_cli   # noqa: E402
import model                                                  # noqa: E402

TITLE = "An account's own records: lots that are still held"
SECTION = "sec:holding"
EQ = ["eq:kaplan-meier"]

SEED = 20270101

EXTRA = [
    ("--years", dict(type=float, default=2.0, help="the account's age, in years")),
    ("--sim-lots", dict(type=int, default=40000, help="lots to simulate")),
]

FIELDS = [
    ("years", "the account's age, in years", ".0f"),
    ("closed", "share of its lots that have left", ".1%"),
    ("mean", "  their mean holding time (years)", ".2f"),
    ("median_wk", "  their median holding time (weeks)", ".0f"),
    ("ended", "of 100 lots: have completed call 1 / 2", ".1f"),
    ("left", "  and left at it", ".1f"),
    ("km", "the estimator: share still held after call 1 / 2", ".3f"),
    ("true", "  the true share", ".3f"),
    ("km_median_wk", "  the estimator's median holding time (weeks)", ".0f"),
    ("sim_closed", "simulated: share that have left", ".1%"),
    ("sim_mean", "  their mean holding time (years)", ".2f"),
    ("sim_median_wk", "  their median holding time (weeks)", ".0f"),
    ("sim_km", "  the estimator after call 1 / 2", ".3f"),
]


def requires(cfg, measure="P", horizon=None, **kw):
    return [need_occupation(cfg, measure)]


def _simulate(cfg, measure, years, lots, seed=SEED):
    """(share left, their mean in years, their median in calls, the estimator's first
    two shares) of `lots` lots bought at random put dates of one account."""
    m, s = cfg.world(measure)
    nu = m - s ** 2 / 2
    ln_k = model.log(model.strike(cfg, measure))
    rng = Random(seed)
    dates = int(years / cfg.cadence + 1e-9)
    completed, stay = [], []
    while len(completed) + len(stay) < lots:
        move = nu * cfg.tau_p + s * sqrt(cfg.tau_p) * rng.gauss(0.0, 1.0)
        if move >= ln_k:                      # the put expired worthless
            continue
        x = ln_k - move
        calls = int((years - rng.randint(1, dates) * cfg.cadence) / cfg.tau_c + 1e-9)
        for j in range(1, calls + 1):
            x += -nu * cfg.tau_c + s * sqrt(cfg.tau_c) * rng.gauss(0.0, 1.0)
            if x <= 0:
                completed.append(j)
                break
        else:
            stay.append(calls)
    completed.sort()
    top = max(completed[-1], max(stay))
    left = [0] * top
    ended = [0] * top
    for j in completed:
        left[j - 1] += 1
        for i in range(j):
            ended[i] += 1
    for c in stay:
        for i in range(c):
            ended[i] += 1
    n = len(completed)
    return (n / lots, cfg.tau_c * sum(completed) / n, completed[(n - 1) // 2],
            model.kaplan_meier(left[:2], ended[:2]))


def compute(cfg=None, measure="P", horizon=None, ctx=None, years=2.0,
            sim_lots=40000, **kw):
    cfg = cfg if cfg is not None else model.Config()
    if years < 2 * cfg.tau_c + cfg.cadence:
        raise SystemExit("the account must be old enough for a lot to complete two calls")
    surv = resolve(ctx, need_occupation(cfg, measure))["surv"]
    rec = model.account_record(cfg, surv, years)
    km = model.kaplan_meier(rec["left"], rec["ended"])
    weeks = 52 * cfg.tau_c
    below = next((j + 1 for j, v in enumerate(km) if v < 0.5), None)
    sim = _simulate(cfg, measure, years, sim_lots)
    return {
        "years": years,
        "closed": rec["closed"],
        "mean": rec["mean"],
        "median_wk": weeks * rec["median"],
        "ended": [100 * v for v in rec["ended"][:2]],
        "left": [100 * v for v in rec["left"][:2]],
        "km": km[:2],
        "true": surv[1:3],
        "km_median_wk": None if below is None else weeks * below,
        "sim_closed": sim[0],
        "sim_mean": sim[1],
        "sim_median_wk": weeks * sim[2],
        "sim_km": sim[3],
    }


# Over 40,000 lots a share's standard error is about 0.0025, the mean's about 0.0015 years.
CASES = [
    Case("", {
        "closed": (0.776, 0.001),       # "78 of every 100 lots bought in that time have left"
        "mean": (0.212, 0.001),         # "0.21 years, less than a quarter of the true 0.97"
        "median_wk": (4, 1e-9),         # "after two years it is four weeks, not eight"
        "ended": ([96.2, 53.3], 0.05),  # "96 of them have completed their first call ... 53"
        "left": ([40.6, 13.3], 0.05),   # "41 left at it ... 13 left at that one"
        "km": ([0.577, 0.433], 0.0005),
        "true": ([0.577, 0.433], 0.0005),   # "the true shares, 0.58 and 0.43"
        "km_median_wk": (8, 1e-9),      # "the median comes out at eight weeks"
        "sim_closed": (0.776, 0.01),
        "sim_mean": (0.212, 0.006),
        "sim_median_wk": (4, 1e-9),
        "sim_km": ([0.577, 0.433], 0.01),
    }, note="an account two years old"),
    Case("--years 10", {
        "mean": (0.426, 0.001),         # "after ten years it is 0.43 years ... less than half"
        "median_wk": (8, 1e-9),
        "sim_mean": (0.426, 0.015),
    }, note="an account ten years old"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
