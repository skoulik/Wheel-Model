"""The benchmark that matters: the wheel against owning the stock.

    python code/examples/returns_benchmark.py
    python code/examples/returns_benchmark.py --p-star 0.10
    python code/examples/returns_benchmark.py --measure Q

Backs eq:excess-return (defined in section 04, applied in section 09).  T-bills
are the wrong comparison: the wheel keeps almost all its capital in equity, so
the question is not whether it beats cash but whether it beats owning the same
stock.  Buy-and-hold earns mu - r - w*delta over the risk-free rate; scaled by
the wheel's capital in shares it is the operator's own alternative.  In
dollars per period (TODO II-34) the wheel trails it by about 0.4 points at
thirty years: per unit of the exposure the book actually carries, its delta
averaged over each option's life, the wheel earns what the stock does less the
withholding, and the shortfall is exactly the exposure its calls sell.

Horizon-weighted (equity exposure and the wheel's excess both move with the
standing inventory); hangs off the near-grid killed walk.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, need_occupation, resolve, run_cli   # noqa: E402
import model                                                  # noqa: E402

TITLE = "Returns: the wheel against buy-and-hold"
SECTION = "sec:strategy"
EQ = ["eq:excess-return", "eq:delta-return", "eq:life-delta"]

FIELDS = [
    ("wheel", "the wheel's true excess return", ".2%"),
    ("equity_frac", "  wheel equity exposure (% of capital)", ".1%"),
    ("buy_hold", "buy & hold excess, mu - r - w*delta", ".3%"),
    ("buy_hold_adj", "  equity-adjusted to the wheel's exposure", ".2%"),
    ("difference", "wheel minus equity-adjusted buy & hold", ".2%"),
    # The book's delta, each option's averaged over its life with its drift
    # (model.book_delta_life): a share less its call's, plus the short put's.
    # Black-Scholes's result -- an instrument earns its delta times the stock's
    # -- then holds exactly, so the gap to the equity-adjusted stock is the
    # exposure the calls sell, (shares - delta)*(mu - r), and the gap to the
    # delta-scaled stock is the withholding on those shares, nothing else.
    ("delta_frac", "  the book's delta (% of capital)", ".1%"),
    ("calls_sold", "    the exposure the calls take away", ".1%"),
    ("put_adds", "    the exposure the put adds back", ".2%"),
    ("buy_hold_delta", "  buy & hold scaled to the book's delta", ".2%"),
    ("difference_delta", "wheel minus delta-scaled buy & hold", ".3%"),
    ("exposure_sold", "  the exposure the calls sell, at mu - r", ".3%"),
    # The usual shortcut: each option's delta at the moment it is sold, what a
    # broker's screen shows (model.book_delta).  It overstates the exposure by
    # the drift of delta over an option's life.
    ("delta_sale_frac", "  the book's delta at sale (% of capital)", ".2%"),
    ("shortcut", "  what the shortcut adds to the delta-scaled gap", ".3%"),
]


def requires(cfg, measure="P", horizon=30.0, **kw):
    return [need_occupation(cfg, measure)]


def compute(cfg=None, measure="P", horizon=30.0, ctx=None, **kw):
    cfg = cfg if cfg is not None else model.Config()
    occ = resolve(ctx, need_occupation(cfg, measure))
    e = model.economics(cfg, measure, occ, horizon=horizon)
    cap = e["mv_capital"]
    equity_frac = e["I"] / cap                  # section 09's "98%"
    buy_hold = model.buy_hold_excess(cfg, measure)
    buy_hold_adj = buy_hold * equity_frac
    difference = e["econ_excess"] - buy_hold_adj
    m, _ = cfg.world(measure)
    premium = m + cfg.delta - cfg.r             # the stock's own, mu - r
    inv, put = model.book_delta_life(cfg, measure, horizon=horizon)
    delta_frac = float((e["I"] * inv + put) / cap)
    buy_hold_delta = buy_hold * delta_frac
    inv_s, put_s = model.book_delta(cfg, measure, 0.0, horizon=horizon)
    delta_sale = float((e["I"] * inv_s + put_s) / cap)
    return {
        "wheel": e["econ_excess"],
        "equity_frac": equity_frac,
        "buy_hold": buy_hold,
        "buy_hold_adj": buy_hold_adj,
        "difference": difference,
        "delta_frac": delta_frac,
        "calls_sold": float(e["I"] * (1.0 - inv) / cap),
        "put_adds": float(put / cap),
        "buy_hold_delta": buy_hold_delta,
        "difference_delta": e["econ_excess"] - buy_hold_delta,
        "exposure_sold": (equity_frac - delta_frac) * premium,
        "delta_sale_frac": delta_sale,
        "shortcut": (delta_sale - delta_frac) * buy_hold,
    }


CASES = [
    Case("", {
        "wheel": (0.0415, 0.0001),          # section 09: "The 4.15%"; the table's 30 y
        "equity_frac": (0.976, 0.0005),     # "98% at the thirty-year mark"; "97.6% at thirty"
        "buy_hold": (0.04625, 0.00001),     # "mu - r - w*delta = +4.625%"
        "buy_hold_adj": (0.0452, 0.0001),   # "the same capital in the stock  +4.52%"
        "difference": (-0.00364, 0.00002),  # "difference  -0.36%"; "a third of a point"
        # The identities the structural checks hold exactly: the gap to the
        # equity-adjusted stock is minus the exposure sold, and to the
        # delta-scaled stock 0.375% of withholding on the 7.3 points of capital
        # between shares and delta, by hand: 0.00375*(0.9760 - 0.9030).
        "exposure_sold": (0.00364, 0.00002),
        "delta_frac": (0.903, 0.0005),      # "leaves 90.3%"
        "calls_sold": (0.097, 0.0005),      # "less 9.7"
        "put_adds": (0.0240, 0.0005),       # "plus 2.4"
        "buy_hold_delta": (0.0418, 0.0001), # "the stock, scaled to the book's delta  +4.18%"
        "difference_delta": (-0.00027, 0.00002),  # "the wheel, minus it  -0.027%"; "2.7"
        "delta_sale_frac": (0.9081, 0.0001),     # the shortcut: "90.8%"
        "shortcut": (0.000216, 0.000005),        # "about three basis points wider at five years and two at thirty"
    }, note="Standard regime, 30y"),
    Case("--p-star 0.10", {
        "wheel": (0.0404, 0.0001),          # Conservative: "true excess +4.04%"
        "buy_hold_adj": (0.0441, 0.0001),   # "against a benchmark ... +4.41% against +4.52%"
        "difference": (-0.00369, 0.00002),  # the Conservative row: "-0.37%" at 30 y
        "difference_delta": (-0.00028, 0.00002),
    }, note="Conservative regime"),

    # The volatility-risk-premium sweep of section 09: the excess a richer quote
    # buys, and the gap over buy-and-hold that grows with it -- "about 63 basis
    # points of excess return" a volatility point.  (Premiums per year are in returns_income.py.)
    Case("--iv-spread 0.005", {
        "wheel": (0.0446, 0.0001),          # the table: "20.5%  +4.46%"
        "difference": (-0.0005, 0.0001),     # "vs buy-and-hold  -0.05%"
    }, note="sigma_IV = 20.5%"),
    Case("--iv-spread 0.010", {
        "wheel": (0.0478, 0.0001),          # "21.0%  +4.78%"
        "difference": (0.0026, 0.0001),     # "+0.26%"
    }, note="sigma_IV = 21.0%"),
    # 1.5 points is the top of the single-name range section 09 now quotes
    # (Bakshi & Kapadia: 1.07 dropping dividend payers, 1.5 across all
    # options), so the range is bracketed by checks rather than interpolated.
    Case("--iv-spread 0.015", {
        "wheel": (0.0509, 0.0001),          # the table: "21.5%  +5.09%"
        "difference": (0.0058, 0.0001),     # "vs buy-and-hold  +0.58%"
    }, note="sigma_IV = 21.5%, the top of the single-name range"),
    Case("--iv-spread 0.020", {
        "wheel": (0.0542, 0.0001),          # "22.0%  +5.42%"
        "difference": (0.0090, 0.0001),     # "+0.90%"
    }, note="sigma_IV = 22.0%, two vol points dear"),

    # The cadence sweep of section 09: a point across a thirteenfold change in
    # how often a put is written, and none of it edge, which is the section's
    # "the one dial the model says is free".  n = 4 throughout, so tau_c moves
    # with tau_p and the call period stays four put periods.  These are the
    # first Cases in the suite to vary --tau-p, and they were wrong until
    # INF-6: the harness pinned `cadence` at 1/52, so --tau-p 0.08333 sold a
    # monthly put every WEEK and reported +1.74% here instead of +1.56%.
    Case("--tau-p 0.0384615385", {
        "wheel": (0.0397, 0.0001),          # the table: "biweekly  +3.97%"
        "difference": (-0.0051, 0.0001),     # "vs buy-and-hold  -0.51%"
    }, note="biweekly cadence, n = 4"),
    Case("--tau-p 0.0833333333", {
        "wheel": (0.0368, 0.0001),          # "monthly  +3.68%"
        "difference": (-0.0073, 0.0001),    # "-0.73%"
    }, note="monthly cadence, n = 4"),
    Case("--tau-p 0.25", {
        "wheel": (0.0306, 0.0001),          # "quarterly  +3.06%"
        "difference": (-0.0122, 0.0001),    # "-1.22%"
    }, note="quarterly cadence, n = 4"),
    # The residual tilt the section admits to: at a FLAT premium the model
    # harvests more per point the faster it writes, because premium volume goes
    # as 1/sqrt(tau).  63bp weekly against 56 monthly -- the wrong way round
    # against the record, which is the whole point of the subsection.
    Case("--tau-p 0.0833333333 --iv-spread 0.010", {
        "wheel": (0.0424, 0.0001),          # "63 basis points a point at weekly against 56 at monthly"
    }, note="monthly at one vol point, for the per-point harvest"),

    # The dividend sweep of section 09: the true excess falls 58bp across it, less
    # than the withholding takes from the stock itself, 82 -- so the gap over a
    # buy-and-hold that pays the same tax is the exposure the calls sell, and it
    # "narrows as the yield rises, from 47 basis points to 24".  (Lots and capital
    # are in returns_capital.py.)
    Case("--delta 0.0", {
        "wheel": (0.0438, 0.0001),          # the table: "δ 0%  +4.38%"
        "difference": (-0.0047, 0.0003),     # "from 47 basis points"
    }, note="no dividend"),
    Case("--delta 0.01", {
        "wheel": (0.0429, 0.0001),          # "δ 1%  +4.29%"
        "difference": (-0.0043, 0.0003),
    }, note="a 1% yielder"),
    Case("--delta 0.04", {
        "wheel": (0.0401, 0.0001),          # "δ 4%  +4.01%"
        "difference": (-0.0031, 0.0003),
    }, note="a 4% yielder"),
    Case("--delta 0.06", {
        "wheel": (0.0380, 0.0001),          # "δ 6%  +3.80%" -- a non-converging snapshot
        "difference": (-0.0024, 0.0003),   # "to 24"
    }, note="a 6% yielder, on the capital boundary"),

    # The benchmark tables' other horizons, and the Conservative regime beside
    # them.  The collateral footnote these cases used to back is gone: since
    # TODO II-35 the collateral earns r inside the ledger, and Standard and
    # Conservative agree on both gaps to a basis point.
    Case("--horizon 5", {
        "wheel": (0.0390, 0.0001),          # the benchmark tables' 5 y column
        "equity_frac": (0.960, 0.0005),     # "96.0% in the stock at five years"
        "buy_hold_adj": (0.0444, 0.0001),   # "+4.44%"
        "difference": (-0.00536, 0.00002),  # "-0.54%"; "half a point at five"
        "exposure_sold": (0.00536, 0.00002),
        "delta_frac": (0.853, 0.0005),      # "leaving 85.3%"
        "calls_sold": (0.147, 0.0005),      # "The calls take 14.7 points"
        "put_adds": (0.0402, 0.0005),       # "the put adds 4.0 back"
        "buy_hold_delta": (0.0395, 0.0001), # "+3.95%"
        "difference_delta": (-0.00040, 0.00002),  # "-0.040%"; "4.0 basis points"
        "delta_sale_frac": (0.8601, 0.0001),     # the shortcut: "86.0%"
        "shortcut": (0.000328, 0.000005),        # "about three basis points wider at five years"
    }, note="Standard, five years"),
    Case("--horizon 10", {
        "wheel": (0.0403, 0.0001),          # the 10 y column
        "buy_hold_adj": (0.0448, 0.0001),   # "+4.48%"
        "difference": (-0.00452, 0.00002),  # "-0.45%"
        "delta_frac": (0.878, 0.0005),
        "buy_hold_delta": (0.0406, 0.0001), # "+4.06%"
        "difference_delta": (-0.00034, 0.00002),  # "-0.034%"
        "shortcut": (0.000272, 0.000005),
    }, note="Standard, ten years"),
    Case("--p-star 0.10 --horizon 5", {
        "wheel": (0.0373, 0.0001),
        "difference": (-0.00535, 0.00002),  # the Conservative row, 5 y: "-0.54%"
        "difference_delta": (-0.00040, 0.00002),
    }, note="Conservative, five years"),
    Case("--p-star 0.10 --horizon 10", {
        "wheel": (0.0388, 0.0001),
        "difference": (-0.00456, 0.00002),  # the Conservative row, 10 y: "-0.46%"
        "difference_delta": (-0.00034, 0.00002),
    }, note="Conservative, ten years"),
    Case("--mu 0.13", {
        "wheel": (0.0662, 0.0001),      # "at the twentieth century's mu ~ 13% it earns
        "difference": (-0.0076, 0.0001),  # +6.62% at thirty years and trails by 0.76"
    }, note="the twentieth century's equity premium"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
