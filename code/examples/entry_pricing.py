"""The lognormal model and the Black-Scholes formula, as section 05 states them.

    python code/examples/entry_pricing.py
    python code/examples/entry_pricing.py --measure Q
    python code/examples/entry_pricing.py --sigma 0.30 --tau-p 0.5
    python code/examples/entry_pricing.py --delta 0.05 --tau-p 2.0
    python code/examples/entry_pricing.py --iv-spread 0.03

Backs eq:lognormal and eq:bs-put in section 05's detour.  Closed form
throughout, so nothing expensive is declared.

This is the module a reader is likeliest to drive to parameters of their own,
so it is built to be right off the running example rather than merely at it:

  * IT PRINTS WHICH VOLATILITY EACH LINE USED.  The article's discipline is
    that probabilities are computed at sigma and prices are quoted at
    sigma_IV.  `iv_spread` defaults to 0, so the two coincide and a mix-up
    would be invisible at the defaults -- and the reader who passes
    --iv-spread is exactly the one it would mislead.

  * IT CHECKS DELTA AGAINST A NUMERICAL DERIVATIVE of the put price rather
    than against another closed form.  Prices are homogeneous of degree one in
    (spot, strike), so bumping the spot is the same as bumping the strike the
    other way, which the existing bs_put gives us.  This is the check that
    caught model.put_delta dropping its e^(-delta*tau) on 2026-08-07: the
    shorthand delta = N(-d1) is worth 0.05% at the running example and 9.5% at
    a two-year tenor on a 5% yielder.

  * IT REFUSES DEGENERATE CELLS rather than approximating them, the same
    policy as model._sweep_cell.  sigma*sqrt(tau) = 0 has no d1.

Put-call parity is asserted at every case: it costs nothing, holds at any
parameters, and fails loudly if a sign or a discount factor is ever lost.
"""

import os
import sys

from math import exp, log, sqrt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import Case, Figure, run_cli           # noqa: E402
import model                                                  # noqa: E402

TITLE = "Entry: the lognormal model and the Black-Scholes formula"
SECTION = "sec:entry"
EQ = ["eq:lognormal", "eq:bs-put", "eq:bs-call", "eq:iv", "eq:early-exercise-call", "eq:early-exercise-put"]

FIELDS = [
    ("m", "m, this world's price drift", ".4f"),
    ("nu_log", "  the log walk's drift, m - sigma^2/2", ".4f"),
    ("mean_factor", "E[S_tau]/S over one put tenor", ".6f"),
    ("median_factor", "  median S_tau/S, the typical path", ".6f"),
    ("sigma_dyn", "sigma, which probabilities use", ".4f"),
    ("sigma_iv", "sigma_IV, which prices use", ".4f"),
    ("k", "k*, the strike being priced", ".4f"),
    ("d1", "  d1", ".4f"),
    ("d2", "  d2", ".4f"),
    ("n_md2", "N(-d2), the put's assignment probability", ".2%"),
    ("c_p", "c_p, the put premium", ".5f"),
    ("c_c", "c_c, a call at the same strike and tenor", ".5f"),
    ("delta_put", "the put's delta, e^(-delta*tau)*N(-d1)", ".4%"),
    ("delta_fd", "  the same, differenced from c_p", ".4%"),
    ("delta_naive", "  N(-d1) alone, the no-dividend shorthand", ".4%"),
    ("iv_back", "sigma_IV recovered from c_p by eq:iv", ".6f"),
    ("iv_err", "  less the sigma_IV it was priced at", "resid"),
    ("parity", "put-call parity residual", "resid"),
    ("screen_check", "N(-d2) less model.screen_prob", "resid"),
    ("ex_div", "early exercise: the dividend it must beat, delta/4", ".4%"),
    ("ex_days", "  days to expiry", ".0f"),
    ("ex_thresh", "  stock above strike where holding stops paying", ".2%"),
    ("px_int", "put leg: interest on the strike over one tenor", ".4%"),
    ("px_below", "  stock below strike where time value is gone", ".2%"),
    ("px_fall", "  that, as a fall from the price at writing", ".2%"),
    ("px_sigma", "  the same in one-period moves", ".2f"),
    ("px_prob", "  chance of TOUCHING it inside one tenor", ".4%"),
]

# Section 05's early-exercise threshold, read at five day counts -- the points
# the prose argues from; fig:early-exercise-call draws the whole curve.  28 days
# is one call period; 3 is the last moment an exercise could still be early.
EX_DAYS = [28, 21, 14, 7, 3]


def _fd_put_delta(k, tau, sigma, r, delta, h=1e-6):
    """d(c_p)/d(spot), by central difference on the existing price.

    bs_put quotes at spot = 1, so a spot of 1+h with strike K is the same
    contract as a spot of 1 with strike k/(1+h), scaled by 1+h.  That is
    homogeneity of degree one, and it lets the derivative be taken without a
    second pricing routine to get wrong in the same way.
    """
    up = (1 + h) * model.bs_put(k / (1 + h), tau, sigma, r, delta)
    dn = (1 - h) * model.bs_put(k / (1 - h), tau, sigma, r, delta)
    return (up - dn) / (2 * h)


def requires(cfg, measure="P", horizon=None, **kw):
    return []


def compute(cfg=None, measure="P", horizon=None, ctx=None, **kw):
    cfg = cfg if cfg is not None else model.Config()
    m, s = cfg.world(measure)
    tau = cfg.tau_p

    # Refused, not approximated: without a step there is no d1 to speak of.
    if s * sqrt(tau) == 0 or cfg.sigma_iv * sqrt(tau) == 0:
        raise ValueError(
            "sigma*sqrt(tau) is zero: d1 and d2 are undefined.  "
            "This is refused rather than approximated -- pick a positive "
            "sigma and tau_p.")
    if not 0 < cfg.p_star < 1:
        raise ValueError(f"p_star must lie strictly in (0, 1), got {cfg.p_star}")

    nu_log = m - s**2 / 2
    k = model.strike(cfg, measure)

    # A price is a price: the pricing formula always reads the market's drift
    # and the market's volatility, whichever world the probabilities are in.
    m_q, s_q = cfg.world("Q")
    _d2 = model.d2(k, tau, s_q, m_q)
    _d1 = _d2 + s_q * sqrt(tau)

    c_p = model.put_premium(cfg, measure)
    c_c = model.bs_call(1.0, k, tau, cfg.sigma_iv, cfg.r, cfg.delta)
    disc_d, disc_r = exp(-cfg.delta * tau), exp(-cfg.r * tau)

    # eq:iv, round-tripped: price at a known sigma_IV, then invert the price
    # and see whether the sigma comes back.  This is the whole content of the
    # claim that implied volatility is a restatement of a price rather than an
    # input to one, and it is a check the solver can fail.
    iv_back = model.implied_vol(c_p, k, tau, cfg.r, cfg.delta, right="P")

    # The put leg's own early-exercise boundary, eq:early-exercise-put.  The
    # probability is a first passage, not a terminal one: the holder may act
    # on any day, and the terminal reading understates it by half.
    px_below, px_fall, px_sigma, px_prob = model.put_early_exercise(cfg, measure)

    return {
        "m": m,
        "nu_log": nu_log,
        "mean_factor": exp(m * tau),
        "median_factor": exp(nu_log * tau),
        "sigma_dyn": s,
        "sigma_iv": cfg.sigma_iv,
        "k": k,
        "d1": _d1,
        "d2": _d2,
        "n_md2": model.N(-_d2),
        "c_p": c_p,
        "c_c": c_c,
        "delta_put": model.put_delta(cfg, measure),
        "delta_fd": -_fd_put_delta(k, tau, cfg.sigma_iv, cfg.r, cfg.delta),
        "delta_naive": model.N(-_d1),
        "iv_back": iv_back,
        "iv_err": iv_back - cfg.sigma_iv,
        "parity": c_c - c_p - (disc_d - k * disc_r),
        "screen_check": model.N(-_d2) - model.screen_prob(cfg, measure),
        "ex_div": cfg.delta / 4.0,
        "ex_days": [float(d) for d in EX_DAYS],
        "ex_thresh": [model.early_exercise_threshold(cfg, d) for d in EX_DAYS],
        "px_int": cfg.r * tau,
        "px_below": px_below,
        "px_fall": px_fall,
        "px_sigma": px_sigma,
        "px_prob": px_prob,
    }


def _draw_early_exercise(fig, ax, cfg=None, **kw):
    """fig:early-exercise-call -- the call-leg threshold across one call period.

    Days to expiry run down from left to right, so the curve reads in the
    order a call lives it.  The guide is one call period's typical move,
    sigma*sqrt(tau_c), which the prose sets the 28-day threshold against.
    """
    import figures
    cfg = cfg if cfg is not None else model.Config()
    span = cfg.tau_c * 365.0
    days = [0.25 * i for i in range(1, int(span / 0.25) + 1)]
    pct = [100.0 * model.early_exercise_threshold(cfg, d) for d in days]
    move = 100.0 * cfg.sigma * sqrt(cfg.tau_c)

    ax.plot(days, pct, color=figures.SERIES[0])
    figures.reference_line(ax, y=move,
                           label=f"one call period's typical move, σ·√τ_c = {move:.1f}%",
                           where=(span * 0.97, move + 0.12))
    ax.set_xlim(span, 0.0)
    ax.set_ylim(0.0, move * 1.2)
    ax.set_xlabel("days to expiry")
    ax.set_ylabel("stock above strike, %")


FIGURES = [Figure("early-exercise-call", _draw_early_exercise)]


# The structural fields -- parity, screen_check, and delta_fd against
# delta_put -- are asserted in EVERY case, because they are what makes the
# off-default cases evidence rather than decoration.
# Moved to the running example's mu = 10% on 2026-12-11 (TODO II-44); the prose
# and the quotes beside these literals still read mu = 7% until the section is revised.
CASES = [
    Case("", {
        "m": (0.075, 1e-9),              # mu - delta, the real world
        "nu_log": (0.055, 1e-9),         # section 06's nu, written longhand
        "mean_factor": (1.001443, 1e-6),   # the price grows at m
        "median_factor": (1.001058, 1e-6),  # the typical path at m - sigma^2/2
        "k": (0.9780, 0.0005),           # the strike entry_strike also prints
        "n_md2": (0.2098, 0.001),        # = p_screen: section 05's "20.4%"
        "delta_put": (0.201850, 1e-6),
        "delta_fd": (0.201850, 1e-6),    # the derivative agrees to 1e-10
        "delta_naive": (0.201947, 1e-6),  # the shorthand, 0.05% high
        "ex_div": (0.00625, 1e-9),        # 2.5% a year, paid quarterly
        # fig:early-exercise-call read at 28, 21, 14, 7 and 3 days; the prose
        # quotes "5.5%" at 28 and has it collapse toward nothing by the end.
        "ex_thresh": ([0.0546, 0.0414, 0.0275, 0.0124, 0.0023], 0.0005),
        # And the put leg's, which section 05 quotes against MSG's quarter.
        "px_int": (0.000962, 1e-6),      # r*tau_p: the whole prize, one week
        "px_below": (0.0674, 0.0005),    # "6.8% below the strike"
        "px_fall": (0.0879, 0.0005),     # "8.9% below the price at writing"
        "px_sigma": (3.32, 0.02),        # "3.4 of one week's moves"
        "px_prob": (0.000799, 1e-5),     # "0.074%", a touching probability
        "iv_back": (0.20, 1e-9),          # eq:iv returns the sigma_IV that
        "iv_err": (0.0, 1e-9),            #   priced c_p in the first place
        "parity": (0.0, 1e-12),
        "screen_check": (0.0, 1e-12),
    }, note="Standard regime, the article's parameters"),
    Case("--measure Q", {
        "m": (0.025, 1e-9),              # r - delta, the pricing drift
        "nu_log": (0.005, 1e-9),         # section 06's "five times smaller"
        "k": (0.9770, 0.0005),
        "n_md2": (0.2000, 1e-4),         # strike and price in the same world:
        "delta_put": (0.192234, 1e-6),   #   N(-d2) comes back to p* exactly
        "delta_fd": (0.192234, 1e-6),
        "parity": (0.0, 1e-12),
        "screen_check": (0.0, 1e-12),
    }, note="the same dial read under the pricing drift"),
    Case("--delta 0.05 --tau-p 2.0 --sigma 0.30", {
        "delta_fd": (0.137049, 1e-6),    # the derivative is the truth,
        "delta_put": (0.137049, 1e-6),   #   and the formula matches it
        "delta_naive": (0.151462, 1e-6),  # while the shorthand reads
        "parity": (0.0, 1e-12),          #   e^(-0.10) = 9.5% high
        "screen_check": (0.0, 1e-12),
    }, note="two-year tenor, 5% yield: where the no-dividend shorthand fails"),
    # The strike is picked at sigma and the option priced at sigma_IV, so the
    # screen's number moves to 23.7% while the realized rate stays at p* = 20%.
    # A module that used one volatility for both would print 20.4% here and
    # look perfectly reasonable doing it.  That is why this case exists.
    Case("--iv-spread 0.03", {
        "sigma_dyn": (0.20, 1e-9),       # probabilities still at sigma
        "sigma_iv": (0.23, 1e-9),        # prices at sigma + spread
        "k": (0.9780, 0.0005),
        "n_md2": (0.2426, 0.001),
        "iv_back": (0.23, 1e-9),          # and it tracks the spread, which is
        "iv_err": (0.0, 1e-9),            #   the case that would expose a
        "parity": (0.0, 1e-12),           #   solver pinned to sigma
        "screen_check": (0.0, 1e-12),
    }, note="a volatility risk premium: the two volatilities separate"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
