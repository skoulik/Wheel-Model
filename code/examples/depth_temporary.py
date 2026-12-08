"""A price that partly comes back: the temporary parts at a given sigma.

    python code/examples/depth_temporary.py
    python code/examples/depth_temporary.py --sigma 0.30

Backs eq:variance-split and eq:conditional-return in section 06.  Closed form
throughout: the fitted shares and half-lives (Config's temp_idio, temp_fast and
temp_slow, which `code/reversion.py` measures on the Dividend Aristocrats) set
each temporary part's variance rate as a fraction of sigma^2, and everything
printed follows from those by `model._temp_params` and `model._temp_put`.  The
shares are held as fractions of sigma^2, so at any other sigma the permanent
part keeps the same 80% of the variance.
"""

import os
import sys
from math import log, sqrt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, run_cli                    # noqa: E402
import model                                                   # noqa: E402

TITLE = "A price that partly comes back: the temporary parts"
SECTION = "sec:depth"
EQ = ["eq:variance-split", "eq:conditional-return"]

FIELDS = [
    ("share_f", "fast part's share of sigma^2, sigma_f^2 / sigma^2", ".2%"),
    ("share_s", "slow part's share, sigma_s^2 / sigma^2", ".2%"),
    ("half_f", "  half-lives in sessions, fast / slow", ".1f"),
    ("sigma_p", "permanent volatility sigma_P", ".2%"),
    ("keep", "  sigma_P^2 / sigma^2", ".3f"),
    ("spread", "spread of each part, sd of u_f / u_s", ".2%"),
    ("convexity", "(sigma_f^2 + sigma_s^2)/2, mu_t's average above mu", ".2%"),
    ("week", "a week's variance below sigma^2 * tau_p", ".1%"),
]


def requires(cfg, measure="P", horizon=None, **kw):
    return []


def compute(cfg=None, measure="P", horizon=None, ctx=None, **kw):
    cfg = cfg if cfg is not None else model.Config()
    C = model.replace(cfg, temp="fitted")
    P = model._temp_params(C)
    s2 = C.sigma ** 2
    put = model._temp_put(C)
    return {
        "share_f": P["fast"][1] / s2,
        "share_s": P["slow"][1] / s2,
        "half_f": [log(2) / P[k][0] * model.TEMP_SESSIONS for k in ("fast", "slow")],
        "sigma_p": sqrt(P["sp2"]),
        "keep": P["sp2"] / s2,
        "spread": [sqrt(P[k][2]) for k in ("fast", "slow")],
        "convexity": model.temp_convexity(C),
        "week": 1 - put["V"] / (s2 * C.tau_p),
    }


CASES = [
    Case("", {
        "share_f": (0.10, 0.005),       # "each temporary part a tenth of sigma^2"
        "share_s": (0.10, 0.005),
        "sigma_p": (0.178, 0.0005),     # "sigma_P = 17.8%"
        "keep": (0.80, 0.005),          # section 10: "sigma_P^2 is 0.80 sigma^2"
        "convexity": (0.0041, 0.00005),  # "0.41% a year at the running example"
        "week": (0.03, 0.005),          # "a variance 3% below sigma^2 tau_p"
    }, note="the running example, sigma = 20%"),
    Case("--sigma 0.30", {
        "keep": (0.80, 0.005),          # "0.80 sigma^2 at every sigma"
    }, note="the shares are fractions of sigma^2, so the permanent share holds"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
