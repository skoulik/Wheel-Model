"""Borrowed money: the excess return on equity, and the spread that cancels it.

    python code/examples/returns_leverage.py --gamma-s 0.25
    python code/examples/returns_leverage.py --gamma-s 0.25 --fin-spread 0.015
    python code/examples/returns_leverage.py --gamma-s 0.25 --fin-spread 0.03

Backs eq:levered-excess in section 09.  Equity earns the strategy's excess on
everything it carries and pays the financing spread on the borrowed part, which
the account's own cash -- the put's collateral and the premiums held, a share c
of the capital -- pays part of down (TODO II-35), so

    net excess on equity  =  excess*L - spread*(L - 1 - c*L).

Without the cash it would be exactly neutral at every L when the spread equals
the strategy's own excess return; with it the neutral spread is
excess*(L - 1)/(L - 1 - c*L), 1.79% at the survivable leverage against an excess
of 1.49%, falling to 1.53% at the broker's ceiling -- inside the retail spreads
of 1-3%.  Above it leverage subtracts.

Three readings, all printed together.  `equity_req` is the second ledger line of
section 04 -- gamma_p*k posted in full plus gamma_s of the shares -- and the
leverage it implies, `L_ceiling`, is the broker's own: it is where section 04's
"close to four times the excess return" comes from, and `p_liq_ceiling` is why
that number is not about any account that survives.  `L_max` is the leverage
section 11 finds survivable instead, and the ladder columns walk it across every
account type, because the article's claim is that the verdict holds at EVERY
gamma_s: leverage multiplies the wheel and a levered buy-and-hold identically,
so `diff_ladder` -- the gap between them -- merely scales by L.

Horizon-weighted, off the near-grid killed walk: the excess being levered is
section 09's own 30-year figure, not the stationary one section 11's frontier
uses.  The two differ (1.49% against section 11's 1.57%) by the put
collateral, which section 11 excludes, and by the horizon, since in dollars
per period the excess rises as the book deepens; section 09 quotes its own.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, need_occupation, resolve, run_cli   # noqa: E402
import model                                                  # noqa: E402

TITLE = "Returns: leverage, and the spread at which it is neutral"
SECTION = "sec:returns"
EQ = ["eq:levered-excess"]

# The account types of section 11's own table, in the same order.
LADDER = (1.00, 0.50, 0.25, 0.15)

# The horizons of section 09's two-ledger table, whose equity row this backs.
TABLE_HORIZONS = (5.0, 10.0, 30.0)

EXTRA = [("--eps", dict(type=float, default=0.10,
                        help="survival tolerance the leverage is capped at"))]

FIELDS = [
    ("equity_req", "equity required, gamma_p*k + gamma_s*E[I]", ".2f"),
    ("equity_frac", "  as a share of capital at market", ".1%"),
    ("table_equity", "  at 5/10/30 years, the two-ledger table's row", ".2f"),
    ("table_equity_frac", "  as a share of capital at market, 5/10/30", ".1%"),
    ("L_ceiling", "L the broker's minimum equity implies", ".2f"),
    ("dd_ceiling", "  the fall that liquidates it, 1 - f*", ".1%"),
    ("p_liq_ceiling", "  P(sold out, ever) at that leverage", ".1%"),
    ("net_ceiling", "  net excess on equity there", "+.2%"),
    ("L_max", "L_max, the leverage that survives at eps", ".4f"),
    ("net_survivable", "  net excess on equity there", "+.2%"),
    ("unlevered", "net excess unlevered (= the true excess return)", "+.2%"),
    ("neutral_spread", "the spread at which leverage is exactly neutral", ".2%"),
    ("diff_levered", "wheel minus levered buy-and-hold, at L_max", "+.3%"),
    ("L_ladder", "L_max across gamma_s = 1.00/0.50/0.25/0.15", ".4f"),
    ("net_ladder", "  net excess on equity at each", "+.2%"),
    ("diff_ladder", "  wheel minus levered buy-and-hold at each", "+.3%"),
]


def requires(cfg, measure="P", horizon=30.0, eps=0.10, **kw):
    # gamma_s, the spread and eps never touch the depth walk, so the whole
    # ladder rides on the one solve the ledger already needs.
    return [need_occupation(cfg, measure)]


def compute(cfg=None, measure="P", horizon=30.0, eps=0.10, ctx=None, **kw):
    cfg = cfg if cfg is not None else model.Config()
    occ = resolve(ctx, need_occupation(cfg, measure))
    e = model.economics(cfg, measure, occ, horizon=horizon)
    excess = e["econ_excess"]
    spread = cfg.fin_spread
    # The account's cash -- the put's collateral, posted from equity, and the
    # premiums waiting for their options to expire -- is one balance with the
    # debit in a levered account, so it is set against it and earns r_b
    # (TODO II-35).  The benchmark holds the same share of its capital in cash,
    # the share the wheel's collateral takes, and the same rule applies to it;
    # only the premiums held are the wheel's alone.
    cash = (cfg.gamma_p * e["k"] + e["premium_held"]) / e["mv_capital"]
    bh_cash = 1.0 - e["I"] / e["mv_capital"]
    # The benchmark, levered the same way: buy-and-hold scaled to the wheel's
    # equity exposure, as in returns_benchmark.py.
    bh = model.buy_hold_excess(cfg, measure) * e["I"] / e["mv_capital"]

    req = model.equity_required(cfg, e)
    table = [model.economics(cfg, measure, occ, horizon=H)
             for H in TABLE_HORIZONS]
    L_ceiling = e["mv_capital"] / req
    L_max = model.max_leverage(cfg, measure, eps)

    def ladder(gs):
        Cg = model.replace(cfg, gamma_s=gs)
        return model.max_leverage(Cg, measure, eps)

    Ls = [ladder(gs) for gs in LADDER]
    return {
        "equity_req": req,
        "equity_frac": req / e["mv_capital"],
        "table_equity": [model.equity_required(cfg, t) for t in table],
        "table_equity_frac": [model.equity_required(cfg, t) / t["mv_capital"]
                              for t in table],
        "L_ceiling": L_ceiling,
        "dd_ceiling": 1.0 - model.liquidation_barrier(L_ceiling, cfg.gamma_s),
        "p_liq_ceiling": model.liquidation_prob(cfg, measure, L=L_ceiling),
        "net_ceiling": model.levered_excess(excess, L_ceiling, spread, cash),
        "L_max": L_max,
        "net_survivable": model.levered_excess(excess, L_max, spread, cash),
        "unlevered": model.levered_excess(excess, 1.0, spread, cash),
        # Neutrality: excess*L - s*(L - 1 - cash*L) = excess at the survivable
        # leverage when s = excess*(L - 1)/(L - 1 - cash*L).  It was the excess
        # itself, at every L, until the account's cash was set against the
        # debit; that lifts it by cash*L/(L - 1 - cash*L), a fifth at L_max.
        "neutral_spread": excess * (L_max - 1) / (L_max - 1 - cash * L_max),
        "diff_levered": (model.levered_excess(excess, L_max, spread, cash)
                         - model.levered_excess(bh, L_max, spread, bh_cash)),
        "L_ladder": Ls,
        "net_ladder": [model.levered_excess(excess, L, spread, cash) for L in Ls],
        "diff_ladder": [model.levered_excess(excess, L, spread, cash)
                        - model.levered_excess(bh, L, spread, bh_cash) for L in Ls],
    }


# Moved to the running example's mu = 10% on 2026-12-11 (TODO II-44); the prose
# and the quotes beside these literals still read mu = 7% until the section is revised.
CASES = [
    Case("--gamma-s 0.25", {
        "equity_req": (2.21, 0.02),         # the capital table's new row, 30y
        "equity_frac": (0.268, 0.005),      # "about a quarter of what is committed"
        "table_equity": ([1.37, 1.71, 2.21], 0.005),  # the two-ledger table, Standard
        "table_equity_frac": ([None, None, 0.27], 0.005),  # "26% of Standard's at thirty years"
        "L_ceiling": (3.73, 0.02),          # section 04's "close to four times"
        "dd_ceiling": (0.024, 0.001),       # "1.7% below today's price"
        "p_liq_ceiling": (0.936, 0.005),    # "97.9%": not a surviving account
        "net_ceiling": (0.1550, 0.0005),    # "+5.68% at no spread at all"
        "L_max": (1.4807, 0.0005),          # section 11's survivable leverage
        "net_survivable": (0.0615, 0.0003), # "+1.69% at zero spread"
        "unlevered": (0.0415, 0.0003),      # eq:excess, unchanged at L = 1
        "neutral_spread": (0.0454, 0.0003), # the crossover, above the excess by the cash
        "diff_levered": (-0.005394, 0.00002),  # the capital-share gap, levered
        "L_ladder": ([1.0000, 1.2762, 1.4807, 1.5821], 0.0005),
        "net_ladder": ([0.0415, 0.0530, 0.0615, 0.0657], 0.0003),
        "diff_ladder": ([-0.003643, -0.004649, -0.005394, -0.005763], 0.00002),
    }, note="portfolio margin, financing at r: leverage at its most flattering"),
    Case("--gamma-s 0.25 --fin-spread 0.015", {
        "net_ceiling": (0.1155, 0.0005),    # 3.8x the exposure, +0.09pp of return
        "net_survivable": (0.0549, 0.0003), # "+1.52% at 1.5%"
        "net_ladder": ([0.0415, 0.0494, 0.0549, 0.0576], 0.0003),
    }, note="the keenest retail financing: the whole ladder within 4bp"),
    Case("--gamma-s 0.25 --fin-spread 0.03", {
        "net_ceiling": (0.0761, 0.0005),   # "-2.51%": past the crossover
        "net_survivable": (0.0483, 0.0003), # "+1.36% at 3%"
        "net_ladder": ([0.0415, 0.0457, 0.0483, 0.0495], 0.0003),
    }, note="a 3% spread: every levered row below the unlevered one"),
    Case("--gamma-s 0.25 --p-star 0.10", {
        "table_equity": ([0.76, 0.92, 1.16], 0.005),  # the two-ledger table, Conservative
        # "up to 30% of Conservative's at five": the table's largest share,
        # the same put margin beside the smallest book.
        "table_equity_frac": ([0.31, None, None], 0.005),
    }, note="the Conservative regime's equity row"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
