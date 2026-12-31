"""The depth process: its drift nu, one period's step, and where nu vanishes.

    python code/examples/depth_walk.py
    python code/examples/depth_walk.py --measure Q
    python code/examples/depth_walk.py --sigma 0.30      # nu falls to zero

Backs eq:depth-def, eq:depth-walk and eq:nu in section 06.  Closed form
throughout -- nu = m - sigma^2/2 and the per-period drift and jostle are
time-scalings of it -- so there is nothing expensive to declare.  All three
come from `model.py`: nu from `criteria()`, the per-period step and drift
from `period_step()` and `period_drift()`, and the average entry depth from
`entry_mean()`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, run_cli                    # noqa: E402
import model                                                   # noqa: E402

TITLE = "The depth walk: drift, jostle, and where nu vanishes"
SECTION = "sec:depth"
EQ = ["eq:depth-def", "eq:depth-walk", "eq:nu"]

FIELDS = [
    ("m", "price drift m = (mu or r) - delta", ".2%"),
    ("nu", "drift nu = m - sigma^2/2", ".2%"),
    ("jostle", "one period's jostle sigma*sqrt(tau_c)", ".4f"),
    ("drift_step", "one period's drift nu*tau_c", ".4f"),
    ("ratio", "  jostle as a multiple of drift (noise vs drift)", ".1f"),
    ("catch_up", "years until the drift equals the spread, (sigma/nu)^2", ".1f"),
    ("drift_only", "months for the drift alone to undo the average entry depth", ".1f"),
]


def requires(cfg, measure="P", horizon=None, **kw):
    return []


def compute(cfg=None, measure="P", horizon=None, ctx=None, **kw):
    cfg = cfg if cfg is not None else model.Config()
    m, _ = cfg.world(measure)
    nu = model.criteria(cfg, measure)["nu"]
    jostle = model.period_step(cfg, measure)
    drift_step = model.period_drift(cfg, measure)
    # nu = 0 arrives as float noise, or as the last digit of a rounded sigma, not
    # as 0; a drift under 0.0001% a year is none, and what divides by it is inf.
    flat = abs(nu) < 1e-6
    return {
        "m": m,
        "nu": nu,
        "jostle": jostle,
        "drift_step": drift_step,
        "ratio": float("inf") if flat else jostle / drift_step,
        # after t years the drift has moved the depth by nu*t and the spread of
        # the random part is sigma*sqrt(t); they are equal at t = (sigma/nu)^2
        "catch_up": float("inf") if flat else (cfg.sigma / nu) ** 2,
        # a drift that is not above zero never brings a lot back
        "drift_only": (12 * model.entry_mean(cfg, measure) / nu
                       if nu > 0 and not flat else float("inf")),
    }


CASES = [
    Case("", {
        "m": (0.075, 0.0005),           # section 05: "delta = 2.5%, so m = 7.5%"
        "nu": (0.055, 0.0005),          # section 06: "nu = 10% - 2.5% - 2% = 5.5%"
        # Tolerances here are tighter than the article's own rounding on
        # purpose: these two set the scale of everything downstream, and the
        # checks they replaced in verify_examples.py pinned them to 1e-5.
        "jostle": (0.05547, 0.00002),   # "0.2 x sqrt(1/13) = 0.055"
        "drift_step": (0.004231, 0.000002),  # "0.055 / 13 = 0.0042"
        "ratio": (13.1, 0.1),           # 5.5 log-points against 0.4
        "catch_up": (13.2, 0.1),        # "more than a decade for the drift to catch up"
        "drift_only": (3.38, 0.02),     # "a little over three months"
    }, note="Standard regime, real world"),
    Case("--measure Q", {
        "m": (0.025, 0.0005),           # m = r - delta = 5% - 2.5%
        "nu": (0.005, 0.0005),          # "nu = 5% - 2.5% - 2% = 0.5% a year"
    }, note="the drift that option prices imply"),
    Case("--sigma 0.3872983", {
        "nu": (0.0, 1e-6),              # "sigma ~ 39% would cut nu ... to zero"
    }, note="the volatility at which nu vanishes, sqrt(2(mu - delta))"),
    Case("--n 13", {
        # section 06 sets the four-week jostle against a quarterly one to show
        # that depth is only ever measured in units of one period's step.
        "jostle": (0.1000, 0.0002),     # "0.100 on a quarterly one"
    }, note="a quarterly call clock, the comparison section 06 draws"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
