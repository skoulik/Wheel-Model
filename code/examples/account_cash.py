"""The finite account: what the operator does with the cash.

    python code/examples/account_cash.py --gamma-s 0.25 --equity 8.23
    python code/examples/account_cash.py --gamma-s 0.25 --equity 4.0 --leverage 1.4807
    python code/examples/account_cash.py --gamma-s 0.25 --equity 4.0 --leverage 2.5

Backs eq:debit-growth, eq:theta-eff, eq:gmax and eq:draw in section 11.  A cash
policy enters survival in exactly one way, by displacing the drift: the debit
grows at g = r_b + (draw - income)/D (eq:debit-growth), and every survival
result reads nu - g where it read nu, so theta_eff = 2*(nu - g)/sigma^2
(eq:theta-eff).  Read the same equation as a bound on g at a fixed leverage and
it gives the fastest survivable debit growth g_max (eq:gmax), which inverts into
the maximum cash an operator may take out, draw_max = income + (g_max - r_b)*D
(eq:draw).

The point of the draw is that it is a CONSTRAINT, not an optimum: down the
leverage axis the sustainable draw peaks at the survivable leverage and then
collapses and goes negative, a demand for deposits, while the reported RoE
climbs monotonically the whole way.  Return on paper and cash in hand move
opposite ways.  Where the stopping rule binds, the draw as a share of equity
depends on the leverage alone, so the ladder is read on one small account; how
far up it a given account climbs is E[I(inf)]/A, the leverage at which its
book settles.

The whole-lifetime income the draw is measured against comes off the
extrapolated stationary walk (need_stationary), matching frontier().  --leverage
walks the leverage axis at a fixed account size; the default cash policy is
g = 0 (Config.draw = None: service the interest, withdraw the rest), which is
the static barrier the section's earlier figures assume.

Two limits to name.  The g = r_b figure the section quotes for the withdraw-
everything policy is debit_growth() at draw = income, but the section's realized
rate and the four-policy liquidation column are SIMULATED (wheel_sim.py
--scenario constrained), not closed form, and are not this module's to
reproduce.  And theta_eff (eq:theta-eff) has no standalone model.py function --
it lives inside max_leverage/max_debit_growth via the displaced drift -- so it
is exercised here through g and g_max rather than printed as its own field.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import (Case, need_stationary,          # noqa: E402
                               resolve, run_cli)
import model                                                    # noqa: E402

TITLE = "The finite account: the debit, and the maximum sustainable draw"
SECTION = "sec:constrained"
EQ = ["eq:debit-growth", "eq:theta-eff", "eq:gmax", "eq:draw"]

EXTRA = [
    ("--eps", dict(type=float, default=0.10,
                   help="survival tolerance the draw is held at")),
    ("--leverage", dict(type=float, default=None,
                        help="walk the leverage axis; default is L_max at eps")),
]

FIELDS = [
    ("L", "realized leverage L", ".4f"),
    ("f_star", "f*, the barrier", ".4f"),
    ("p_liq", "P(sold out, ever) at this leverage", ".1%"),
    ("g", "g, debit growth under the cash policy", ".4f"),
    ("g_max", "g_max, fastest survivable debit growth", ".4f"),
    ("draw", "draw_max, cash the operator may take (share prices/yr)", ".4f"),
    ("draw_frac", "  the same, as % of equity", ".2%"),
    ("roe_excess", "excess return on equity", "+.3%"),
]


def requires(cfg, measure="P", horizon=None, eps=0.10, leverage=None, **kw):
    return [need_stationary(cfg, measure)]


def compute(cfg=None, measure="P", horizon=None, eps=0.10, leverage=None,
            ctx=None, **kw):
    cfg = cfg if cfg is not None else model.Config()
    occ = resolve(ctx, need_stationary(cfg, measure))
    econ = model.economics(cfg, measure, occ)
    L = model.max_leverage(cfg, measure, eps) if leverage is None else leverage
    cell = model.saturation(cfg, measure, occ, eps, L_max=L, econ=econ)
    return {
        "L": cell["L"],
        "f_star": model.liquidation_barrier(L, cfg.gamma_s),
        "p_liq": model.liquidation_prob(cfg, measure, L=L),
        # g under the configured cash policy (Config.draw); None -> the g = 0
        # policy that holds the debit flat and makes the barrier static.
        "g": model.debit_growth(cfg, cell["debit"], cell["income"]),
        "g_max": cell["g_max"],
        "draw": cell["draw"],
        "draw_frac": cell["draw"] / cfg.equity,
        "roe_excess": cell["roe_excess"],
    }


# The ladder.  Wherever the stopping rule binds, draw/A and RoE depend on the
# leverage alone (uniform thinning scales the income, the debit and the equity
# together), so every rung is read on one account small enough to carry all of
# them: A = 4, whose book could reach E[I(inf)]/A = 2.52.
CASES = [
    Case("--gamma-s 0.25 --equity 4.0 --leverage 1.0", {
        "f_star": (0.000, 0.001),       # draw table, L = 1.000
        "p_liq": (0.000, 0.002),
        "draw_frac": (0.0748, 0.0003),  # "7.48%", unlevered
        "roe_excess": (0.0432, 0.0005), # "from 4.32%"
    }, note="unlevered: the bottom of the ladder"),
    Case("--gamma-s 0.25 --equity 4.0 --leverage 1.1635", {
        "f_star": (0.187, 0.001),       # draw table, L = 1.164 (L_max at eps = 1%)
        "p_liq": (0.010, 0.002),
        "draw_frac": (0.0833, 0.0003),
        "roe_excess": (0.0502, 0.0005),
    }, note="L_max at eps = 1%"),
    Case("--gamma-s 0.25 --equity 4.0 --leverage 1.4807", {
        "f_star": (0.433, 0.001),       # draw table, L = 1.481
        "p_liq": (0.100, 0.002),
        "g": (0.0, 1e-9),               # the g = 0 policy: the static barrier
        "draw_frac": (0.0868, 0.0003),  # "rises by about a point as far as the
                                        #  survivable leverage"; "a flat 8.68%"
        "roe_excess": (0.0639, 0.0005),
    }, note="the survivable leverage under the g = 0 cash policy: the draw's peak"),
    Case("--gamma-s 0.25 --equity 4.0 --leverage 1.75", {
        "f_star": (0.571, 0.001),       # draw table, L = 1.750
        "p_liq": (0.215, 0.002),
        "draw_frac": (0.0731, 0.0003),
        "roe_excess": (0.0755, 0.0005),
    }, note="past the stopping rule: the draw starts falling"),
    Case("--gamma-s 0.25 --equity 4.0 --leverage 2.0", {
        "f_star": (0.667, 0.001),       # draw table, L = 2.000
        "p_liq": (0.328, 0.002),
        "draw_frac": (0.0415, 0.0003),
        "roe_excess": (0.0863, 0.0005),
    }, note="the draw collapsing while RoE keeps climbing"),
    Case("--gamma-s 0.25 --equity 4.0 --leverage 2.5", {
        "f_star": (0.800, 0.001),       # draw table, L = 2.500
        "p_liq": (0.541, 0.002),
        "draw_frac": (-0.1138, 0.0003), # "-11.38%": a demand for deposits
        "roe_excess": (0.1079, 0.0005), # "to 10.79%"
    }, note="RoE up, cash negative"),
    # Where accounts settle on the ladder, at E[I(inf)]/A: the thirty-year account
    # under its stopping rule, which it never reaches, and A = 5 untended (the
    # broker's ceiling, L = 4, permitted).
    Case("--gamma-s 0.25 --equity 8.23", {
        "L": (1.2246, 0.0005),          # "settles at 1.22"
        "draw_frac": (0.0853, 0.0003),  # "may draw 8.53% of its equity a year"
    }, note="the thirty-year account settles below its stopping rule"),
    Case("--gamma-s 0.25 --equity 5.0 --leverage 4.0", {
        "L": (2.0157, 0.0005),          # "settles at 2.02"
        "draw_frac": (0.0387, 0.0003),  # "has fallen to 3.9% of equity per year"
        "roe_excess": (0.0870, 0.0005), # "reads higher, 8.70% against 4.32%"
    }, note="an account of five share prices, untended"),
]

if __name__ == "__main__":
    run_cli(sys.modules[__name__])
