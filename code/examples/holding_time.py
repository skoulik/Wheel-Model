"""How long a lot stays: the call-grid tax, the survival curve, and E[W].

    python code/examples/holding_time.py
    python code/examples/holding_time.py --measure Q
    python code/examples/holding_time.py --n 1        # calls on the put clock

Backs eq:siegmund, eq:survival, eq:holding and eq:holding-siegmund in
section 07.  This is the exemplar for a module that hangs off a killed walk.

Note what is merged here and what is not.  Everything above comes out of one
`occupation()` solve, or is the closed form the section compares that solve
against -- one argument, one footnote, one script.  eq:trapped is a different
formula on a different regime and lives in its own module, even though it
sits in the same section.  The cut follows the code, not the headings.
"""

import os
from math import exp
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples._harness import (Case, Figure, need_occupation, need_stationary,  # noqa: E402
                               resolve, run_cli)
import model                                                  # noqa: E402

TITLE = "Holding time: first passage on the call grid"
SECTION = "sec:holding"
EQ = ["eq:siegmund", "eq:wald", "eq:wald-holding", "eq:survival",
      "eq:survival-step",
      "eq:holding", "eq:holding-siegmund"]

# The ages section 07 quotes readings at, in years; fig:survival-curve draws the
# whole curve.  Quoted in weeks up to half a
# year and in years after that; they land on exact call periods only when the
# call grid divides them, which is why the printed labels are recomputed.
COLUMNS = [4 / 52, 8 / 52, 12 / 52, 24 / 52, 1.0, 2.0, 5.0, 10.0, 20.0]

FIELDS = [
    ("tax", "call-grid tax, beta*sigma*sqrt(tau_c)", ".4f"),
    ("x0", "typical entry depth E[x0]", ".4f"),
    ("ratio", "  the tax as a multiple of it", ".2f"),
    # BETA is the overshoot a barrier infinitely far away would charge; the
    # article's barrier is 0.28 of a step off, and Wald's identity says what it
    # is really paying.  Both are printed because the section quotes both.
    ("b", "barrier distance E[x0]/(sigma*sqrt(tau_c)), in steps", ".3f"),
    ("overshoot", "the overshoot actually charged, in steps", ".3f"),
    ("theta", "  a period's drift in step units, nu*sqrt(tau_c)/sigma", ".3f"),
    ("far", "  the b -> infinity constant, beta + theta/4", ".3f"),
    ("near", "  the b -> 0 constant, the mean first ladder height", ".3f"),
    ("tax_charged", "  the tax that makes", ".4f"),
    ("ratio_charged", "  and its multiple over E[x0]", ".2f"),
    ("entry_share", "  entry's share of the hole a lot must climb", ".1%"),
    ("q_Ex0", "exit probability of a fresh lot, q(E[x0])", ".3f"),
    ("naive", "  the naive 1/q answer, in periods", ".2f"),
    ("columns", "survival curve, at the columns below", ".2f"),
    ("depth_cols", "  mean depth of those still held, same columns", ".2f"),
    ("haz", "  chance a lot still held leaves at call 1 / 2 / 8", ".3f"),
    ("cut", "  share of all lots that leaves at call 1 / 2 / 8", ".3f"),
    ("depth_sold", "  mean depth when call 1 / 2 / 8 is sold", ".4f"),
    ("prem_age", "  mean call premium at entry / after 1 y / 2 y", ".2%"),
    ("near_lots", "  after 1 y: share of the lots within 10 log-points", ".1%"),
    ("near_prem", "    and the share of the premium they bring", ".1%"),
    ("closed_mean", "mean life of lots closing inside 2 y, in years", ".2f"),
    ("closed_median", "  their median, in call periods", "d"),
    ("over_measured", "overshoot measured off the absorbed mass, in steps", ".3f"),
    ("wald_gap", "  Wald identity: relative gap between its two sides", ".1e"),
    ("labels", "  ", ">6s"),
    ("EJ", "E[J], the mean number of calls", ".1f"),
    ("slow_share", "  share of it made by lots held for over a year", ".1%"),
    ("median", "median lifetime, in call periods", "d"),
    ("median_wk", "  the same, in weeks", ".0f"),
    ("EW", "E[W], the mean holding time (years)", ".2f"),
    ("EW_siegmund", "  the Siegmund closed form", ".2f"),
    ("EW_far", "  Wald at the far-barrier constant beta + theta/4", ".2f"),
    ("EW_near", "  Wald at the mean ladder height, the b -> 0 end", ".2f"),
    ("prem", "call premiums collected per lot over its life", ".4f"),
    ("exitcost", "upside surrendered per lot at call-away", ".4f"),
    # The interest each call premium earns while its call runs (TODO II-35),
    # and the covered-call leg's net: by eq:delta-return, exactly the stock's
    # premium on the exposure the lot's calls hand over.
    ("prem_float", "  interest on those premiums while each call runs", ".5f"),
    ("call_leg_net", "  the covered-call leg, net, per lot", ".4f"),
]


def _label(years):
    return f"{years * 52:.0f} wk" if years < 1 else f"{years:.0f} y"


def requires(cfg, measure="P", horizon=None, **kw):
    # Two walks, and the split is not an oversight.  E[W] sums over a lot's
    # whole life, so it is carried by the tail the near grid truncates and
    # biases wherever that tail is flat (2.05 against the extrapolated 2.10 at
    # mu = 7%; at the running example's thinner tail they agree to 0.001).  The early
    # survival columns are the other way round: the near grid runs at h = 0.01
    # against the extrapolation's 0.0125, so it resolves the fast lane better,
    # and it is where the section's 0.60/0.46 come from.
    return [need_occupation(cfg, measure), need_stationary(cfg, measure)]



def _closed(surv, tau_c, years):
    """Mean and median life of the lots that close inside a window.

    The window censors the slow lots, which is the whole point: they are
    still open, so a track record cannot see them.  Returns (mean in years,
    median in call periods) over the closed ones only.
    """
    W = round(years / tau_c)
    pmf = [surv[j] - surv[j + 1] for j in range(min(W, len(surv) - 1))]
    tot = sum(pmf)
    mean = sum((j + 1) * p for j, p in enumerate(pmf)) / tot
    c = 0.0
    for j, p in enumerate(pmf):
        c += p
        if c >= tot / 2:
            return mean * tau_c, j + 1
    return mean * tau_c, len(pmf)


def compute(cfg=None, measure="P", horizon=None, ctx=None, **kw):
    cfg = cfg if cfg is not None else model.Config()
    # This module answers a nu > 0 question.  At nu = 0 the depth walk is
    # driftless: every lot still leaves, with probability one, but the expected
    # wait is infinite -- null recurrence, not a degeneracy.  Below zero a
    # positive fraction never leaves at all.  Either way the grid returns a
    # finite number only because it truncates the tail (17.10 years at
    # sigma = 30%, which is the lattice and not the strategy), so refuse rather
    # than print it.  eq:count-criterion is the boundary; holding_trapped.py is
    # the module for the far side of it.
    _m, _s = cfg.world(measure)
    _nu = _m - _s * _s / 2
    if _nu <= 0:
        raise SystemExit(
            "nu = %+.4f at sigma = %.1f%%: past the count boundary "
            "(eq:count-criterion, nu = m - sigma^2/2 > 0), where a positive "
            "fraction of lots never leaves and the mean is infinite.  Use "
            "holding_trapped.py." % (_nu, cfg.sigma * 100))
    # A sign test is not enough.  At sigma = 30% exactly, nu is zero in real
    # arithmetic and a hair above it in floating point, so the walk sails past
    # the check and prints 1.2e16 years.  Refuse on the estimate instead: if
    # the closed form puts a lot's mean life past a century the answer is not
    # about a strategy any more, and what the grid returns is its own
    # truncation rather than the tail.
    _est = (model.entry_mean(cfg, measure) + model.grid_tax(cfg, measure)) / _nu
    if _est > 100.0:
        raise SystemExit(
            "nu = %.2e at sigma = %.1f%%: on the count boundary, where the "
            "walk is driftless.  Every lot still leaves, with probability one, "
            "but the expected wait is infinite -- eq:holding-siegmund puts it "
            "at %.3g years.  Whatever this module printed would be the "
            "lattice, not the strategy."
            % (_nu, cfg.sigma * 100, _est))
    near = resolve(ctx, need_occupation(cfg, measure))
    full = resolve(ctx, need_stationary(cfg, measure))
    econ = model.economics(cfg, measure, full)
    surv = near["surv"]
    year = round(1 / cfg.tau_c)
    near_strike = (None, None)          # by age only on the constant-sigma walk
    if cfg.vol == "constant" and not model._temp_on(cfg, measure):
        near_strike = model.near_strike_shares(cfg, measure, year)
    median = model.median_periods(near)
    tax = model.grid_tax(cfg, measure)
    # Off the extrapolated walk, not the near grid: the identity is only as
    # exact as the E[W] put into it, and the near grid truncates a flat tail.
    wald = model.overshoot_wald(cfg, measure, full)
    # The section's opening names q at the *typical* entry depth: the naive 1/q
    # argument treats every period as one coin at one depth, so the object is
    # eq:qx evaluated at E[x0], which is the 0.404 section 06 tabulates.  Not
    # near["q(x0)"], which despite its name is 1 - S_1 -- q averaged over the
    # whole entry law.  Both round to 0.40 and they are not the same quantity;
    # this checks the one the sentence makes a claim about.
    q_entry = model.q_exit(cfg, measure, econ["E[x0]"])
    step = cfg.world(measure)[1] * model.sqrt(cfg.tau_c)
    return {
        "tax": tax,
        "x0": econ["E[x0]"],
        "ratio": tax / econ["E[x0]"],
        "b": wald["b"],
        "overshoot": wald["overshoot"],
        # The two ends of the bracket, quoted in the text as the values that
        # 0.667 has to fall between.  Both are Chang & Peres constants.
        "theta": wald["theta"], "far": wald["far"], "near": wald["near"],
        "tax_charged": wald["tax"],
        "ratio_charged": wald["ratio"],
        "entry_share": wald["entry_share"],
        "q_Ex0": q_entry,
        "naive": 1 / q_entry,
        "depth_cols": [near["depth"][round(y / cfg.tau_c)] for y in COLUMNS
                       if round(y / cfg.tau_c) < len(near["depth"])],
        # Survivorship: average only the lots that have *closed* inside a
        # two-year window and the mean collapses, because the lots carrying
        # it are the ones still open.  The median barely moves.  This is a
        # prediction for section 14 to test, not a report of what it found.
        "closed_mean": _closed(full["surv"], cfg.tau_c, 2.0)[0],
        "closed_median": _closed(full["surv"], cfg.tau_c, 2.0)[1],
        "haz": [1 - surv[j + 1] / surv[j] for j in (0, 1, 7)],
        "cut": [surv[j] - surv[j + 1] for j in (0, 1, 7)],
        "depth_sold": [near["depth"][j] for j in (0, 1, 7)],
        # The overshoot read straight off the absorbed mass, which owes
        # nothing to Wald -- so the identity can be tested rather than
        # assumed.  The gap is O(h^2) and is the grid, not the identity.
        "over_measured": near["E[overshoot]"] / step,
        "wald_gap": abs((econ["E[x0]"] + near["E[overshoot]"])
                        / (near["E[J]"] * econ["nu"] * cfg.tau_c) - 1),
        # The premium averaged over the lots still held, not the premium at their
        # average depth: the few lots near their strikes bring nearly all of it.
        "prem_age": [near["prem"][j] / near["surv"][j]
                     for j in (0, round(1 / cfg.tau_c), round(2 / cfg.tau_c))],
        "near_lots": near_strike[0],
        "near_prem": near_strike[1],
        "columns": [surv[round(y / cfg.tau_c)] for y in COLUMNS
                    if round(y / cfg.tau_c) < len(surv)],
        "labels": [_label(y) for y in COLUMNS
                   if round(y / cfg.tau_c) < len(surv)],
        "EJ": full["E[J]"],
        # E[J; J > j] = j*S_j + S_j + S_{j+1} + ...: what the lots still held after a
        # year's calls take in all, as a share of what every lot takes.
        "slow_share": 1.0 - (sum(full["surv"][:year]) - year * full["surv"][year]) / full["E[J]"],
        "median": median,
        "median_wk": None if median is None else median * cfg.tau_c * 52,
        "EW": econ["E[T]"],
        "EW_siegmund": econ["E[T]_siegmund"],
        "EW_far": wald["E[T]_far"],
        "EW_near": wald["E[T]_near"],
        # Per-lot lifetime sums over the same killed walk: premium taken in and
        # upside handed back.  Quoted in section 09, but they come off this walk.
        "prem": near["E[prem]"],
        "exitcost": near["E[exitcost]"],
        "prem_float": near["E[prem]"] * (exp(cfg.r * cfg.tau_c) - 1),
        "call_leg_net": (near["E[prem]"] * exp(cfg.r * cfg.tau_c)
                         - near["E[exitcost]"]),
    }


def _draw_survival(fig, ax, cfg=None, measure="P", ctx=None, **kw):
    """fig:survival-curve -- survival and survivors' mean depth, by age.

    Off the near grid, where the quoted readings come from; the mean marked on
    the left is the extrapolated E[W], as eq:holding quotes it.  Age runs on a
    log axis so that four weeks and twenty years share a page, read at each
    call date from the first to thirty years.
    """
    import figures
    cfg = cfg if cfg is not None else model.Config()
    near = resolve(ctx, need_occupation(cfg, measure))
    full = resolve(ctx, need_stationary(cfg, measure))
    ew = model.economics(cfg, measure, full)["E[T]"]
    med = model.median_periods(near)
    last = min(len(near["surv"]), int(30.0 / cfg.tau_c) + 1)
    js = range(1, last)
    ages = [j * cfg.tau_c for j in js]
    surv = [near["surv"][j] for j in js]
    depth = [100.0 * near["depth"][j] for j in js]

    fig.delaxes(ax)
    fig.set_size_inches(figures.WIDTH_IN, 2.7)
    left, right = fig.subplots(1, 2)
    # Evenly spaced on the log axis; the marked points carry 8 weeks and 2 years.
    ticks = [4 / 52, 0.25, 1, 5, 20]
    labels = ["4 wk", "3 mo", "1 y", "5 y", "20 y"]
    for a in (left, right):
        a.set_xscale("log")
        a.set_xlim(ages[0] * 0.9, 30.0)
        a.set_xticks(ticks, labels)
        a.minorticks_off()
        a.set_xlabel("age of the lot")

    left.plot(ages, surv, color=figures.SERIES[0], zorder=2)
    left.set_ylim(0.0, 0.7)
    left.set_title("share of the lots still held", color=figures.INK,
                   fontsize=9, loc="left")
    # The median and the mean are holding times, so both stand on the age axis, as
    # stems of their own heights that leave room for the two labels.
    stems = [(ew, 0.47, f"mean holding time:\n{ew:.2f} years")]
    if med is not None:
        t_med = med * cfg.tau_c
        stems.append((t_med, 0.645, f"median holding time:\n{t_med * 52:.0f} weeks"))
    for t, top, label in stems:
        left.plot([t, t], [0.0, top], color=figures.MUTED, linewidth=0.9,
                  linestyle=(0, (4, 3)), zorder=1)
        left.annotate(label, (t, top), xytext=(4, 0), textcoords="offset points",
                      color=figures.INK, fontsize=8, va="top")

    right.plot(ages, depth, color=figures.SERIES[0], zorder=2)
    right.set_ylim(0.0, max(depth) * 1.12)
    right.set_title("their mean depth, log-points", color=figures.INK,
                    fontsize=9, loc="left")
    for years in (2.0, 20.0):
        j = round(years / cfg.tau_c)
        if j < last:
            v = 100.0 * near["depth"][j]
            right.plot([j * cfg.tau_c], [v], "o", color=figures.SERIES[0],
                       markersize=5, markeredgecolor=figures.GROUND,
                       markeredgewidth=1.2, zorder=3)
            right.annotate(f"{v:.0f} at {years:.0f} years", (j * cfg.tau_c, v),
                           xytext=(-8, 6), textcoords="offset points",
                           color=figures.INK, fontsize=8, ha="right")
    fig.subplots_adjust(wspace=0.26)


FIGURES = [Figure("survival-curve", _draw_survival)]


CASES = [
    Case("", {
        "tax": (0.0323, 0.0005),        # section 07: "0.5826 x 0.20 x sqrt(1/13)"
        "ratio": (2.09, 0.05),          # what beta alone would say
        "x0": (0.0155, 0.0005),
        "b": (0.279, 0.002),            # "0.28 of one period's step"
        "overshoot": (0.682, 0.005),    # "the grid charges 0.682"
        "theta": (0.076, 0.001),        # "theta = nu*sqrt(tau_c)/sigma = 0.076"
        "far": (0.602, 0.002),          # "beta + theta/4 = 0.602"
        "near": (0.739, 0.002),         # "e^(beta*theta)/sqrt(2) = 0.739"
        "tax_charged": (0.0378, 0.0005),
        "ratio_charged": (2.44, 0.03),  # "2.4 times the typical entry depth"
        "entry_share": (0.290, 0.01),   # "29% entry, 71% grid"
        "q_Ex0": (0.420, 0.005),        # "leaves at its first call with a chance of 42%"
        "naive": (2.38, 0.02),          # "2.4 calls, a little under ten weeks" (x4 wk)
        "columns": ([0.58, 0.43, 0.36, 0.24, 0.15, 0.09, 0.04, 0.02, 0.01], 0.005),
        # "42% at the first, 25% at the second and 8% at the eighth"
        "haz": ([0.423, 0.250, 0.078], 0.002),
        # "at the second call ... 14 of every 100 lots leave"
        "cut": ([0.423, 0.144, 0.017], 0.0005),
        # "1.55 log-points deep ... 5 ... when the second is sold ... about 15 ... the eighth"
        "depth_sold": ([0.0155, 0.0498, 0.1455], 0.0005),
        # "1.66% of the share price ... 0.16% ... 0.09%"
        "prem_age": ([0.0166, 0.0016, 0.0009], 0.00005),
        # "about a quarter of the lots ... bring 96% of the premium"
        "near_lots": (0.23, 0.005),
        "near_prem": (0.963, 0.002),
        # "the same 0.682 steps", measured -- against 0.682 inferred through Wald
        "over_measured": (0.682, 0.005),
        # "the mean holding time is 0.29 years against the true 0.97"
        "closed_mean": (0.29, 0.01),
        # "eight weeks either way" -- 2 call periods, as the true median
        "closed_median": (2, 0),
        "depth_cols": ([0.05, 0.07, 0.09, 0.13, 0.20, 0.28, 0.43, 0.56, 0.72], 0.005),
        "EJ": (12.6, 0.02),             # "1,260 calls together ... 12.6 calls on average"
        "slow_share": (0.81, 0.005),    # "make up four fifths of the mean"
        "median": (2, 0),               # "the median holding time is eight weeks"
        "EW": (0.97, 0.02),             # eq:holding
        "EW_siegmund": (0.87, 0.005),   # eq:holding-siegmund, "10% below"
        # The bracket: both ends are published constants and the exact 0.97
        # sits between them, which is what section 07 quotes instead of "10%".
        "EW_far": (0.89, 0.02),
        "EW_near": (1.03, 0.02),
        "prem": (0.0359, 0.001),        # section 09: "a lot collects 3.59% ... in call premiums"
        "exitcost": (0.0400, 0.001),    # section 09: "and surrenders 4.00% in upside at call-away"
        # "0.01% more in interest on them"; "costs a lot 0.39%".  By hand:
        # 0.03589*(e^(0.05/13) - 1) = 0.000138, and 0.03589 + 0.000138 - 0.03998.
        "prem_float": (0.000138, 0.000005),
        "call_leg_net": (-0.00395, 0.00005),
    }, note="Standard regime"),
    Case("--measure Q", {
        "EW": (9.0, 1.0),               # "E[W] ~ 9 years" -- a round figure on
    }, note="under the market's pricing drift"),   # purpose, see the section
    Case("--mu 0.13", {
        "EW": (0.64, 0.005),            # "at the twentieth century's mu ~ 13% the mean
        "median": (2, 0),               #  is 0.64 years"; the median does not move
    }, note="the twentieth century's equity premium"),
]


if __name__ == "__main__":
    run_cli(sys.modules[__name__])
