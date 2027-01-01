"""First-passage times: how long a price watched all the time takes to reach a line.

    python code/examples/holding_touch.py
    python code/examples/holding_touch.py --distance 0.10
    python code/examples/holding_touch.py --mu 0.025 --distance 0.693147   # a fair bet

Backs eq:first-touch and eq:touch-by in section 07.  The line is a distance h
above the price in log-points, by default the depth at which a new lot starts,
and the price is watched all the time.  A real lot is not: it can leave only when
a call expires, and how long that takes is `holding_time.py`'s subject.

The simulation steps the price a day at a time and asks of every day whether the
price touched the line between its two closes, which the Brownian bridge answers
exactly.  Without that question a daily walk would miss the touches inside a day
and read low.
"""

import os
import sys

from math import exp, sqrt
from random import Random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, run_cli                   # noqa: E402
import model                                                  # noqa: E402

TITLE = "First-passage times: a price watched all the time"
SECTION = "sec:holding"
EQ = ["eq:first-touch", "eq:touch-by"]

SEED = 20270101
DAYS = 252                      # trading days in a year
STEPS = 20                      # the simulation's steps in one call period

EXTRA = [
    ("--distance", dict(type=float, default=None,
                        help="h, the log distance to the line; default a new lot's "
                             "average depth")),
    ("--sim-walks", dict(type=int, default=40000, help="walks to simulate")),
]

FIELDS = [
    ("h", "distance to the line, h", ".4f"),
    ("nu", "drift nu = m - sigma^2/2", ".4f"),
    ("mean", "average time to reach it, h/nu (years)", ".3f"),
    ("mean_mo", "  the same, in months", ".1f"),
    ("median", "median time (trading days)", ".1f"),
    ("day", "a typical move in one trading day", ".4f"),
    ("above", "after one call period: chance to be above the line", ".3f"),
    ("back", "  to have reached it and be below again", ".3f"),
    ("reached", "  to have reached it, the two together", ".3f"),
    ("sim_above", "  simulated: above the line", ".3f"),
    ("sim_reached", "  simulated: reached it", ".3f"),
    ("one_in_1y", "one walk in this many has not reached it after 1 year", ".1f"),
    ("one_in_5y", "  after 5 years", ".1f"),
    ("slow_share", "share of the average made by waits over a year", ".1%"),
    ("ever", "chance to reach it at some time", ".4f"),
]


def requires(cfg, measure="P", horizon=None, **kw):
    return []


def _simulate(h, nu, sigma, t, walks, seed=SEED):
    """(share above the line at time t, share that reached it by then)."""
    rng = Random(seed)
    dt = t / STEPS
    step, var = sigma * sqrt(dt), sigma * sigma * dt
    above = reached = 0
    for _ in range(walks):
        x, hit = h, False                     # x: how far below the line
        for _ in range(STEPS):
            y = x - nu * dt + step * rng.gauss(0.0, 1.0)
            if not hit:
                hit = x <= 0 or y <= 0 or rng.random() < exp(-2.0 * x * y / var)
            x = y
        above += x <= 0
        reached += hit
    return above / walks, reached / walks


def compute(cfg=None, measure="P", horizon=None, ctx=None, distance=None,
            sim_walks=40000, **kw):
    cfg = cfg if cfg is not None else model.Config()
    m, sigma = cfg.world(measure)
    nu = m - sigma ** 2 / 2
    if abs(nu) < 1e-12:                       # zero in real arithmetic
        nu = 0.0
    h = model.entry_mean(cfg, measure) if distance is None else distance
    if h <= 0:
        raise SystemExit("the line must be above the price: --distance > 0")
    above, back = model.first_touch_terms(h, nu, sigma, cfg.tau_c)
    left = [1.0 - sum(model.first_touch_terms(h, nu, sigma, t)) for t in (1.0, 5.0)]
    sim_above, sim_reached = _simulate(h, nu, sigma, cfg.tau_c, sim_walks)
    mean = h / nu if nu > 0 else float("inf")
    return {
        "h": h,
        "nu": nu,
        "mean": mean,
        "mean_mo": 12.0 * mean,
        "median": DAYS * model.first_touch_median(h, nu, sigma),
        "day": sigma / sqrt(DAYS),
        "above": above,
        "back": back,
        "reached": above + back,
        "sim_above": sim_above,
        "sim_reached": sim_reached,
        "one_in_1y": 1.0 / left[0],
        "one_in_5y": 1.0 / left[1],
        "slow_share": model.first_touch_slow_share(h, nu, sigma, 1.0),
        "ever": model.first_passage_prob(h, -nu, sigma),
    }


# The simulated shares carry a standard error of 0.002 to 0.0025 on 40,000 walks.
CASES = [
    Case("", {
        "h": (0.0155, 0.00005),         # "1.55 log-points below a line"
        "mean": (0.28, 0.005),          # eq:first-touch
        "mean_mo": (3.4, 0.05),         # "a little over three months"
        "median": (3.2, 0.05),          # "half of them reach it within about three trading days"
        "day": (0.0126, 0.0001),        # "in a single day ... 1.3 log-points"
        "above": (0.420, 0.0005),       # "the two terms are 42% and 38%": the first is q(E[x0])
        "back": (0.377, 0.0005),
        "reached": (0.797, 0.0005),     # "80% of the walks have reached the line"
        "sim_above": (0.420, 0.008),
        "sim_reached": (0.797, 0.008),
        "one_in_1y": (22.9, 0.1),       # "one walk in 23", "the 4% that need more than a year"
        "one_in_5y": (85.9, 0.1),       # "one in 86 after five years"
        "slow_share": (0.80, 0.005),    # "make up 80% of it"
        "ever": (1.0, 1e-12),
    }, note="from a new lot's average depth, at the real-world drift"),
    Case("--mu 0.045", {
        "nu": (0.0, 1e-12),             # "if nu is zero, every walk still reaches the line ...
        "ever": (1.0, 1e-12),           #   but the average time is infinite"
        "slow_share": (1.0, 1e-12),     #   the waits beyond any time make up all of it
    }, note="no drift in the logarithm: it arrives, after an infinite average time"),
    Case("--mu 0.025 --distance 0.693147", {
        "nu": (-0.02, 1e-9),            # "m = 0 and nu = -sigma^2/2"
        "ever": (0.50, 0.00001),        # "$50 ... reaches $100 ... a chance of only 50%"
    }, note="a price that does not grow on average, from $50 to $100"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
