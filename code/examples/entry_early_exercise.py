"""How often a call is exercised early, and what the right to do it is worth.

    python code/examples/entry_early_exercise.py
    python code/examples/entry_early_exercise.py --sigma 0.30
    python code/examples/entry_early_exercise.py --delta 0.04

`entry_pricing.py` backs eq:early-exercise-call in section 05, the threshold a
call must pass, and draws it.  This module asks what the threshold comes to: a dividend
is paid every quarter, each call held is exercised on the last day before the
shares go ex-dividend whenever that beats holding it, and the figures are
averaged over the calls the wheel sells, a lot at a time, at the depths the
census finds them.

One line is a check.  `model.call_early_exercise` assumes that the day before
the shares go ex-dividend is the only one worth considering; a binomial tree,
which shares no code with it and may exercise at any step, prices the same call
both ways, and the difference must be the same.

A call here lasts a quarter at most, so that it meets one dividend at most; past
that every line prints as --.
"""

import os
import sys
from math import exp, sqrt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, run_cli                    # noqa: E402
import model                                                   # noqa: E402

TITLE = "Entry: calls exercised early"
SECTION = "sec:entry"
EQ = []     # entry_pricing.py owns the threshold, eq:early-exercise-call

STEPS = 400             # of the tree
DEPTH_STEP = 0.001      # of the sum over the entry law

FIELDS = [
    ("inside", "share of calls with a dividend in their life", ".1%"),
    ("chance_new", "a new lot's first call, chance of early exercise", ".2%"),
    ("chance", "every call the wheel sells, the same chance", ".2%"),
    ("worth", "  what the right is worth, per call, of the lot's value", ".4%"),
    ("worth_year", "  and over a year of calls", ".3%"),
    ("points", "  a new lot's, in volatility points", ".2f"),
    ("one", "one call at the mean entry depth, worth by the integral", ".5%"),
    ("tree_gap", "  less the same by a binomial tree", ".5%"),
]


def _tree(C, x, t, D, steps=STEPS):
    """American less European call by a binomial tree, D paid at t.  The tree
    carries the price less the dividend's present value."""
    dt = C.tau_c / steps
    up = exp(C.sigma_iv * sqrt(dt))
    q = (exp(C.r * dt) - 1 / up) / (up - 1 / up)
    disc, K = exp(-C.r * dt), exp(x)
    start = 1 - D * exp(-C.r * t)
    am = [max(start * up ** (2 * j - steps) - K, 0.0) for j in range(steps + 1)]
    eu = list(am)
    for i in range(steps - 1, -1, -1):
        owed = D * exp(-C.r * (t - i * dt)) if i * dt <= t else 0.0
        eu = [disc * (q * eu[j + 1] + (1 - q) * eu[j]) for j in range(i + 1)]
        am = [max(disc * (q * am[j + 1] + (1 - q) * am[j]),
                  start * up ** (2 * j - i) + owed - K) for j in range(i + 1)]
    return am[0] - eu[0]


def requires(cfg, measure="P", horizon=None, **kw):
    return []


def compute(cfg=None, measure="P", horizon=None, ctx=None, **kw):
    cfg = cfg if cfg is not None else model.Config()
    if cfg.tau_c > 0.25:
        return {key: None for key, _, _ in FIELDS}
    chance, worth = model.book_early_exercise(cfg, measure, horizon)

    # A new lot, over the law of the depth it enters at.
    _, _, mean_x0, dens = model.entry_law(cfg, measure)
    total = new_c = new_w = 0.0
    n = int(12 * cfg.sigma * sqrt(cfg.tau_p) / DEPTH_STEP) + 1
    for i in range(n):
        x = (i + 0.5) * DEPTH_STEP
        c, v = model.call_early_exercise(cfg, measure, x)
        total += dens(x)
        new_c += dens(x) * c
        new_w += dens(x) * v
    k = exp(mean_x0)
    bump = 1e-4
    vega = (model.bs_call(1.0, k, cfg.tau_c, cfg.sigma_iv + bump, cfg.r, cfg.delta)
            - model.bs_call(1.0, k, cfg.tau_c, cfg.sigma_iv - bump, cfg.r,
                            cfg.delta)) / (2 * bump)

    # The check: one dividend, on one day, the middle of the last quarter of the
    # call's life, where the right is worth most.
    D, t = cfg.delta / 4, cfg.tau_c * 7 / 8
    one = model.call_early_exercise(cfg, measure, mean_x0, day=t)[1]
    return {
        "inside": cfg.tau_c / 0.25 if cfg.delta > 0 else 0.0,
        "chance_new": new_c / total,
        "chance": chance,
        "worth": worth,
        "worth_year": worth / cfg.tau_c,
        "points": 100 * new_w / total / vega,
        "one": one,
        "tree_gap": one - _tree(cfg, mean_x0, t, D),
    }


CASES = [
    Case("", {
        "inside": (0.3077, 0.0001),     # section 05: "about one call in three"
        "chance_new": (0.0453, 0.0005),  # "4.5% of the first calls on new lots"
        "chance": (0.0092, 0.0002),     # "0.9% of all the calls the wheel sells"
        "worth": (3.29e-5, 3e-7),
        "worth_year": (0.00043, 5e-6),  # "about 0.04% of the lots' value a year"
        "points": (0.15, 0.005),
        "one": (0.001444, 1e-6),
        "tree_gap": (0.0, 1.5e-5),      # a hundredth of the figure it checks
    }, note="the running example"),
    Case("--p-star 0.10", {
        "tree_gap": (0.0, 1.5e-5),
    }, note="the Conservative setting"),
    Case("--sigma 0.30 --delta 0.04", {
        "tree_gap": (0.0, 2.5e-5),
    }, note="a more volatile stock with a larger dividend"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
