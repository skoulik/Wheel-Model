"""After the price first reaches the strike: where most of a lot's wait comes from.

    python code/examples/holding_visit.py
    python code/examples/holding_visit.py --n 13       # quarterly calls

Section 07's subsection on the time between a lot's first visit to its strike and the
day it leaves.  How long that is on average needs no simulation: it is the mean holding
time less the mean first-passage time, eq:holding less eq:first-touch.  How the lots
divide does.  The simulation walks the price of each lot in STEPS steps a call, asks of
every step whether the price touched the strike inside it (the Brownian bridge answers
exactly), and after the first touch goes from one call date to the next.
"""

import os
import sys

from math import exp, sqrt
from random import Random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, need_stationary, resolve, run_cli   # noqa: E402
import model                                                  # noqa: E402

TITLE = "After the first visit to the strike"
SECTION = "sec:holding"
EQ = []     # the formulas are holding_touch.py's and holding_time.py's

SEED = 20270101
STEPS = 20                      # a call's steps: trading days, for a call of four weeks

EXTRA = [("--sim-lots", dict(type=int, default=100000, help="lots to simulate"))]

FIELDS = [
    ("mean", "mean holding time (years)", ".2f"),
    ("visit", "  until the price first reaches the strike", ".2f"),
    ("extra", "  from then until the lot leaves", ".2f"),
    ("extra_share", "  the second part's share", ".1%"),
    ("same", "simulated: share that leaves at the call of the first visit", ".3f"),
    ("same_wk", "  how long after the visit (weeks)", ".1f"),
    ("missed", "  the others: how long after the visit (years)", ".2f"),
    ("sim_extra", "  all lots together (years)", ".2f"),
]


def requires(cfg, measure="P", horizon=None, **kw):
    return [need_stationary(cfg, measure)]


def _simulate(cfg, measure, lots, seed=SEED):
    """(share leaving at the call of the first visit, their mean wait after it in years,
    the others' mean wait, everybody's)."""
    m, s = cfg.world(measure)
    nu = m - s ** 2 / 2
    ln_k = model.log(model.strike(cfg, measure))
    call_drift, jostle = nu * cfg.tau_c, s * sqrt(cfg.tau_c)
    dt = cfg.tau_c / STEPS
    drift, step, var = nu * dt, s * sqrt(dt), s * s * dt
    rng = Random(seed)
    gauss, uniform = rng.gauss, rng.random
    same = same_wait = missed_wait = done = 0
    while done < lots:
        move = nu * cfg.tau_p + s * sqrt(cfg.tau_p) * gauss(0.0, 1.0)
        if move >= ln_k:                      # the put expired worthless
            continue
        x, k = ln_k - move, 0                 # depth, and steps into the current call
        while True:
            if k == 0 and x > 6.0 * jostle:   # no call reaches the strike from here
                x += -call_drift + jostle * gauss(0.0, 1.0)
                continue
            y = x - drift + step * gauss(0.0, 1.0)
            k = (k + 1) % STEPS
            hit = y <= 0 or uniform() < exp(-2.0 * x * y / var)
            x = y
            if hit:
                break
        wait = 0.0
        if k:                                 # the rest of the call the visit fell in
            wait = (STEPS - k) * dt
            x += -nu * wait + s * sqrt(wait) * gauss(0.0, 1.0)
        if x <= 0:
            same += 1
            same_wait += wait
        else:
            while x > 0:
                x += -call_drift + jostle * gauss(0.0, 1.0)
                wait += cfg.tau_c
            missed_wait += wait
        done += 1
    return (same / lots, same_wait / same, missed_wait / (lots - same),
            (same_wait + missed_wait) / lots)


def compute(cfg=None, measure="P", horizon=None, ctx=None, sim_lots=100000, **kw):
    cfg = cfg if cfg is not None else model.Config()
    m, sigma = cfg.world(measure)
    nu = m - sigma ** 2 / 2
    if nu < 0.01:
        raise SystemExit("nu = %.4f: with so little drift, or none, the mean holding time is "
                         "too long to sum or infinite; see holding_trapped.py" % nu)
    mean = cfg.tau_c * resolve(ctx, need_stationary(cfg, measure))["E[J]"]
    visit = model.entry_mean(cfg, measure) / nu
    same, same_wait, missed, everybody = _simulate(cfg, measure, sim_lots)
    return {
        "mean": mean,
        "visit": visit,
        "extra": mean - visit,
        "extra_share": 1.0 - visit / mean,
        "same": same,
        "same_wk": 52 * same_wait,
        "missed": missed,
        "sim_extra": everybody,
    }


# Over 100,000 lots the share has a standard error of 0.0016 and the two long waits one of
# about 0.012 years.  A grid of the lots that have not been at the strike yet gives the
# share as 0.5263 (2027-01-01).
CASES = [
    Case("", {
        "mean": (0.969, 0.001),
        "visit": (0.281, 0.001),        # "after 0.28 years on average"
        "extra": (0.688, 0.001),        # "the other 0.69 years"
        "extra_share": (0.71, 0.005),   # "more than two thirds of the mean holding time"
        "same": (0.5263, 0.006),        # "in 53 of 100 cases"
        "same_wk": (3.0, 0.06),         # "about three weeks after"
        "missed": (1.39, 0.05),         # "1.4 years on average from that first visit"
        "sim_extra": (0.688, 0.03),
    }, note="the running example"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
