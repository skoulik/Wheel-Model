"""The two capitals: market value, cost basis, and the gap between them.

    python code/examples/returns_capital.py
    python code/examples/returns_capital.py --p-star 0.10
    python code/examples/returns_capital.py --measure Q

Backs eq:capital in section 09.  Two quantities can be called "the capital",
and the section is emphatic about which is which: **market value** is the
right denominator for a return (it is what selling the book would release),
while **cost basis** is what a spreadsheet of purchases produces and is *not*
a return denominator.  The labels below keep the two apart.

Horizon-weighted (both capitals grow with the standing inventory), so it
hangs off the near-grid killed walk; see `holding_time.py`.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, need_occupation, resolve, run_cli   # noqa: E402
import model                                                  # noqa: E402

TITLE = "Returns: market value vs cost basis"
SECTION = "sec:returns"
EQ = ["eq:capital"]

FIELDS = [
    ("inv", "E[I], lots held (at market)", ".2f"),
    ("mv_capital", "capital, MARKET VALUE (the return denominator)", ".2f"),
    ("capital", "capital, COST BASIS (a spreadsheet of purchases)", ".2f"),
    ("lots_basis", "  of which the lots' bases", ".2f"),
    ("basis_per_lot", "  a lot's basis on average, in today's share prices", ".2f"),
    ("gap", "  gap (cost basis - market value)", ".2f"),
    ("gap_per_lot", "  gap per lot", ".2f"),
    ("deep_gap", "  share of the gap in lots deeper than 50 log-points", ".1%"),
]

# Where the section draws the line between deep lots and the rest: the same 50
# log-points as section 08's deep-share row, so the two shares are of one set.
DEEP = 0.50


def requires(cfg, measure="P", horizon=30.0, **kw):
    return [need_occupation(cfg, measure)]


def _deep_gap_share(cfg, measure, horizon, e):
    """The share of the gap carried by lots deeper than DEEP.

    A lot at depth x has basis e^x * (1 - c_p/k) of today's price against a
    market value of 1, so its share of the gap is that difference, weighted by
    held time in the census.
    """
    f = 1 - e["c_p"] / e["k"]

    def share(h):
        xs, w = model.census_weights(cfg, measure, horizon=horizon, h=h)
        loss = [wi * (math.exp(x) * f - 1) for x, wi in zip(xs, w)]
        return sum(l for x, l in zip(xs, loss) if x >= DEEP) / sum(loss)
    return model.near(share)            # the near grid's pair (TODO II-32)


def compute(cfg=None, measure="P", horizon=30.0, ctx=None, **kw):
    cfg = cfg if cfg is not None else model.Config()
    occ = resolve(ctx, need_occupation(cfg, measure))
    e = model.economics(cfg, measure, occ, horizon=horizon)
    # E[Capital] = gamma_p*k + E[I]: the put margin plus inventory at market
    # (mv_capital), against the accumulated cost basis (capital).  The margin
    # is in both, so the gap is the lots' alone.
    lots_basis = e["capital"] - cfg.gamma_p * e["k"]
    return {
        "inv": e["I"],
        "mv_capital": e["mv_capital"],
        "capital": e["capital"],
        "lots_basis": lots_basis,
        "basis_per_lot": lots_basis / e["I"],
        "gap": e["capital"] - e["mv_capital"],
        "gap_per_lot": (e["capital"] - e["mv_capital"]) / e["I"],
        "deep_gap": _deep_gap_share(cfg, measure, horizon, e),
    }


CASES = [
    Case("", {
        "inv": (8.04, 0.05),           # section 09: "8.04 lots held on average"
        "mv_capital": (8.23, 0.05),    # "brings the total to 8.23"; eq:capital
        "capital": (11.17, 0.06),       # "the margin ... brings the total to 11.17"
        "lots_basis": (10.97, 0.06),    # "the bases come to 10.97"
        "basis_per_lot": (1.37, 0.005),  # "1.37 share prices a lot on average"
        "gap": (2.9, 0.1),              # "the gap between them -- 2.9 share prices"
        "gap_per_lot": (0.37, 0.005),   # "or 0.37 a lot"
        "deep_gap": (0.56, 0.005),      # "account for 56% of the gap"
    }, note="Standard regime, 30y"),
    Case("--p-star 0.10", {
        "inv": (3.88, 0.05),            # Conservative: "lots held 3.88"
        "mv_capital": (4.07, 0.05),     # "capital (market) 4.07"
        "capital": (5.48, 0.06),        # "capital (cost) 5.48"
    }, note="Conservative regime"),
    # The cadence sweep of section 09 ("The one dial the model says is free").
    # What cadence really sets is the capital the position needs -- 8.23 share
    # prices a name at weekly against 2.52 at quarterly -- and how much of its
    # exposure the calls sell.  The weekly column is the default Case
    # above; the excess each row earns is in returns_benchmark.py.  n = 4
    # throughout, so the call period stays four put periods.
    Case("--tau-p 0.0384615385", {
        "inv": (5.73, 0.05),            # the table: "biweekly  lots held 5.73"
        "mv_capital": (5.92, 0.05),     # "capital (market) 5.92"
    }, note="biweekly cadence, n = 4"),
    Case("--tau-p 0.0833333333", {
        "inv": (3.94, 0.05),            # "monthly  3.94"
        "mv_capital": (4.13, 0.05),     # "4.13"
    }, note="monthly cadence, n = 4"),
    Case("--tau-p 0.25", {
        "inv": (2.33, 0.05),            # "quarterly  2.33"
        "mv_capital": (2.52, 0.05),     # "2.52"
    }, note="quarterly cadence, n = 4"),
    # The dividend sweep of section 09 ("Dividends, resolved"): yield "nearly
    # double[s] the inventory and more than double[s] the cost-basis capital".  The δ = 2.5% column is
    # the default Case above; the true excess each row earns is in
    # returns_benchmark.py, and ν in stability_criteria.py.
    Case("--delta 0.0", {
        "inv": (6.26, 0.05),            # the table: "δ 0%  lots held 6.26"
        "mv_capital": (6.46, 0.05),     # "capital (market) 6.46"
        "capital": (8.08, 0.10),       # "capital (cost) 8.08"
    }, note="no dividend"),
    Case("--delta 0.01", {
        "inv": (6.89, 0.05),            # "δ 1%  6.89"
        "mv_capital": (7.08, 0.05),     # "7.08"
        "capital": (9.12, 0.10),       # "9.12"
    }, note="a 1% yielder"),
    Case("--delta 0.04", {
        "inv": (9.50, 0.05),           # "δ 4%  9.50"
        "mv_capital": (9.69, 0.05),    # "9.69"
        "capital": (14.04, 0.10),       # "14.04"
    }, note="a 4% yielder"),
    Case("--delta 0.06", {
        "inv": (12.03, 0.05),           # "δ 6%  12.03"
        "mv_capital": (12.22, 0.05),    # "12.22"
        "capital": (19.80, 0.10),       # "19.80" -- on the capital boundary, a non-converging snapshot
    }, note="a 6% yielder, on the capital boundary"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
