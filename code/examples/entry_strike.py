"""The strike dial: pick an assignment probability, read off the strike.

    python code/examples/entry_strike.py
    python code/examples/entry_strike.py --p-star 0.10
    python code/examples/entry_strike.py --p-star 0.10 --sigma 0.30
    python code/examples/entry_strike.py --tau-p 0.0769

Backs eq:kstar and eq:p-screen in section 05.  Closed form throughout, so
there is nothing expensive to declare -- this is the exemplar for a module
that needs no walk.  See `holding_time.py` for one that does.
"""

import os
import sys
from math import sqrt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, run_cli                   # noqa: E402
import model                                                  # noqa: E402

TITLE = "Entry: the strike dial"
SECTION = "sec:entry"
EQ = ["eq:kstar", "eq:p-screen", "eq:screen-gap", "eq:gap-prob"]

FIELDS = [
    ("k", "k*, strike fraction", ".4f"),
    ("otm", "out of the money", ".2%"),
    ("move", "  sigma*sqrt(tau_p), the spread of the put's move", ".2%"),
    ("p_real", "realized assignment rate", ".2%"),
    ("p_screen", "p_screen = N(-d2), the screen's number", ".2%"),
    ("sharpe", "  the asset's Sharpe ratio, (mu - r)/sigma", ".4f"),
    ("gap_z", "  the two worlds' gap, in d2 units", ".4f"),
    ("gap_p", "  eq:gap-prob, the same gap in probability", ".4f"),
    ("gap_p_lin", "  its approximation, phi(N^-1(p*)) times the gap", ".4f"),
    ("delta", "delta, what the screen shows instead", ".2%"),
]


def requires(cfg, measure="P", horizon=None, **kw):
    return []


def compute(cfg=None, measure="P", horizon=None, ctx=None, **kw):
    cfg = cfg if cfg is not None else model.Config()
    k, p_real, _, _ = model.entry_law(cfg, measure)
    return {
        "k": k,
        "otm": 1 - k,
        "move": cfg.sigma * sqrt(cfg.tau_p),
        "p_real": p_real,
        "p_screen": model.screen_prob(cfg, measure),
        # gap_z is this times sqrt(tau_p), which is what makes eq:screen-gap
        # checkable by eye: 0.25 * sqrt(1/52) = 0.0347.
        "sharpe": (cfg.mu - cfg.r) / cfg.sigma,
        "gap_z": model.screen_gap(cfg),
        "gap_p": model.screen_gap(cfg, in_prob=True),
        "gap_p_lin": model.phi(model.Ninv(p_real)) * model.screen_gap(cfg),
        "delta": model.put_delta(cfg, measure),
    }


CASES = [
    Case("", {
        "k": (0.9780, 0.0005),          # section 05: "k* ~ 0.9780"
        "otm": (0.0220, 0.0005),        # "about 2.2% below today's price"
        "move": (0.0277, 0.0005),       # "2.8% in the running example"
        "p_real": (0.20, 1e-9),         # p* is real-world: no correction
        "p_screen": (0.2098, 0.0002),   # "this gives 21.0%"
        "sharpe": (0.25, 0.0005),       # section 05: "or 0.25 in the running example"
        "gap_z": (0.0347, 0.0005),      # eq:screen-gap, the shift in d2
        # Exact, not the linearization: this must equal p_screen - p_real to
        # the digit, which is what makes the two readings above consistent.
        "gap_p": (0.009847, 1e-6),
        "gap_p_lin": (0.0097, 5e-5),    # the derivations: "0.0097 against the
                                        # exact 0.0098"
        "delta": (0.20185, 1e-4),       # section 05: "the delta is 20.2 cents".  Not
                                        # N(-d1) = 0.20195: see put_delta.
    }, note="Standard regime"),
    Case("--measure Q", {
        "k": (0.9770, 0.0005),
    }, note="the same dial read under the pricing drift"),
    Case("--p-star 0.10", {
        "k": (0.9661, 0.0005),          # "k* ~ 0.9661, about 3.4% below"
        "otm": (0.0339, 0.0005),
        "gap_p": (0.00622, 1e-5),       # "it is 0.6 of a point"
    }, note="Conservative regime"),
    Case("--p-star 0.10 --sigma 0.30", {
        "otm": (0.0514, 0.0002),        # "5.1% below the price for a stock
                                        # with 30% volatility"
    }, note="a more volatile stock, at the same setting"),
    Case("--tau-p 0.0769", {
        "otm": (0.0416, 0.0002),        # "a four-week put has its strike 4.2%
                                        # below the price"
    }, note="a longer put, at the same setting"),
    Case("--tau-p 1", {
        "p_screen": (0.2771, 0.001),    # "the delta is 21% and the chance is
        "delta": (0.2090, 0.001),       # 28%": no longer close
    }, note="a one-year put, where the delta is no longer near the chance"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
