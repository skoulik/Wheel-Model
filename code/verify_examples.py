"""Numerical verification of every worked example quoted in the sections.

Run:  python code/verify_examples.py          (analytic, ~4 s)
      python code/verify_examples.py --full   (adds the extrapolated
                                               stationary figures, ~5 s)

Those used to be 7 and 12 minutes.  Two changes bought it back: model.py now
convolves the depth density with numpy when it is installed (~100x on the
single-config path, and the pure-Python path still runs unchanged when it is
not -- the two are checked against each other below), and the sweeps here,
which are lists of independent configurations, run through model.pmap over a
process pool.  Set WHEEL_WORKERS=1 to force the serial path.

The weekly cadence is what made it expensive: the call grid is 4 weeks, so
covering the same span of calendar years takes 4.3x more periods than the old
quarterly grid, and resolving a period's step (sigma*sqrt(tau_c) = 0.055)
needs h = 0.01 rather than 0.02.

Since 2026-07-30 this file no longer asserts the article's worked examples
itself.  Every numbered formula is produced by a standalone script under
`code/examples/`, which carries the article's own invocations as frozen cases
-- a case holds a *command line*, the same one the section's footnote prints,
so the command a reader runs and the command checked here cannot drift apart.
This file discovers those modules, unions their expensive solves into one
parallel batch, runs every case, and then checks the policy itself: that every
`{#eq:...}` in `sections/` has a script and every footnote leads to the script
backing its own formula.

What remains here directly is what no example module can own: invariants and
cross-checks between two independent routes to one number, regression guards on
figures the article does not print, arithmetic on a displayed quantity with no
model function behind it, and the comparisons against `wheel_sim.py` -- whose
simulated barrier is a different object from `model.py`'s static one.

The structural checks at the end are the strongest in the file. Run the whole
machinery in the Q-world and the economic excess return must vanish up to the
dividend-withholding leak, because no strategy beats the risk-free rate under
the pricing measure. Run it in the real world and it must equal the book's
delta, each option's averaged over its life, times mu - r, less the same leak:
Black-Scholes's result that an instrument earns its delta times the stock's.
Both hold exactly, at every horizon (TODO II-35), and together they exercise the
entry law, the depth walk, the occupation measure, premium pricing, the cash
the account earns and the capital definition simultaneously.

Stdlib only (Python 3.8+), with numpy and matplotlib used when installed: numpy
to speed the walk, matplotlib to redraw the figures and compare them.
"""

import argparse
from math import exp, log, pi, sqrt

import model
from model import (BETA, Config, N, book_delta_life, buy_hold_excess, criteria, depth_census,
                   economics, entry_law, debit_growth, equity_required,
                   first_passage_prob, first_touch_terms, leverage, levered_excess,
                   liquidation_barrier, liquidation_prob, max_leverage,
                   max_debit_growth, max_sustainable_draw,
                   occupation, overshoot_wald, pmap, saturation, stationary,
                   stationary_converged, sticky_dividend_yield, strike,
                   survival_utilization, time_to_fraction, time_to_inventory,
                   trapped_fraction, trapped_fraction_walk, trapped_zero_depth)
from model import bs_call, phi

FAILURES = []


def check(label, got, expected, tol):
    ok = abs(got - expected) <= tol
    print(f"{'PASS' if ok else 'FAIL'}  {label}: got {got:.4f}, expected ~{expected}")
    if not ok:
        FAILURES.append(label)


# ----------------------------------------------------------------------
# pmap workers.  Each takes one independent configuration and returns only
# what its checks need; they must stay module-level to survive pickling.
# ----------------------------------------------------------------------

def _occ_job(job):
    """The full occupation measure, for checks that read the survival curve."""
    cfg, measure = job
    return occupation(cfg, measure)


def _stationary_job(job):
    """A Richardson-extrapolated stationary solve (two grids, run serially)."""
    cfg, measure = job
    occ = stationary(cfg, measure)
    return occ, economics(cfg, measure, occ), time_to_fraction(cfg, occ, 0.9)


def _check_volatility_process():
    """The figures section 06's "A volatility that moves" quotes.  The fitted parameters
    are pinned in volprocess.py (stdlib); the variance's split, the diffusion's range and
    the chain's own sigma-bar need the fitted lattice's cache, which carries the stationary
    moments with it, and are skipped without it."""
    import volprocess as VP
    f, yr = VP.FIT, VP.SESSIONS / VP.FIT_SESSIONS
    tf = f["half-life fast"]
    ts = tf * f["slow/fast"]
    check("sec06: the fast part halves in about six sessions", tf, 6.0, 0.5)
    check("sec06: the slow part in about five months (sessions)", ts / (VP.SESSIONS / 12), 5.0, 0.5)
    check("sec06: a one-sd fall raises volatility about 3%", exp(-f["theta"]) - 1, 0.03, 0.005)
    check("sec06: seven tenths of the push to the fast part", f["theta fast share"], 0.7, 0.05)
    check("sec06: a down jump nearly doubles volatility", exp(f["kick down"]), 1.9, 0.05)
    # the same push in the text's example: one sd of a day at the typical 14% a year
    check("sec06: one sd of a day at 14% a year", 0.14 / sqrt(VP.SESSIONS), 0.009, 0.0005)
    check("sec06: volatility after a one-sd fall from 14%", 0.14 * exp(-f["theta"]), 0.144, 0.0005)
    check("sec06: about 70% of a jump's push to the fast part", f["kick fast share"], 0.7, 0.05)
    left = (f["kick fast share"] * 2 ** (-20 / tf) + (1 - f["kick fast share"]) * 2 ** (-20 / ts))
    check("sec06: two thirds of the kick gone within four weeks", 1 - left, 2 / 3, 0.02)
    check("sec06: six or seven down jumps a year", f["lambda down"] * yr, 6.5, 0.5)
    check("sec06: one or two up jumps a year", f["lambda up"] * yr, 1.5, 0.5)
    check("sec06: earnings each quarter", VP.SESSIONS / VP.EARNINGS_EVERY, 4.0, 0)
    try:
        import numpy  # noqa: F401
        import lattice
        import fairprice as FP
        import model as mo
    except ImportError:
        print("  skipped: the variance's split needs numpy")
        return
    run = mo._vol_run(Config(vol="fitted"))
    check("volatility appendix: 17 x 24 = 408 volatility nodes",
          float(len(lattice.HF_GRID) * len(lattice.HS_GRID)), 408.0, 0)
    check("volatility appendix: 200,000 paths from every node", float(lattice.PATHS), 200000.0, 0)
    check("volatility appendix: eight million exact sales",
          float(lattice.EXACT_PATHS * lattice.EXACT_READS), 8e6, 0)
    if not lattice.cached(run):
        print("  skipped: the fitted lattice is not built (python code/lattice.py)")
        return
    mom = FP.moments(True, True)
    p = VP.Process(1.0, True, True)
    var_j = p.pu * 2 * p.au ** 2 + p.pd * 2 * p.ad ** 2 - (p.pu * p.au - p.pd * p.ad) ** 2
    var_e = (p.pe * 2 * p.aeu ** 2 + (1 - p.pe) * 2 * p.aed ** 2
             - (p.pe * p.aeu - (1 - p.pe) * p.aed) ** 2)
    parts = (mom["e2H"], var_j * mom["e2bH"], var_e / VP.EARNINGS_EVERY * mom["e2bEH"])
    total = sum(parts)
    for name, part, quoted in zip(("diffusion", "unscheduled jumps", "earnings"), parts,
                                  (0.81, 0.07, 0.12)):
        check(f"sec06: {name} carries {quoted:.0%} of the variance", part / total, quoted, 0.005)
    check("sec06: which leaves the diffusion 18%", run["sigma"] * sqrt(parts[0] / total), 0.18, 0.005)
    sb = FP.sig_bar(run["sigma"], mom)
    q = mom["H quantiles"]
    for label, key, quoted in (("5%", "5%", 0.09), ("typical", "50%", 0.14), ("95%", "95%", 0.31)):
        check(f"sec06: the diffusion's volatility at {label}, {quoted:.0%}",
              sb * sqrt(VP.SESSIONS) * exp(q[key]), quoted, 0.005)
    data = lattice.load(run, verbose=False)
    own = run["sigma"] * sqrt(lattice.TC * VP.DT / float(data["pi"] @ data["V"]))
    check("volatility appendix: the chain's own law sets sigma-bar about half a percent lower",
          1 - own / float(data["sig bar"]), 0.005, 0.001)


def _check_depth_states():
    """Section 06's fig:depth-states, read where the prose reads it: q(x) and c_c(x) in a
    calm, a typical and a turbulent state of the fitted process (`model.vol_depth_curves`),
    skipped where the lattice is not cached."""
    try:
        import numpy  # noqa: F401
        import lattice
        import model as mo
    except ImportError:
        print("  skipped: the states need numpy")
        return
    fitted = Config(vol="fitted")
    if not lattice.cached(mo._vol_run(fitted)):
        print("  skipped: the fitted lattice is not built (python code/lattice.py)")
        return
    # A fresh lot is read where section 06's first figure reads one, at one sigma's E[x0].
    fresh = mo.entry_mean(Config(), "P")
    calm, typical, turbulent = (mo.vol_depth_curves(fitted, key, [fresh, 0.10])
                                for key in ("5%", "50%", "95%"))
    for name, c, quoted in (("calm", calm, 0.09), ("typical", typical, 0.14),
                            ("turbulent", turbulent, 0.31)):
        check(f"sec06: the {name} state's diffusion at {quoted:.0%}", c["sigma"], quoted, 0.005)
    check("sec06: a fresh lot's odds of leaving from 0.40, calm...", calm["q"][0], 0.40, 0.005)
    check("  ...to 0.46, turbulent", turbulent["q"][0], 0.46, 0.005)
    check("sec06: the turbulent state's call pays more than three times the calm one's",
          turbulent["cc"][0] / calm["cc"][0] > 3, True, 0)
    check("sec06: ten points down, one in 225 leaves in a calm spell",
          1 / calm["q"][1], 225, 25)
    check("  ...one in fifty-five in a typical one", 1 / typical["q"][1], 55, 5)
    check("  ...one in ten in a turbulent one", 1 / turbulent["q"][1], 10, 1)


def _smile(seed=20270101, states=100_000, chunks=4):
    """The implied volatility of fair options on the fitted process by strike, in its typical
    state with no earnings in their life: {("put" or "call", strike): implied volatility}.

    Simulated here in a few seconds rather than read off the lattice's tables, so that it runs
    without their cache: sigma-bar and the typical state from `states` stationary draws, the
    prices from 200,000 stratified paths a chunk under the pricing measure."""
    import numpy as np
    import fairprice as FP
    import lattice
    import volprocess as VP
    C = Config()
    hf, hs = lattice._stationary_states(VP.Process(0.004, True, True), states, 1, seed)
    H = hf + hs
    sb = FP.sig_bar(C.sigma, {"e2H": np.exp(2 * H).mean(),
                              "e2bH": np.exp(2 * VP.FIT["beta"] * H).mean(),
                              "e2bEH": np.exp(2 * VP.EARN["beta E"] * H).mean()})
    near = abs(H - np.median(H)) < 0.02
    proc, hf, hs = VP.Process(sb, True, True), hf[near].mean(), hs[near].mean()
    m, excess = C.r - C.delta, (C.mu - C.r) * VP.DT
    out = {"state": sb * sqrt(VP.SESSIONS) * exp(hf + hs)}
    for kind, T, strikes in (("put", 5, (0.95, 1.0)), ("call", 20, (1.0, 1.05, 1.15))):
        R = np.concatenate([lattice.pin(FP.simulate(proc, hf, hs, m, excess, FP.draws(
            T, 200_000, seed + 10 * c + T))[0][-1], m, T * VP.DT) for c in range(chunks)])
        S, tau = np.exp(R), T * VP.DT
        for k in strikes:
            pay = np.maximum(k - S if kind == "put" else S - k, 0.0)
            out[kind, k] = float(FP.implied(kind, np.array([exp(-C.r * tau) * pay.mean()]),
                                            np.array([k]), tau, C.r, C.delta)[0])
    return out


def _check_smile():
    """Section 06's "What it does to the prices": the smile the fitted process gives."""
    try:
        import numpy  # noqa: F401
    except ImportError:
        print("  skipped: the smile needs numpy")
        return
    s = _smile()
    check("sec06: the smile's state is the typical one, 14%", s["state"], 0.14, 0.005)
    for key, label, quoted in ((("put", 1.0), "weekly put at today's price", 0.15),
                               (("put", 0.95), "weekly put 5% below", 0.19),
                               (("call", 1.0), "four-week call at today's price", 0.16),
                               (("call", 1.05), "four-week call 5% above", 0.15),
                               (("call", 1.15), "four-week call 15% above", 0.17)):
        check(f"sec06: implied volatility of a {label}", s[key], quoted, 0.005)


def _check_moving_volatility():
    """The lattice behind Config.vol, on what the cache holds (see main()).

    With the volatility held still the lattice is constant sigma simulated, and must
    read as the constant walk's continuum does -- the near grid at h = 0.0025, since the
    lattice's first period runs from the exact entry and carries no grid (decision 10).
    Under the fitted process both exact tests must hold to floating point: each premium
    is priced on the paths that book its payout, so at the pricing drift the excess is
    minus the leak, and the excess is the book's exact life delta times mu - r less the
    leak.  By channel -- the price's and the volatility's, first order -- the real-world
    test is decision 8's, to half a basis point.  The dial must assign exactly p*."""
    try:
        import numpy  # noqa: F401
        import lattice
        import model as mo
    except ImportError:
        print("  skipped: the moving volatility needs numpy")
        return

    def have(cfg):
        return lattice.cached(mo._vol_run(cfg))

    still, still_q = Config(vol="still"), Config(vol="still", mu=0.05)
    if have(still) and have(still_q):
        occ = occupation(still, "P")
        ref = occupation(Config(), "P", h=0.0025, j_max=1600)
        check("still lattice: left at first expiry, against the continuum (h = 0.0025)",
              occ["q(x0)"], ref["q(x0)"], 0.002)
        check("still lattice: inventory at 30 years, against the same",
              economics(still, "P", occ, horizon=30.0)["I"],
              economics(Config(), "P", ref, horizon=30.0)["I"], 0.05)
        occ_q = occupation(still_q, "P")
        for H in (1.0, 5.0, 10.0, 30.0):
            x = economics(still_q, "P", occ_q, horizon=H)
            check(f"still lattice @ {H:.0f}y: pricing-drift excess = -leak",
                  x["econ_excess"] + x["leak"] / x["mv_capital"], 0.0, 1e-9)
    else:
        print("  skipped: the still lattices are not built")
    fit, fit_q = Config(vol="fitted"), Config(vol="fitted", mu=0.05)
    if have(fit):
        occ = occupation(fit, "P")
        check("fitted lattice: the dial assigns p*", occ["entry"]["p"], fit.p_star, 1e-5)
        for H in (5.0, 10.0, 30.0):
            x = economics(fit, "P", occ, horizon=H)
            leak = x["leak"] / x["mv_capital"]
            for channel, tol in (("exact", 1e-9), ("both", 5e-5)):
                inv, put = book_delta_life(fit, "P", horizon=H, channel=channel)
                dbar = (x["I"] * inv + put) / x["mv_capital"]
                check(f"fitted lattice @ {H:.0f}y: excess = delta*(mu - r) - leak, {channel}",
                      x["econ_excess"] - (dbar * (fit.mu - fit.r) - leak), 0.0, tol)
    else:
        print("  skipped: the fitted lattice is not built (python code/lattice.py)")
    # The volatility appendix: "halving either spacing moves nothing the article quotes"
    # (decision 2's fallback, measured 2026-11-23).  Each figure is held to one unit of the
    # last digit Part II quotes its constant-sigma twin to: lots to 0.01 (section 11's
    # 8.23), shares, deltas and betas to 0.001, the excess to 0.1bp.
    for name, flag, half in (("h_slow", "--hs", Config(vol="fitted", vol_hs=0.05)),
                             ("h_fast", "--hf", Config(vol="fitted", vol_hf=0.05))):
        if not (have(fit) and have(half)):
            print(f"  skipped: the fitted lattice at {name} 0.05 is not built "
                  f"(python code/lattice.py {flag} 0.05)")
            continue
        occ, occ_h = occupation(fit, "P"), occupation(half, "P")
        what = f"sec06: halving {name}'s spacing moves"
        check(f"{what} the share left at first expiry", occ_h["q(x0)"] - occ["q(x0)"], 0.0, 0.001)
        for H in (5.0, 10.0, 30.0):
            a, b = economics(fit, "P", occ, horizon=H), economics(half, "P", occ_h, horizon=H)
            check(f"{what} inventory at {H:.0f}y", b["I"] - a["I"], 0.0, 0.01)
            check(f"{what} the excess at {H:.0f}y", b["econ_excess"] - a["econ_excess"], 0.0, 1e-5)
        dbar = []
        for cfg, o in ((fit, occ), (half, occ_h)):
            x = economics(cfg, "P", o, horizon=30.0)
            inv, put = book_delta_life(cfg, "P", horizon=30.0, channel="exact")
            dbar.append((x["I"] * inv + put) / x["mv_capital"])
        check(f"{what} the book's delta at 30y", dbar[1] - dbar[0], 0.0, 0.001)
        for side, b0, b1 in zip(("up", "down"), model.split_beta(fit, "P", horizon=30.0),
                                model.split_beta(half, "P", horizon=30.0)):
            check(f"{what} the {side}-beta at 30y", b1 - b0, 0.0, 0.001)
    if have(fit_q):
        occ_q = occupation(fit_q, "P")
        for H in (5.0, 10.0, 30.0):
            x = economics(fit_q, "P", occ_q, horizon=H)
            check(f"fitted lattice @ {H:.0f}y: pricing-drift excess = -leak",
                  x["econ_excess"] + x["leak"] / x["mv_capital"], 0.0, 1e-9)
    else:
        print("  skipped: the fitted lattice at mu = r is not built")
    # The long run read as a Markov additive process (lattice.long_run).  Held still, its
    # Lundberg root must be theta = 2nu/sigma^2 and its lots' boundary sigma^2/2: the
    # constant-sigma criteria, recovered by the eigenvalue machinery.  On any process the
    # exact drift (the stationary mean of one step) and the central difference agree, and
    # gamma clears 1 exactly when the capital boundary is cleared.
    for cfg, name in ((still, "still"), (fit, "fitted")):
        if not lattice.long_run_cached(mo._vol_run(cfg)):
            print(f"  skipped: the {name} long run is not built")
            continue
        lr = model.vol_boundaries(cfg)
        nu = cfg.mu - cfg.delta - cfg.sigma ** 2 / 2
        check(f"{name} long run: exact drift = central difference (c1)",
              lr["c1"] - lr["c1 difference"], 0.0, 1e-5)
        check(f"{name} long run: gamma > 1 exactly when the capital boundary is cleared",
              float((lr["gamma"] > 1) == lr["capital_ok"]), 1.0, 0)
        if name == "still":
            check("still long run: c1 = sigma^2/2", lr["c1"], cfg.sigma ** 2 / 2, 1e-4)
            check("still long run: gamma = theta = 2nu/sigma^2", lr["gamma"],
                  2 * nu / cfg.sigma ** 2, 0.01)
        else:
            # The figures sections 10 and 11 quote ("When the volatility moves").
            m = cfg.mu - cfg.delta
            check("sec10: fitted lots' boundary 2.00%", lr["c1"], 0.0200, 5e-5)
            check("sec10: fitted capital boundary 4.31%", lr["c2"], 0.0431, 5e-5)
            check("sec10: m clears the fitted capital boundary by 3.19 points",
                  m - lr["c2"], 0.0319, 5e-5)
            check("sec10: theta_v = 2.08 against theta = 2.75", lr["gamma"], 2.08, 0.005)
            # The spacing pair converges toward the extrapolation, the finer read closer.
            by = lr["by spacing"]
            coarse, fine = (by[str(h)] for h in lattice.LONG_RUN_HS)
            check("long run: the finer spacing reads c2 nearer the extrapolation",
                  float(abs(fine["c2"] - lr["c2"]) < abs(coarse["c2"] - lr["c2"])), 1.0, 0)
            h5, _, h95, _ = lr["h quantiles"]
            check("sec11: h at the 5th percentile, 0.94", h5, 0.94, 0.005)
            check("sec11: h at the 95th percentile, 1.10", h95, 1.10, 0.005)


def _check_gaps():
    """Section 06's gap at assignment, read from the still and fitted lattices' exact
    entries; each row skipped where its lattice is not cached."""
    try:
        import numpy  # noqa: F401
        import lattice
        import model as mo
    except ImportError:
        print("  skipped: the gaps need numpy")
        return

    def have(cfg):
        return lattice.cached(mo._vol_run(cfg))

    # Section 06's "How deep a lot can start" (para:gap-at-assignment), from each lattice's exact
    # entry: the share of lots assigned more than 5% and 10% below the strike, and the
    # average gap, at one sigma (the still lattice) and under the fitted process.  Rerun
    # on 2026-12-04 (TODO II-43), replacing the plan's 2026-11-23 table.
    gaps = {}
    for vol, p, b5, b10, tol10, mean in (("still", 0.20, 0.018, 0.00001, 0.000005, 0.015),
                                         ("fitted", 0.20, 0.054, 0.006, 0.0005, 0.016),
                                         ("still", 0.10, 0.009, 0.0, 0.000005, 0.013),
                                         ("fitted", 0.10, 0.054, 0.006, 0.0005, 0.016)):
        cfg = Config(vol=vol, p_star=p)
        if not have(cfg):
            print(f"  skipped: the {vol} lattice at p* = {p:.0%} is not built")
            continue
        g = gaps[vol, p] = mo.vol_gaps(cfg)
        tag = f"sec06: {vol}, p* {p:.0%}, assigned more than"
        check(f"{tag} 5% below the strike", g["beyond 5%"], b5, 0.0005)
        check(f"{tag} 10% below the strike", g["beyond 10%"], b10, tol10)
        check(f"sec06: {vol}, p* {p:.0%}, the average gap", g["mean"], mean, 0.0005)
    if all(k in gaps for k in (("still", 0.20), ("fitted", 0.20), ("still", 0.10), ("fitted", 0.10))):
        check("sec06: three times as many Standard lots beyond 5%",
              gaps["fitted", 0.20]["beyond 5%"] / gaps["still", 0.20]["beyond 5%"], 3.0, 0.25)
        check("sec06: six times as many Conservative ones",
              gaps["fitted", 0.10]["beyond 5%"] / gaps["still", 0.10]["beyond 5%"], 6.0, 0.5)
        check("sec06: about one in 160 beyond 10%", gaps["fitted", 0.20]["beyond 10%"],
              1 / 160, 0.0003)


def _check_holding_fitted():
    """Section 07 under the fitted process, both regimes: the bracketed readings, and "When
    the volatility moves" (para:holding-moving-volatility) -- Wald's identity with the
    climb lost to the higher drag read as its residual, and the volatility lots are assigned and leave in.
    The one-sigma "one in N" readings first, which no module pins beyond the survival
    curve's two decimals.  Each regime skipped where its lattice is not cached."""
    from examples import holding_time as HT

    one = HT.compute(Config())
    for col, n in ((6, 25), (7, 54), (8, 153)):
        check(f"sec07: one lot in {n} still held at {HT.COLUMNS[col]:.0f} years",
              1 / one["columns"][col], n, 0.5)
    try:
        import numpy  # noqa: F401
        import lattice
        import model as mo
    except ImportError:
        print("  skipped: the fitted holding times need numpy")
        return
    fig = {}
    for p in (0.20, 0.10):
        fit = Config(vol="fitted", p_star=p)
        if not lattice.cached(mo._vol_run(fit)):
            print(f"  skipped: the fitted lattice at p* = {p:.0%} is not built")
            continue
        step = fit.sigma * sqrt(fit.tau_c)
        nu = fit.mu - fit.delta - fit.sigma ** 2 / 2
        for name, cfg in (("one", Config(p_star=p)), ("fit", fit)):
            r = HT.compute(cfg)
            r["over"] = r["over_measured"] * step
            r["hole"] = r["x0"] + r["over"]
            fig[name, p] = r
        o, f = fig["one", p], fig["fit", p]
        f["state"] = nu * f["EW"] - f["hole"]
        f["assigned"] = mo.vol_sigma_assigned(fit)
        f["exit"] = mo.vol_sigma_exit(fit)
    if ("fit", 0.20) in fig:
        o, f = fig["one", 0.20], fig["fit", 0.20]
        tag = "sec07 fitted"
        # The brackets: where the fitted reading differs at the precision quoted.
        check(f"{tag}: E[W] 0.97, as at one sigma", f["EW"], 0.97, 0.005)
        check(f"{tag}: the median, eight weeks either way", float(f["median"]), 2.0, 0)
        check(f"{tag}: leaves on the first call, 0.45", f["haz"][0], 0.45, 0.005)
        check(f"{tag}: ...on the second, 0.26", f["haz"][1], 0.26, 0.005)
        check(f"{tag}: ...by the eighth, 0.08 as at one sigma", f["haz"][2], 0.08, 0.005)
        check(f"{tag}: 14 of a hundred leave at the second call", 100 * f["cut"][1], 14, 0.5)
        check(f"{tag}: 5 log-points deep when the second call is sold", f["depth_sold"][1], 0.05, 0.005)
        check(f"{tag}: ...16 when the eighth is", f["depth_sold"][2], 0.16, 0.005)
        check(f"{tag}: fifty-five of a hundred held at four weeks", 100 * f["columns"][0], 55, 0.5)
        check(f"{tag}: fourteen at one year", 100 * f["columns"][4], 14, 0.5)
        check(f"{tag}: ...which make up four fifths of the mean", f["slow_share"], 0.81, 0.02)
        check(f"{tag}: nine at two years", 100 * f["columns"][5], 9, 0.5)
        check(f"{tag}: one at twenty", 100 * f["columns"][8], 1, 0.5)
        check(f"{tag}: one in twenty-five held at five years", 1 / f["columns"][6], 25, 0.5)
        check(f"{tag}: one in fifty-two at ten", 1 / f["columns"][7], 52, 0.5)
        # At mu = 7% the two held the same share at twenty years (46.5 against 46.6); at
        # 10% the fitted process holds 13% more there.
        check(f"{tag}: at twenty years 13% more than at one sigma",
              f["columns"][8] / o["columns"][8] - 1, 0.13, 0.01)
        check(f"{tag}: those held at two years 32% below the strike", f["depth_cols"][5], 0.32, 0.005)
        check(f"{tag}: ...at twenty years 82%", f["depth_cols"][8], 0.82, 0.005)
        # Measured by simulation on cloud, 2027-01-01, and read off the lattice here.
        check(f"{tag}: the first call brings 1.61% on average", f["prem_age"][0], 0.0161, 0.0001)
        check(f"{tag}: ...after a year 0.14%", f["prem_age"][1], 0.0014, 0.00005)
        check(f"{tag}: ...after two 0.08%", f["prem_age"][2], 0.0008, 0.00005)
        surv = mo.occupation(Config(vol="fitted"), "P")["surv"]
        rec = mo.account_record(Config(vol="fitted"), surv, 2.0)
        check(f"{tag}: an account two years old, 79 of 100 lots have left", 100 * rec["closed"], 79, 0.5)
        check(f"{tag}: ...their mean 0.20 y", rec["mean"], 0.20, 0.005)
        check(f"{tag}: ...their median four weeks", float(rec["median"]), 1.0, 0)
        check(f"{tag}: ...ten years old, mean 0.40 y",
              mo.account_record(Config(vol="fitted"), surv, 10.0)["mean"], 0.40, 0.005)
        # The paragraph: Wald's identity, term by term, in points of depth.
        check("sec07: entry 1.55% at one sigma", 100 * o["x0"], 1.55, 0.005)
        check(f"{tag}: entry 1.67%", 100 * f["x0"], 1.67, 0.005)
        check("sec07: overshoot 0.68 of a step at one sigma", o["over_measured"], 0.68, 0.005)
        check(f"{tag}: overshoot 0.62 of a step", f["over_measured"], 0.62, 0.005)
        check("sec07: the overshoot 3.79 points at one sigma", 100 * o["over"], 3.79, 0.005)
        check(f"{tag}: the overshoot 3.45 points", 100 * f["over"], 3.45, 0.005)
        check("sec07: the hole 5.33 points at one sigma", 100 * o["hole"], 5.33, 0.005)
        check(f"{tag}: the hole 5.12 points", 100 * f["hole"], 5.12, 0.005)
        check(f"{tag}: the climb lost to the higher drag, 0.21 points", 100 * f["state"], 0.21, 0.005)
        check(f"{tag}: 5.33 points to climb", 100 * nu * f["EW"], 5.33, 0.005)
        check("sec07: at one sigma Wald's identity has no climb to lose",
              100 * (nu * o["EW"] - o["hole"]), 0.0, 0.01)
        check(f"{tag}: lots assigned at 19% volatility", f["assigned"]["assigned"], 0.19, 0.005)
        check(f"{tag}: against 16% over the long run", f["assigned"]["long run"], 0.16, 0.005)
        check(f"{tag}: and leaving at 15%", f["exit"]["exit"], 0.15, 0.005)
        # Every lot leaves (nu > 0), so the exits the volatility is read over must sum to
        # one but for the kernel's own error.
        check(f"{tag}: the kernel carries every lot out, to a percent",
              f["exit"]["mass"], 1.0, 0.01)
    if ("fit", 0.10) in fig:
        o, f = fig["one", 0.10], fig["fit", 0.10]
        tag = "sec07 fitted, Conservative"
        check("sec07: Conservative E[W] 0.93 at one sigma", o["EW"], 0.93, 0.005)
        check(f"{tag}: E[W] 0.98", f["EW"], 0.98, 0.005)
        check(f"{tag}: six percent more", f["EW"] / o["EW"] - 1, 0.06, 0.005)
        check("sec07: Conservative entry 1.31% at one sigma", 100 * o["x0"], 1.31, 0.005)
        check(f"{tag}: entry 1.61%", 100 * f["x0"], 1.61, 0.005)
        check("sec07: Conservative overshoot 3.82 points at one sigma", 100 * o["over"], 3.82, 0.005)
        check(f"{tag}: the overshoot 3.56 points", 100 * f["over"], 3.56, 0.005)
        check(f"{tag}: the climb lost, 0.24", 100 * f["state"], 0.24, 0.005)
        check(f"{tag}: 5.41 points to climb", 100 * nu * f["EW"], 5.41, 0.005)
        check("sec07: against 5.13 at one sigma", 100 * o["hole"], 5.135, 0.005)
        check(f"{tag}: lots assigned at 21% volatility", f["assigned"]["assigned"], 0.21, 0.005)
        check(f"{tag}: and leaving at 15%", f["exit"]["exit"], 0.15, 0.005)
        if ("fit", 0.20) in fig:
            s = fig["fit", 0.20]
            check("sec07 fitted: Standard's entry deepens by 0.13 points",
                  100 * (s["x0"] - fig["one", 0.20]["x0"]), 0.13, 0.005)
            check("sec07 fitted: ...and its overshoot gives back 0.34",
                  100 * (fig["one", 0.20]["over"] - s["over"]), 0.34, 0.005)
            check("sec07 fitted: Conservative's entry deepens more than twice as much",
                  float((f["x0"] - o["x0"]) > 2 * (s["x0"] - fig["one", 0.20]["x0"])), 1.0, 0)
            check("sec07 fitted: the two regimes land almost equally deep",
                  abs(f["x0"] - s["x0"]) / s["x0"], 0.0, 0.05)


def _check_wald_die():
    """The die of section 07's detour on Wald's identity, rolled until a six: the sum with
    the six counted, and the sum when the rule stops just before it, which the identity
    does not cover.  Each sum has a standard deviation of 17, so 0.04 over 200,000 games."""
    from random import Random
    roll, games = Random(20270101).randint, 200_000
    rolls = total = 0
    for _ in range(games):
        face = 0
        while face != 6:
            face = roll(1, 6)
            rolls += 1
            total += face
    check("sec07: rolls until a six, 6 on average", rolls / games, 6.0, 0.06)
    check("sec07: their sum, 6 x 3.5 = 21", total / games, 21.0, 0.2)
    check("sec07: ...and 15 when the rule stops before the six", total / games - 6, 15.0, 0.2)


def _check_inventory_fitted():
    """Section 08 beside the fitted process: the bracketed readings of the window
    figures, the approach, the departures and the census, and the one-sigma shares of
    the equilibrium the prose quotes without a module of their own.  Skipped where the
    fitted lattice is not cached."""
    from examples import inventory_census as IC
    one = Config()
    lam = one.p_star / one.cadence
    occ = occupation(one, "P")
    I_inf = lam * model.stationary(one, "P")["E[J]"] * one.tau_c
    check("sec08: about 95% of the equilibrium held at thirty years",
          model.inventory_at(one, "P", occ, 30.0) / I_inf, 0.95, 0.005)
    check("sec08: under four fifths at ten", model.inventory_at(one, "P", occ, 10.0) / I_inf,
          0.79, 0.005)
    try:
        import numpy  # noqa: F401
        import lattice
        import model as mo
    except ImportError:
        print("  skipped: the fitted inventory needs numpy")
        return
    fit = Config(vol="fitted")
    if not lattice.cached(mo._vol_run(fit)):
        print("  skipped: the fitted lattice is not built")
        return
    tag = "sec08 fitted"
    occ = occupation(fit, "P")
    far = model.stationary(fit, "P")
    I_fit = lam * far["E[J]"] * fit.tau_c
    avg = {H: economics(fit, "P", occ, horizon=H)["I"] for H in (5.0, 10.0, 30.0)}
    check(f"{tag}: holds 9.5 lots at thirty years", model.inventory_at(fit, "P", occ, 30.0), 9.5, 0.05)
    check(f"{tag}: ...94% of its equilibrium", model.inventory_at(fit, "P", occ, 30.0) / I_fit, 0.94, 0.005)
    check(f"{tag}: averages 5.8 over ten years", avg[10.0], 5.8, 0.05)
    check(f"{tag}: ...7.8 over thirty", avg[30.0], 7.8, 0.05)
    for H, want in ((5.0, 0.43), (10.0, 0.55), (30.0, 0.75)):
        check(f"{tag}: a lot spends {want} years in a {H:.0f}-year window", avg[H] / lam, want, 0.005)
    check(f"{tag}: 90% of the equilibrium in 23 years", model.time_to_fraction(fit, far, 0.9), 23, 0.5)
    S = occ["surv"]
    check(f"{tag}: departures 9.0 a year at the end of the first",
          lam * (1 - S[int(round(1.0 / fit.tau_c))]), 9.0, 0.05)
    s30 = S[int(round(30.0 / fit.tau_c))]
    check(f"{tag}: within 0.4% of arrivals at thirty years", s30, 0.004, 0.0005)
    check(f"{tag}: ...one lot in two hundred and eighty", 1 / s30, 280, 5)
    edges = IC.DEFAULT_EDGES
    shares, mean_x, mean_q = model.depth_census(fit, "P", edges, horizon=30.0)
    check(f"{tag}: 21% of thirty-year held time beyond 50 points",
          IC._deep_share(shares, edges, 0.50), 0.21, 0.005)
    check(f"{tag}: 37% beyond 30 points", IC._deep_share(shares, edges, 0.30), 0.37, 0.005)
    check(f"{tag}: mean depth 31 log-points", mean_x, 0.31, 0.005)
    check(f"{tag}: inventory-weighted exit probability 0.100", mean_q, 0.100, 0.0005)
    check(f"{tag}: a third of held time within 10 points",
          1 - IC._deep_share(shares, edges, 0.10), 0.34, 0.005)
    shares, mean_x, mean_q = model.depth_census(fit, "P", edges, horizon=None)
    check(f"{tag}: stationary mean depth 42 log-points", mean_x, 0.42, 0.005)
    check(f"{tag}: ...shares down 34% on their cost", 1 - exp(-mean_x), 0.34, 0.005)
    check(f"{tag}: ...30% of held time beyond 50 points", IC._deep_share(shares, edges, 0.50), 0.30, 0.005)
    check(f"{tag}: ...and q of 0.079, as at one sigma", mean_q, 0.079, 0.0005)


def _check_returns_fitted():
    """Section 09's one sentence on the fitted process: every return in the two-ledger
    table reads as at one sigma to within a few basis points, every lot and capital
    figure to within a few tenths, but the cost-basis capital, which carries cash on
    cost basis to +0.85% at thirty years against +1.36%.  Skipped where the fitted
    lattices are not cached."""
    try:
        import numpy  # noqa: F401
        import lattice
        import model as mo
    except ImportError:
        print("  skipped: the fitted returns need numpy")
        return
    for p in (0.20, 0.10):
        fit = Config(vol="fitted", p_star=p)
        if not lattice.cached(mo._vol_run(fit)):
            print(f"  skipped: the fitted lattice at p* = {p:.0%} is not built")
            continue
        one = Config(p_star=p)
        occ_f, occ_o = occupation(fit, "P"), occupation(one, "P")
        for H in (5.0, 10.0, 30.0):
            f, o = economics(fit, "P", occ_f, horizon=H), economics(one, "P", occ_o, horizon=H)
            tag = f"sec09 fitted, p* {p:.0%} @ {H:.0f}y"
            check(f"{tag}: the true excess as at one sigma", f["econ_excess"] - o["econ_excess"], 0.0, 0.0005)
            if H == 5.0:
                cash = [(e["income"] - c.r * e["mv_capital"]) / e["mv_capital"]
                        for e, c in ((f, fit), (o, one))]
                check(f"{tag}: cash on market value higher by {'two' if p == 0.20 else 'three'} tenths",
                      cash[0] - cash[1], 0.002 if p == 0.20 else 0.003, 0.0005)
            check(f"{tag}: lots held within a few tenths", f["I"] - o["I"], 0.0, 0.3)
            check(f"{tag}: market-value capital within a few tenths", f["mv_capital"] - o["mv_capital"], 0.0, 0.3)
        if p == 0.20:
            check("sec09 fitted: cash on cost basis +0.85% at thirty years", f["excess"], 0.0085, 0.00005)
            check("sec09: ...against +1.36% at one sigma", o["excess"], 0.0136, 0.00005)


# Config's temp_fast and temp_slow with the S&P 500's own ratios in the market's part, as
# reversion.with_market fits them: section 09's lead of 1.6 points.
TEMP_WITH_MARKET = ((0.236, 2.0), (0.133, 20.0))


def _check_temporary_process():
    """Section 06's "A price that partly comes back" (para:price-partly-comes-back): the
    process at the running example, and -- where the calibration universe's prices are
    cached -- the measurement behind the parameters Config pins (code/reversion.py)."""
    C = model.replace(Config(), temp="fitted")
    P = model._temp_params(C)
    s2 = C.sigma ** 2
    check("sec06: the fast part a tenth of sigma^2", P["fast"][1] / s2, 0.10, 0.005)
    check("sec06: the slow part a tenth of sigma^2", P["slow"][1] / s2, 0.10, 0.005)
    check("sec06: sigma_P = 17.8%", sqrt(P["sp2"]), 0.178, 0.0005)
    check("sec06: the fast part's spread 0.76%", sqrt(P["fast"][2]), 0.0076, 0.00005)
    check("sec06: the slow part's spread 2.7%", sqrt(P["slow"][2]), 0.027, 0.0005)
    check("sec06: the fast part halves in five sessions",
          log(2) / P["fast"][0] * model.TEMP_SESSIONS, 5.0, 1e-9)
    check("sec06: the slow part in 63", log(2) / P["slow"][0] * model.TEMP_SESSIONS, 63.0, 1e-9)
    # the same in the third model's appendix, as rates and as what is left of a move
    check("third model's appendix: omega_f = 34.9 a year", P["fast"][0], 34.9, 0.05)
    check("third model's appendix: omega_s = 2.77 a year", P["slow"][0], 2.77, 0.005)
    check("third model's appendix: 7% of the fast part left after four weeks",
          exp(-P["fast"][0] * 4 / 52), 0.07, 0.005)
    check("third model's appendix: 81% of the slow part", exp(-P["slow"][0] * 4 / 52), 0.81, 0.005)
    check("sec06: the instantaneous return runs 0.41% above mu", model.temp_convexity(C), 0.0041, 0.00005)
    put = model._temp_put(C)
    check("sec06: a week's variance 3% below sigma^2 tau_p",
          1 - put["V"] / (s2 * C.tau_p), 0.03, 0.005)
    # What a typical position of the temporary parts -- each one spread below zero, at it, or
    # one above -- does to a new lot's chance of leaving and to a put's of being assigned.
    def move(t, z):
        """(mean, variance) of the log return over t from the state z spreads from zero."""
        parts = (P["fast"], P["slow"])
        return ((C.mu - C.delta - P["sp2"] / 2) * t
                - sum(z * sqrt(v) * (1 - exp(-kap * t)) for kap, _, v in parts),
                P["sp2"] * t + sum(v * (1 - exp(-2 * kap * t)) for kap, _, v in parts))
    x0 = model.entry_mean(C, "P")
    for z, leaves, assigned in ((-1, 0.51, 0.15), (0, 0.42, 0.20), (1, 0.33, 0.25)):
        mean, var = move(C.tau_c, z)
        check(f"sec06: a new lot leaves, temporary parts {z:+d} spread", N((mean - x0) / sqrt(var)),
              leaves, 0.005)
        mean, var = move(C.tau_p, z)
        check(f"sec06: a put is assigned, temporary parts {z:+d} spread",
              N((log(put["k"]) - mean) / sqrt(var)), assigned, 0.005)
    try:
        import os
        import earnings
        import reversion
    except ImportError:
        print("  skipped: the reversion measurement needs numpy")
        return
    # the third model's appendix: the fitted row of its table, and that up to a quarter the
    # fit to the corrected ratios gives nearly the same
    for q, want in zip(reversion.QS, (0.990, 0.965, 0.934, 0.893, 0.856, 0.836, 0.800, 0.765)):
        got = reversion.model_vr(*C.temp_fast, *C.temp_slow, q)
        check(f"third model's appendix: fitted variance ratio at {q} days", got, want, 0.0006)
        if q <= 63:
            check("  ...the corrected fit's", reversion.model_vr(0.12, 5.0, 0.10, 20.0, q), got, 0.002)
    try:
        market = reversion.market_ratios()
    except FileNotFoundError:
        print("  skipped: the S&P 500's own ratios (data/market/SP500TR.csv is not there)")
    else:
        check("sec06: the S&P 500's variance ratio since 1988, 0.76 at a month", market[21], 0.76, 0.005)
        check("sec06: ...0.67 at a quarter", market[63], 0.67, 0.005)
        check("sec09: the parts refitted with the market's as TEMP_WITH_MARKET has them",
              float(reversion.with_market(C, market) == TEMP_WITH_MARKET), 1.0, 0)
    if not (os.path.isdir(earnings.PRICE_DIR) and os.path.isdir(earnings.EDGAR_DIR)):
        print("  skipped: the calibration universe is not cached (python code/earnings.py)")
        return
    try:
        out = reversion.measure()
    except Exception as exc:                                   # a partial cache would fetch
        print(f"  skipped: the calibration universe could not be read ({exc})")
        return
    for q, want in zip(reversion.QS, (0.989, 0.962, 0.935, 0.895, 0.856, 0.829, 0.801, 0.762)):
        check(f"third model's appendix: measured variance ratio at {q} days", out["VR"][q], want, 0.0006)
    check("sec06: variance ratio 0.89 at a month", out["VR"][21], 0.89, 0.005)
    check("sec06: 0.83 at a quarter", out["VR"][63], 0.83, 0.005)
    check("third model's appendix: fully corrected, 0.80 at a year", out["full VR"][252], 0.80, 0.005)
    check("sec06: about 0.8 at a year", out["full VR"][252], 0.8, 0.05)
    check("third model's appendix: ...its closest fit 12% at 5 days and 10% at 20",
          float(out["full fast"] + out["full slow"] == (0.12, 5, 0.10, 20)), 1.0, 0)
    check("third model's appendix: the fit misses by 0.003 on average", out["rms"], 0.003, 0.0005)
    check("sec06: Config pins the fast part reversion.py fits",
          float(out["fast"] == C.temp_fast), 1.0, 0)
    check("sec06: ...and the slow part", float(out["slow"] == C.temp_slow), 1.0, 0)
    check("sec06: 68% of sigma^2 the name's own, as Config pins", out["idio"], C.temp_idio, 0.0005)


def _check_temporary_holding():
    """Section 07's "When part of a move comes back" (para:holding-temporary): the near
    walk's survival readings, and the mean and Wald's identity on stationary()'s pair --
    about forty minutes a regime, so read only where cached.  The temporary parts at exit
    are the identity's residual, as the second model's lost climb is."""
    one = model.Config()
    std = model.replace(one, temp="fitted")
    n0, n1 = occupation(one, "P"), occupation(std, "P")
    check("sec07 temp: leaves at its first call, 44% against 42%", n1["q(x0)"], 0.44, 0.005)
    check("sec07 temp: ...one sigma's 42%", n0["q(x0)"], 0.42, 0.005)
    check("sec07 temp: the median eight weeks", float(model.median_periods(n1)), 2.0, 0)
    far_args = dict(x_max=20.0, j_max=8000, eps=1e-7)
    if not all(model.temp_cached(std, h, **far_args) for h in (model.NEAR_H, model.NEAR_H / 2)):
        print("  skipped: the variant's stationary pair is not cached "
              "(model.stationary(Config(temp='fitted'), 'P'), ~40 minutes)")
        return
    f0, f1 = model.stationary(one, "P"), model.stationary(std, "P")
    W0, W1 = f0["E[J]"] * one.tau_c, f1["E[J]"] * std.tau_c
    check("sec07 temp: the mean 0.77 years", W1, 0.77, 0.005)
    check("sec07 temp: about a fifth below 0.97", 1 - W1 / W0, 0.21, 0.01)
    check("sec07 temp: one lot in thirty-two held at five years", 1 / f1["surv"][65], 32, 0.5)
    check("sec07 temp: ...against one in twenty-five", 1 / f0["surv"][65], 25, 0.5)
    a = occupation(std, "P", h=model.NEAR_H, **far_args)
    b = occupation(std, "P", h=model.NEAR_H / 2, **far_args)
    over = (4 * b["E[overshoot]"] - a["E[overshoot]"]) / 3
    x0 = model._temp_put(std)["x0"]
    put, Pm = model._temp_put(std), model._temp_params(std)
    alpha = (log(put["k"]) - put["M"]) / sqrt(put["V"])
    tail = model.phi(alpha) / (std.p_star * sqrt(put["V"]))
    u0 = -sum(v * (1 - exp(-kap * std.tau_p)) for kap, _, v in (Pm["fast"], Pm["slow"])) * tail
    nu_p = std.mu - std.delta - Pm["sp2"] / 2
    u_exit = x0 + over + u0 - nu_p * W1
    check("sec07 temp: entry 1.52%", 100 * x0, 1.52, 0.005)
    check("sec07 temp: overshoot 3.68 points", 100 * over, 3.68, 0.005)
    check("sec07 temp: the hole 5.20 points", 100 * (x0 + over), 5.20, 0.005)
    check("sec07 temp: the temporary parts 0.34% below zero at assignment", 100 * u0, -0.34, 0.005)
    check("sec07 temp: ...0.31% above at exit", 100 * u_exit, 0.31, 0.005)
    check("sec07 temp: they pay for 0.65 points", 100 * (u_exit - u0), 0.65, 0.005)
    check("sec07 temp: nu_P = 5.9%", nu_p, 0.059, 0.0005)
    check("sec07 temp: 4.55 points to climb", 100 * nu_p * W1, 4.55, 0.005)
    check("sec07 temp: the exit's temporary parts lie above zero", float(u_exit > 0), 1.0, 0)


def _check_temporary_returns():
    """Section 09's "A second answer: falls that come back" (para:edge-from-reversion):
    the excess split three ways (model.temp_selection) on the near pair, Standard and
    Conservative; and how far the lead rests on the fitted shares and on a spread."""
    std = model.replace(Config(), temp="fitted")
    occ = occupation(std, "P")
    rows = {"exposure": (0.0344, 0.0383, 0.0395, 0.0406),
            "convexity": (0.0031, 0.0034, 0.0035, 0.0036),
            "selection": (0.0226, 0.0171, 0.0150, 0.0127),
            "wheel": (0.0600, 0.0589, 0.0580, 0.0570),
            "stock": (0.0462, 0.0482, 0.0486, 0.0489),
            "lead": (0.0138, 0.0107, 0.0094, 0.0081)}
    sel = {H: model.temp_selection(std, occ, H) for H in (1.0, 5.0, 10.0, 30.0)}
    for key, want in rows.items():
        for H, w in zip((1.0, 5.0, 10.0, 30.0), want):
            check(f"sec09 temp @ {H:.0f}y: {key} {w:+.2%}", sel[H][key], w, 0.00005)
    check("sec09 temp: the book's delta 84% at five years", sel[5.0]["delta"], 0.84, 0.005)
    check("sec09 temp: ...89% at thirty", sel[30.0]["delta"], 0.89, 0.005)
    check("sec09 temp: the convexity term 0.41% a year", model.temp_convexity(std), 0.0041, 0.00005)
    # A held share's appreciation above a share from a random moment, per share held.
    check("sec09 temp: a held share 1.8% a year faster over the first year",
          sel[1.0]["shares"] / sel[1.0]["equity"], 0.018, 0.0005)
    check("sec09 temp: ...about 1% over thirty", sel[30.0]["shares"] / sel[30.0]["equity"], 0.0095, 0.0005)
    for H in (1.0, 5.0, 10.0, 30.0):
        check(f"sec09 temp @ {H:.0f}y: seven tenths of the selection in the shares",
              sel[H]["shares"] / sel[H]["selection"], 0.7, 0.05)
    put = model._temp_put(std)
    Pm = model._temp_params(std)
    alpha = (log(put["k"]) - put["M"]) / sqrt(put["V"])
    tail = model.phi(alpha) / (std.p_star * sqrt(put["V"]))
    entry = -sum(v * (1 - exp(-kap * std.tau_p)) for kap, _, v in (Pm["fast"], Pm["slow"])) * tail
    check("sec09 temp: lots arrive with the temporary parts 0.34% below zero", entry, -0.0034, 0.00005)
    con = model.replace(Config(p_star=0.10), temp="fitted")
    check("sec09 temp: Conservative leads by 0.86 points at thirty years",
          model.temp_selection(con, occupation(con, "P"), 30.0)["lead"], 0.0086, 0.00005)
    # How far it rests on the fitted shares (half, and half as much again) and what a
    # spread adds: each a near pair of its own, cached under data/temp/.
    for scale, want in ((0.5, 0.002), (1.5, 0.016)):
        cfg = model.replace(std,             # rounded, so the cache's key is the shares'
                            temp_fast=(round(std.temp_fast[0] * scale, 6), std.temp_fast[1]),
                            temp_slow=(round(std.temp_slow[0] * scale, 6), std.temp_slow[1]))
        check(f"sec09 temp: shares x {scale:g}, the lead at thirty years",
              model.temp_selection(cfg, occupation(cfg, "P"), 30.0)["lead"], want, 0.0005)
    # The third model's appendix: the fit to variance ratios with the estimator's whole
    # bias taken out, 12% at 5 sessions and 10% at 20 (measured 2026-12-23).
    other = model.replace(std, temp_fast=(0.12, 5.0), temp_slow=(0.10, 20.0))
    check("third model's appendix: the lead at thirty years on the corrected fit",
          model.temp_selection(other, occupation(other, "P"), 30.0)["lead"], 0.0055, 0.0005)
    mkt = model.replace(std, temp_fast=TEMP_WITH_MARKET[0], temp_slow=TEMP_WITH_MARKET[1])
    lead = model.temp_selection(mkt, occupation(mkt, "P"), 30.0)["lead"]
    check("sec09 temp: the market's part coming back too, the lead at thirty years", lead, 0.016, 0.0005)
    check("sec09 temp: ...double", lead / sel[30.0]["lead"], 2.0, 0.05)
    rich = model.replace(std, iv_spread=0.01)
    slope = (model.temp_selection(rich, occupation(rich, "P"), 30.0)["wheel"]
             - sel[30.0]["wheel"]) / 1.0
    check("sec09 temp: 74bp a year per volatility point at thirty years", slope, 0.0074, 0.00005)
    check("sec09 temp: the break-even 1.1 volatility points cheap",
          -sel[30.0]["lead"] / slope, -1.1, 0.05)


def _check_temporary_boundaries():
    """Section 10's "When part of a move comes back" (para:boundaries-temporary)."""
    C = model.replace(Config(), temp="fitted")
    b = model.temp_boundaries(C)
    crit = criteria(Config(), "P")
    check("sec10: sigma_P^2 = 0.80 sigma^2", b["permanent share"], 0.80, 0.005)
    check("sec10: lots come back below sigma 43.4%", b["sigma_count"], 0.434, 0.0005)
    check("sec10: capital below 30.7%", b["sigma_capital"], 0.307, 0.0005)
    check("sec10: lots below delta 8.4%", b["delta_count"], 0.084, 0.0005)
    check("sec10: capital below delta 6.8%", b["delta_capital"], 0.068, 0.0005)
    check("sec10: theta 3.71 against 2.75", b["theta"], 3.71, 0.005)
    check("sec10: ...one sigma's 2.75", crit["tail_exponent"], 2.75, 0.005)
    check("sec10: clears the capital boundary by 10.7 points", b["sigma_capital"] - C.sigma, 0.107, 0.0005)
    # At mu = 7% both were read at sigma = 28%, past both capital boundaries; at 10% the
    # components' boundary is 30.7%, and each is read where it settles within the century.
    for temp, s, late_q, theory_q in (("fitted", 0.34, 0.0167, 0.0170),
                                      ("none", 0.30, 0.0147, 0.0150)):
        hi = model.replace(Config(), sigma=s, temp=temp)
        o = occupation(hi, "P", h=0.01, x_max=16.0, j_max=1300)
        late = log(o["basis"][-1] / o["basis"][-27]) / (26 * hi.tau_c)
        var = model.temp_boundaries(hi)["sp2"] if temp == "fitted" else hi.sigma ** 2
        check(f"sec10: at sigma {s:.0%}, {temp}: a cohort's capital grows {late_q:.2%} in its 100th year",
              late, late_q, 0.00005)
        check(f"sec10: ...against {theory_q:.2%}", var - (hi.mu - hi.delta), theory_q, 0.00005)


def _check_statements():
    """The live account's reader on made-up rows, needing no account.

    The day of a trade is what this guards. Until 2027-01-02 it was inferred
    from a date alone, one session early for the first half hour of a session
    from April to October, and every live figure priced on an entry carried it:
    nothing failed, and the entry law read 66.6 assignments for 59.7.
    """
    import contextlib
    import io
    from datetime import date, datetime
    from types import SimpleNamespace as NS
    from zoneinfo import ZoneInfoNotFoundError
    try:
        import statements
        from analyze_statement import parse
    except ZoneInfoNotFoundError:
        print("  SKIP  no time zone data here (pip install tzdata)")
        return

    def trade(stamp, symbol, qty, px, codes, reported):
        return NS(currency="USD", symbol=symbol, when=datetime(*stamp),
                  asset_class=NS(value="OPTION" if " " in symbol else "STOCK"),
                  quantity=qty, price=px, commission=-1.0,
                  codes=frozenset(codes.split(";")), report_date=reported)

    def cash(day, reported, kind, text, amount):
        return NS(currency="USD", date=day, report_date=reported,
                  kind=NS(value=kind), description=text, amount=amount)

    # Sydney is 14 hours ahead of New York in July and 16 in January.
    account = NS(last=date(2026, 1, 31), corporate_actions=[], trades=[
        # before the record starts: must not be read
        trade((2025, 4, 30, 1, 0), "ABT 02MAY25 90 P", -1, 1.0, "O", date(2025, 4, 29)),
        # Monday 9:40 in New York, still Monday in Sydney
        trade((2025, 7, 14, 23, 40), "ABT 18JUL25 94 P", -2, 0.5, "O", date(2025, 7, 14)),
        # a Friday expiry, stamped on Saturday and reported on Monday
        trade((2025, 7, 19, 6, 20), "ABT 18JUL25 94 P", 2, 0.0, "A;C", date(2025, 7, 21)),
        trade((2025, 7, 19, 6, 20), "ABT", 200, 94.0, "A;O", date(2025, 7, 21)),
        # Monday 9:40 in New York, Tuesday in Sydney
        trade((2026, 1, 13, 1, 40), "ABT 16JAN26 95 C", -2, 0.7, "O", date(2026, 1, 12)),
    ], cash_txns=[
        cash(date(2025, 8, 16), date(2025, 8, 15), "Dividends",
             "ABT(US1) Cash Dividend USD 0.59 per Share (Ordinary Dividend)", 118.0),
        cash(date(2025, 8, 16), date(2025, 8, 15), "Withholding Tax",
             "ABT(US1) CASH DIVIDEND USD 0.59 PER SHARE - US TAX", -17.7),
        cash(date(2025, 8, 20), date(2025, 8, 19), "Interest", "USD DEBIT INT FOR JUL-2025", -3.0),
        cash(date(2025, 9, 2), date(2025, 9, 1), "Fees", "ABT(US1) ADR Fee USD 0.02 per Share", -4.0),
    ])

    def run(through=None):
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            return parse(through), err.getvalue()

    real, statements._account = statements._account, lambda: account
    try:
        (positions, shares, divs, live), err = run()
        early, _ = run(date(2025, 7, 20))
    finally:
        statements._account = real
    p = positions[0]
    check("one position and one lot, nothing from before the record starts",
          (len(positions), len(shares), len(live)) == (1, 1, 1), True, 0)
    check("a sale in a summer session's first half hour is on its own Monday",
          p["open"] == date(2025, 7, 14), True, 0)
    check("an assignment is on its expiry, whenever it was reported",
          p["close"] == p["exp"] == shares[0][0] == date(2025, 7, 18), True, 0)
    check("a winter sale stamped on Tuesday is on Monday",
          live[0]["open"] == date(2026, 1, 12), True, 0)
    check("dividend rows are read in either letter case, on New York's day",
          [(d["kind"], d["country"], d["per_share"], d["day"]) for d in divs]
          == [("recv", None, 0.59, date(2025, 8, 15)), ("tax", "US", 0.59, date(2025, 8, 15))],
          True, 0)
    check("a security row the reader cannot use is reported, and only that",
          err.count("UNREAD SECURITY ROW") == 1 and "ADR Fee" in err, True, 0)
    check("--through leaves out what was reported later",
          (len(early[0]), len(early[1]), len(early[3])) == (0, 0, 1), True, 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--full", action="store_true",
                    help="also check the far-grid stationary figures (slow)")
    args = ap.parse_args()

    STD = Config(p_star=0.20, label="Standard")
    CON = Config(p_star=0.10, label="Conservative")

    # The three base walks the rest of the file reads: independent, so they go
    # out together rather than one after another.
    occ_p, occ_q, occ_c, occ_cq = pmap(
        _occ_job, [(STD, "P"), (STD, "Q"), (CON, "P"), (CON, "Q")])

    # Derived quantities the structural blocks below read.  They are hoisted
    # here rather than left where they were first needed because the
    # per-section assertion blocks that used to define them now live in
    # `code/examples/` -- this file keeps the setup and drops the duplicated
    # checks, so anything consumed further down has to be defined above the
    # first heading.
    crit_p, crit_q = criteria(STD, "P"), criteria(STD, "Q")
    nu_p = crit_p["nu"]
    e30 = economics(STD, "P", occ_p, horizon=30.0)
    # The extrapolated pair, hoisted for the same reason as the rest of this
    # block.  Capacity needs it because the transient inverse runs centuries
    # into the tail, where a single grid's O(h^2) bias has accumulated; section
    # 07's Wald bracket needs it because the identity is only as exact as the
    # E[W] put into it, and the near grid truncates a flat tail.  Solved here
    # rather than under --full, and --full reuses it.
    (far_p, f, t90), (far_q, g, _) = pmap(
        _stationary_job, [(STD, "P"), (STD, "Q")])

    # ------------------------------------------------------------------
    # Sections 05 to 08 are now checked by `code/examples/`, a module per
    # numbered formula: the entry law and the strike dial, the depth walk and
    # its two tables, the survival curve and E[W], Little's law and the depth
    # census.  `python -m examples --list` enumerates them.  What survives
    # here is only what no module can own.
    #
    # One comparison is checked nowhere at all, and should not be mistaken for
    # covered: section 05's live-account figures -- the 7.7% realized rate, the
    # 10.9% revealed dial, the 5.5% median moneyness -- are measured by
    # `model_vs_live.py` against statement data, and nothing reproduces them
    # (INF-2).
    print("--- Sections 05-08: what no example module can own ---")
    # Arithmetic on a displayed quantity, with no model function behind it and
    # no reason to add one: section 06's two examples in dollars, and section
    # 08's e^0.5, the capital a lot half a log-unit down ties up per share.
    #
    # The volatility drag: $100 up 20% and then down 20% is $96, and what that
    # loses a year is the sigma^2/2 of the running example's 20%.
    up_down = 100 * (1 + STD.sigma) * (1 - STD.sigma)
    check("price after a rise and a fall of 20%", up_down, 96, 1e-9)
    check("what that loses a year, against sigma^2/2",
          -log(up_down / 100) / 2, STD.sigma ** 2 / 2, 0.0005)
    # A dividend of $2.50 on prices equally far from $100 in logarithms.
    check("$80 and $125 are equally far from $100", log(80 / 100) + log(125 / 100),
          0, 1e-12)
    low, high = 100 * STD.delta / 80, 100 * STD.delta / 125
    check("yield of the same dividend at $80", low, 0.031, 0.0005)
    check("yield of the same dividend at $125", high, 0.020, 0.0005)
    check("average of the two yields", (low + high) / 2, 0.0256, 0.00005)
    # The strike of a lot 10 log-points deep, as a fraction of the price, and a
    # year of four-week calls sold at the average entry depth.
    check("strike over price at 10 log-points", exp(0.10), 1.105, 0.0005)
    check("a year of calls at the average entry depth",
          model.call_premium(STD, model.entry_mean(STD, "P")) / STD.tau_c, 0.21, 0.005)
    # A deep lot's income a year: the dividend after tax, and its calls.
    check("the dividend after withholding", STD.delta * (1 - STD.withhold), 0.021, 0.0005)
    check("a year of calls at 10 log-points", model.call_premium(STD, 0.10) / STD.tau_c,
          0.012, 0.0005)
    check("a year of calls at 15 log-points", model.call_premium(STD, 0.15) / STD.tau_c,
          0.001, 0.0005)
    # Two stocks with the same drift: their lots start equally deep, wait equally
    # long and are equally many, and the wheel earns more on the one that returns
    # more.  Thirty years, on one grid: the comparison needs no finer one.
    grown = Config(p_star=0.20, mu=0.075, delta=0.0, label="no dividend")
    same = []
    for C in (STD, grown):
        occ = occupation(C, "P", h=0.01, j_max=int(30 / C.tau_c) + 2)
        same.append((criteria(C, "P")["nu"], model.entry_mean(C, "P"),
                     economics(C, "P", occ, 30)))
    (nu1, x1, e1), (nu2, x2, e2) = same
    check("same drift on both stocks", nu2, nu1, 1e-12)
    check("same average entry depth", x2, x1, 1e-12)
    check("same number of lots held", e2["I"], e1["I"], 1e-9)
    check("the wheel's excess at mu = 10%, delta = 2.5%", e1["econ_excess"], 0.0415, 0.0005)
    check("the wheel's excess at mu = 7.5%, no dividend", e2["econ_excess"], 0.0225, 0.0005)
    check("capital per share of a lot 50% down in log terms", exp(0.5), 1.65, 0.01)
    # Section 05, what early exercise would change.  On the last day before the
    # shares go ex-dividend a call at price S pays S - K if exercised; if held,
    # it is a call on S*(1 - D) with no dividend left in its life.  model.py
    # solves this in the strike after the drop; here it is solved in the price
    # before it, the dividend a fraction of that price instead, which moves the
    # threshold by less than 0.05 points.
    #
    # These read 6.8/4.9/3.1/1.3/0.3 when II-25 raised them, measured from the
    # price after the drop, and 5.5/4.1/2.8/1.2/0.2 from 2026-08-05 to
    # 2026-12-25, with the yield left inside Black-Scholes as well: the same
    # dividend counted twice.
    def _early_call_threshold(days):
        tau, lo, hi = days / 365, 1.0, 3.0
        for _ in range(200):
            mid = (lo + hi) / 2
            held = bs_call(mid * (1 - STD.delta / 4), 1.0, tau, STD.sigma, STD.r)
            lo, hi = (lo, mid) if mid - 1 > held else (mid, hi)
        return (lo + hi) / 2 - 1

    for days, want in ((28, 0.0747), (21, 0.0554), (14, 0.0375),
                       (7, 0.0198), (3, 0.0088)):
        check(f"early call exercise needs the price this far above the strike, "
              f"{days}d out", _early_call_threshold(days), want, 0.0005)
    # The comparison the section draws: at the start of a period the threshold
    # is well past one period's typical move, 5.5%, and the lot starts below
    # the strike.
    check("...against one call period's typical move, sigma*sqrt(tau_c)",
          STD.sigma * sqrt(STD.tau_c), 0.055, 0.0007)
    # An ex-dividend date falls inside a four-week call about 4 times in 13.
    check("chance an ex-dividend date lands inside one call period",
          STD.tau_c / 0.25, 4 / 13, 0.01)
    # An invariant of the occupation walk rather than a quoted figure: the exit
    # mass sums to one whenever nu > 0.  Worth keeping beside
    # `examples/holding_trapped.py`, which reaches the same conclusion by a
    # closed form -- two independent routes to one answer.
    check("every lot eventually exits when nu > 0", occ_p["P[exit]"], 1.0, 0.002)
    _check_wald_die()

    # Section 07 replaced a one-sided "9% below" with a bracket, and the claim
    # that makes it worth printing is that BOTH ends are published constants and
    # the exact answer lies between them.  A module case can pin the three
    # numbers; only this can assert the ordering that is the point of them.
    wald = overshoot_wald(STD, "P", far_p)
    EW = far_p["E[J]"] * STD.tau_c
    check("Wald's identity recovers E[W] from the overshoot it implies",
          (economics(STD, "P", far_p)["E[x0]"] + wald["tax"]) / far_p["nu"],
          EW, 1e-12)
    if wald["E[T]_far"] < EW < wald["E[T]_near"]:
        print("PASS  E[W] sits inside the two published overshoot constants "
              f"({wald['E[T]_far']:.2f} < {EW:.2f} < {wald['E[T]_near']:.2f})")
    else:
        FAILURES.append("E[W] outside the far/near overshoot bracket")
    check("the grid charges more than beta says, by the barrier-distance gap",
          wald["overshoot"] / BETA, 1.170, 0.01)
    # BETA is asserted nowhere else, and section 07 now tells a reader that the
    # -0.5824 printed in the origin paper is a slip in its arithmetic rather
    # than a rival constant.  Chernoff (1965) Corollary 1(b) gives the number as
    # a Wiener-Hopf integral, even in lambda, which is a route to it independent
    # of the zeta closed form:
    #     -(1/2pi) int_{-inf}^{inf} lam^-2 log[ lam^2 / (2(1-e^(-lam^2/2))) ]
    # The integrand tends to 1/4 at the origin (both parts vanish to second
    # order) and beyond lam = 20 the exponential is dead, leaving a tail that
    # integrates in closed form.
    def _chernoff(lam):
        if lam < 1e-4:
            return 0.25 + lam * lam / 96
        return log(lam * lam / (2 * (1 - exp(-lam * lam / 2)))) / (lam * lam)

    L, n = 20.0, 2000
    h_c = L / n
    quad = sum((4 if i % 2 else 2) * _chernoff(i * h_c) for i in range(1, n))
    quad = (quad + _chernoff(0.0) + _chernoff(L)) * h_c / 3
    quad += (2 * log(L) + 2 - log(2)) / L        # the analytic tail past L
    check("beta as Chernoff's Wiener-Hopf integral, not as a zeta value",
          quad / pi, BETA, 5e-5)
    # Section 08 now says its [0,H] inventory row IS Little's law read over the
    # window -- "nothing is being approximated" -- and that rests on a claim
    # about what economics(horizon=H) computes: that _time_avg_weights gives
    # period j the expected time a lot spends in the window, not an
    # approximation to it.  The window residence has an independent definition,
    #     W(H) = (1/H) * integral_0^H (H - s) * S(s) ds,
    # S being the survival curve, which is the mean of min(W, H-U) for a lot
    # arriving uniformly in the window.  Integrating that on a grid that knows
    # nothing about call periods must reproduce E[I(over [0,H])]/lambda.
    lam_p = e30["lambda"]
    for H in (5.0, 10.0, 30.0):
        surv, steps = occ_p["surv"], 400          # sub-intervals per call period
        acc, ds = 0.0, STD.tau_c / steps
        s_pos = ds / 2
        while s_pos < H:
            j = int(s_pos / STD.tau_c)
            if j >= len(surv):
                break
            acc += (H - s_pos) * surv[j] * ds
            s_pos += ds
        check(f"in-window residence at {H:g}y: quadrature vs E[I]/lambda",
              acc / H,
              economics(STD, "P", occ_p, horizon=H)["I"] / lam_p, 2e-4)
    # A regression guard on a number no section prints, so it has no home in a
    # module: module cases assert what the article claims, and this is not a
    # claim the article makes.
    check("E[I] over 30 years (Standard, Q)",
          economics(STD, "Q", occ_q, horizon=30.0)["I"], 14.49, 0.12)

    # ------------------------------------------------------------------
    # Section 09's ledger, both sweeps, the sticky-dividend fixed point,
    # the trap depth, the Conservative regime and the collateral footnote
    # are all checked by `code/examples/returns_*.py`; section 10's two
    # boundaries and the tail exponent by `examples/stability_*.py`.
    # What is left here is what a module cannot own.
    print("--- Sections 09-10: what no example module can own ---")
    # The correction has no stationary value: held lot-time thins like the
    # holding-time tail while the yield inflates faster.
    check("yield inflation rate sigma^2/2", STD.sigma**2 / 2, 0.0200, 0.0001)
    check("held-time thinning rate nu^2/(2 sigma^2)",
          nu_p**2 / (2 * STD.sigma**2), 0.0378, 0.0002)
    # A buy-and-hold anchor stands the whole horizon, so it inflates by more.
    a = STD.sigma**2 * 30.0 / 2
    check("buy-and-hold inflation factor at 30y", (exp(a) - 1) / a, 1.370, 0.002)
    # The rejected per-lot version, kept as a check that it is the cost-basis
    # capital in disguise -- an unfunded +0.76pp, which is why it is wrong.
    naive = e30["dividends"] * ((e30["capital"] - STD.gamma_p * e30["k"])
                                / e30["I"] - 1)
    check("unfunded return from per-lot dividend anchoring (rejected)",
          naive / e30["mv_capital"], 0.0076, 0.0003)
    # Section 09 sets its own 45bp-per-volatility-point slope beside
    # Merton-Scholes-Gladstein's, and theirs has to be converted first: their
    # axis is *percent of model premium*, ours is volatility points.  The
    # bridge is vega -- one point of quoted volatility adds vega*0.01 to the
    # premium, so 10% of premium is 0.10*P/(vega*0.01) points.
    #
    # Every input is off the papers.  1978 fn. 11: the at-the-money six-month
    # CALL runs ~10% of stock price on the 136-stock sample.  1982 p. 8: the
    # average put/call price ratio is 84.9% at E/S = 1.  1978 fn. 14: the
    # semiannual dividend yield is 1.5%.  Their measured slopes are +100bp of
    # semiannual return per 10% of premium on the 1978 calls (Table 8) and
    # +80bp on the 1982 puts (Table 7).
    #
    # The one input NOT off the papers is the short rate, so the check runs
    # the whole plausible 1963-77 range and asserts the answer is insensitive
    # to it.  r = 6% is the internally consistent reading -- it is where their
    # observed put/call ratio reproduces put-call parity -- and it implies a
    # volatility of 33.6%, which the item had guessed at 30%.
    print("--- Section 09: converting MSG's premium axis to volatility points ---")
    T_msg, DIV = 0.5, 0.03
    call_px, put_px = 0.10, 0.10 * 0.849

    def _msg_sigma(r):
        lo, hi = 0.01, 3.0
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = ((mid, hi) if bs_call(1.0, 1.0, T_msg, mid, r, DIV)
                      < call_px else (lo, mid))
        return (lo + hi) / 2

    def _msg_vega(sigma, r):
        d1 = ((r - DIV + sigma**2 / 2) * T_msg) / (sigma * sqrt(T_msg))
        return exp(-DIV * T_msg) * phi(d1) * sqrt(T_msg)

    for r, sig_lo, sig_hi in ((0.05, 0.34, 0.35), (0.06, 0.33, 0.34),
                              (0.08, 0.31, 0.33)):
        s = _msg_sigma(r)
        check(f"MSG's 10%-of-spot ATM call implies sigma at r = {r:.0%}",
              s, (sig_lo + sig_hi) / 2, (sig_hi - sig_lo) / 2)
        v = _msg_vega(s, r)
        # Their slope, annualised by doubling the semiannual figure, per point.
        check(f"...1982 put slope, bp per vol point per year at r = {r:.0%}",
              2 * 0.0080 / (0.10 * put_px / (v * 0.01)), 0.0052, 0.0004)
        check(f"...1978 call slope, same units at r = {r:.0%}",
              2 * 0.0100 / (0.10 * call_px / (v * 0.01)), 0.0055, 0.0004)
    # Their observed put/call ratio reproduces parity at r = 6%, which is what
    # licenses quoting that column rather than assuming a rate.
    check("MSG's observed put price against put-call parity at r = 6%",
          call_px - exp(-DIV * T_msg) + exp(-0.06 * T_msg), put_px, 0.001)

    # Israelov & Nielsen (2014), p. 26: a one-month at-the-money call on a
    # $100 index, r = delta = 0, 6% excess return, sold at 18% implied against
    # 16% realised -- then, in the zero-premium case section 09 quotes, at 16%.
    # Their figures are reproduced first, so the check is on their example and
    # not on our reading of it; then their 51% is shown to be the delta at sale
    # (the shortcut section 09 names), and the life-averaged delta is computed
    # two ways that share nothing: model.life_delta's quadrature of E[Delta*S]
    # over the month, and the call's expected payoff in closed form, since at
    # r = 0 Black-Scholes gives E_P[C_T] - C_0 = Delta_bar * mu * tau exactly.
    print("--- Section 09: Israelov and Nielsen's 51%, at sale and over the call's life ---")
    T_in, MU_in, SIG_in = 1 / 12, 0.06, 0.16
    check("I&N's call at 18% implied, $2.07 on $100",
          bs_call(1.0, 1.0, T_in, 0.18, 0.0), 0.0207, 0.00005)
    c_in = bs_call(1.0, 1.0, T_in, SIG_in, 0.0)
    check("...at 16%, $0.23 cheaper", bs_call(1.0, 1.0, T_in, 0.18, 0.0) - c_in,
          0.0023, 0.00005)
    check("...twelve a year, '22.1% of net asset value'", 12 * c_in, 0.221, 0.0005)
    d_sale = N(SIG_in * sqrt(T_in) / 2)
    check("...the call's delta at sale, their 51% ('the delta is 49%')",
          d_sale, 0.509, 0.0005)
    C_in = Config(mu=MU_in, r=0.0, delta=0.0, sigma=SIG_in, withhold=0.0)
    d_life = model.life_delta(C_in, "P", 0.0, T_in)
    check("...averaged over the month by eq:life-delta, section 09's 53%",
          d_life, 0.532, 0.0005)
    # E_P[(S_T - K)^+] is a Black-Scholes call priced at the real-world drift
    # and carried forward: e^(m*tau) * bs_call(r = m).
    e_payoff = exp(MU_in * T_in) * bs_call(1.0, 1.0, T_in, SIG_in, MU_in)
    check("...the same from the call's expected payoff, difference",
          (e_payoff - c_in) / (MU_in * T_in) - d_life, 0.0, 1e-9)

    # Section 09's leverage result rests on two identities in L, and
    # `examples/returns_leverage.py` can only pin the article's own points on
    # them.  Both are checked here across the whole axis instead.
    #
    # Neutrality.  With no cash in the account the spread at which leverage is
    # exactly neutral is the strategy's own excess return, at EVERY leverage.
    # The account's cash -- the collateral and the premiums held -- is set
    # against the debit (TODO II-35), and then the neutral spread is
    # excess*(L - 1)/(L - 1 - c*L): above the excess, by most where the debit
    # is smallest.  A single case cannot show "at every L", so both are
    # checked across the axis.
    ex30 = e30["econ_excess"]
    c30 = (STD.gamma_p * e30["k"] + e30["premium_held"]) / e30["mv_capital"]
    for L in (1.0, 1.0861, 1.1349, 1.5, 2.0, 4.0, 10.0):
        check(f"no cash: leverage is neutral at L = {L:g} when the spread is the excess",
              levered_excess(ex30, L, ex30), ex30, 1e-12)
    for L in (1.0861, 1.1349, 1.5, 2.0, 4.0, 10.0):
        s_star = ex30 * (L - 1) / (L - 1 - c30 * L)
        check(f"with the account's cash: neutral at L = {L:g} at excess*(L-1)/(L-1-cL)",
              levered_excess(ex30, L, s_star, c30), ex30, 1e-12)
    check("an unlevered book pays no spread, whatever the rate",
          levered_excess(ex30, 1.0, 0.03, c30), ex30, 1e-12)
    # And the verdict is invariant to financing, up to the premiums held: the
    # same L and spread apply to a levered buy-and-hold, whose cash is the
    # same share of its capital as the wheel's collateral, so the gap scales
    # by L and keeps only spread times the premiums the wheel alone holds.
    # If this ever fails otherwise, the wheel-versus-stock headline has become
    # a claim about borrowing.
    bh30 = buy_hold_excess(STD, "P") * e30["I"] / e30["mv_capital"]
    bh_c = 1.0 - e30["I"] / e30["mv_capital"]
    held = e30["premium_held"] / e30["mv_capital"]
    for L in (1.0861, 1.1349, 1.1557, 2.0):
        for spread in (0.0, 0.015, 0.03):
            gap = (levered_excess(ex30, L, spread, c30)
                   - levered_excess(bh30, L, spread, bh_c))
            check(f"wheel - buy-and-hold at L = {L:.4f}, spread {spread:.1%},"
                  f" scales by L", gap / L - (ex30 - bh30) - spread * held, 0.0, 1e-15)
    # The equity-required row against the capital it is a fraction of: shares
    # paid for in full require the whole of Track B, which is the row's
    # definition checked from the boundary rather than restated.
    check("equity required at gamma_s = 1 is Track B itself",
          equity_required(Config(gamma_s=1.0), e30) - e30["mv_capital"],
          0.0, 1e-12)

    # ------------------------------------------------------------------
    print("--- Section 10: stability ---")
    print(f"      P-world: count {'stable' if crit_p['count_ok'] else 'UNSTABLE'}, "
          f"capital {'stable' if crit_p['capital_ok'] else 'UNSTABLE'}")
    print(f"      Q-world: count {'stable' if crit_q['count_ok'] else 'UNSTABLE'}, "
          f"capital {'stable' if crit_q['capital_ok'] else 'UNSTABLE'}")
    if crit_p["capital_ok"] and not crit_q["capital_ok"]:
        print("PASS  the two measures disagree on capital stability (the "
              "article's sharpest comparison)")
    else:
        FAILURES.append("measure disagreement on capital stability")
    hi_vol = Config(sigma=0.50)
    # The trapped fraction, three ways.  This block replaced a check that
    # integrated eq:trapped's own integrand against the entry density and
    # called the agreement a cross-check: it tested the truncated-normal
    # expectation and could not see the approximation being made, which is
    # the one thing here that is wrong (TODO II-29).
    #
    # First, the closed form against the walk it is an approximation of.  The
    # gap is not noise and is not allowed to drift: BETA is a b -> infinity
    # constant applied at b = 0.28 of a step, and it reads low by 8%.  (The
    # example was sigma = 40% at mu = 7%; at 10% that sits just past the lots'
    # boundary, 38.7%, so section 07 moved it to 50%.)
    walk = trapped_fraction_walk(hi_vol, "P")
    cf = trapped_fraction(hi_vol, "P")
    check("trapped fraction: the walk itself (section 07 quotes this)",
          walk["trapped"], 0.05055, 5e-5)
    check("  ...and eq:trapped's closed form runs this far below it",
          1 - cf / walk["trapped"], 0.078, 0.004)
    check("  the walk's own [lower, upper] bracket has closed",
          walk["bracket"], 0.0, 2e-6)
    # Second, the zero-depth end, where the answer is published rather than
    # measured -- and two independent series land on it.  Janssen & van
    # Leeuwaarden's theorem 1 is a zeta expansion; Spitzer's identity is a
    # sum over P(S_n > 0) that knows nothing about zeta functions.  Agreement
    # to ten digits is a check on the coefficients ZETA_HALF as much as on the
    # theorem, since a mistyped constant would show up here and nowhere else.
    m_h, s_h = hi_vol.world("P")
    theta = abs(m_h - s_h**2 / 2) * sqrt(hi_vol.tau_c) / s_h
    spitzer, n = 0.0, 1
    while True:                       # P(M = 0) = exp(-sum_n P(S_n > 0)/n)
        term = N(-theta * sqrt(n)) / n
        spitzer += term
        if term < 1e-14 and n > 100:
            break
        n += 1
    check("P(M = 0): Janssen & van Leeuwaarden's series vs Spitzer's",
          trapped_zero_depth(hi_vol, "P"), exp(-spitzer), 1e-9)
    check("  ...and eq:trapped runs 17.6% low there, its worst case",
          1 - trapped_fraction(hi_vol, "P", zero_depth=True)
          / trapped_zero_depth(hi_vol, "P"), 0.176, 0.002)
    # Third, the walk against that published endpoint: same machinery as the
    # figure above, run at a point where the exact answer is known, which is
    # what makes it evidence for the figure rather than for itself.  Coarser
    # grids and a linear extrapolation, since the entry point is the lowest
    # cell and so moves with h -- hence the looser tolerance.
    check("  the walk reproduces that endpoint from a standing start",
          trapped_fraction_walk(hi_vol, "P", h=0.04, zero_depth=True)["trapped"],
          trapped_zero_depth(hi_vol, "P"), 0.005)

    # ------------------------------------------------------------------
    # Line endings, because a whole-file rewrite that flips them produces a
    # diff in which every line has changed and the real edit is invisible inside
    # it -- twice on 2026-08-05.  The check before this one held each file to
    # its own baseline, CRLF or LF, and would have passed a file holding both.
    # Every text file has been LF since 2026-12-04 (CLAUDE.md, Cautions), and
    # .gitattributes keeps git from converting them on checkout, so one carriage
    # return anywhere is a write that did not go through the tooling -- most
    # often PowerShell's `>`, which writes CRLF whatever Python sends.  The
    # files are git's list where git is present, so data/ and caches are never
    # read; without it, every text file under the tracked directories.
    print("--- Structural: every text file is LF ---")
    import os as _os
    import subprocess as _sp
    _root = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
    _TEXT = (".md", ".py", ".svg", ".tsv", ".txt", ".csv", ".json",
             ".gitignore", ".gitattributes")
    try:
        _files = _sp.run(["git", "ls-files", "-z"], cwd=_root, check=True,
                         capture_output=True).stdout.decode().split("\0")
    except (OSError, _sp.CalledProcessError):
        _files = []
        for _d in ("", "sections", "code", "code/examples", "figures"):
            _files += [_os.path.join(_d, _n)
                       for _n in _os.listdir(_os.path.join(_root, _d))]
    _crlf = []
    for _rel in sorted(f for f in _files if f.endswith(_TEXT)):
        _p = _os.path.join(_root, _rel)
        if not _os.path.isfile(_p):
            continue                  # deleted in the work tree, not yet staged
        with open(_p, "rb") as _fh:
            if b"\r" in _fh.read():
                _crlf.append(_rel)
    check("no text file holds a carriage return", not _crlf, True, 0)
    for _msg in _crlf:
        print(f"      {_msg}")

    print("--- Structural: the day of a live trade ---")
    _check_statements()

    # ------------------------------------------------------------------
    # Section 09 sets its betas beside the ones published for BXM, and
    # explains the difference by running the index's construction through the
    # model (`bxm_beta.py`): on the two clocks -- each option's life, and
    # 21-day overlapping windows, the published one -- and in the two worlds,
    # constant sigma and the S&P 500's measured swings.  48 paths reproduce the
    # script's 200 to about 0.01, so the cheap run is the one wired in here.
    print("--- Section 09: the model's buy-write against BXM's published betas ---")
    import bxm_beta
    kw = dict(paths=48)
    const = bxm_beta.measure(**kw)
    # Analytic, not simulated: an at-the-money call gives away the whole of
    # every rise to its expiry, so over its life the up-side payoff is flat.
    check("over each option's life the up-beta is exactly zero",
          const["life"][0], 0.0, 0.002)
    check("...and the down-beta exceeds 1, the return being on cost",
          const["life"][1], 1.025, 0.01)
    check("on overlapping 21-day windows, constant sigma: up-beta",
          const["over"][0], 0.173, 0.015)
    check("...down-beta, near the published 0.85", const["over"][1], 0.825, 0.015)
    check("...plain beta", const["over"][2], 0.455, 0.015)
    check("...a strike 2% above spot: up-beta",
          bxm_beta.measure(offset=0.02, **kw)["over"][0], 0.293, 0.015)
    lev = bxm_beta.measure(sv=True, **kw)
    check("with the S&P's swings and its leverage effect: up-beta",
          lev["over"][0], 0.384, 0.02)
    check("...down-beta", lev["over"][1], 0.833, 0.02)
    check("...plain beta, against the published 0.62", lev["over"][2], 0.578, 0.02)
    # The calibration, measured on the simulated paths as it was on the index.
    check("...the simulated swings: sd of log monthly vol (index 0.48-0.51)",
          lev["stats"][0], 0.49, 0.02)
    check("...a month's return against its change in log vol (index -0.35 to -0.43)",
          lev["stats"][2], -0.34, 0.03)
    check("...and with implied volatility 1.2x realized: up-beta",
          bxm_beta.measure(sv=True, iv_mult=1.2, **kw)["over"][0], 0.427, 0.02)

    # The real-index half (`bxm_real.py`), when its three series are in
    # data/market/: they are Cboe's, S&P's and FRED's, so the public repository
    # does not carry them.  Windows are fixed by date, so a longer download
    # reproduces these to the digit.
    print("--- Section 09 / 14: BXM's published betas from the index's own history ---")
    import bxm_real
    if not bxm_real.available(_root):
        print("SKIP  data/market/ not present; see bxm_real.py for the three downloads")
    else:
        _D = bxm_real.load(_root)
        (_s1, _e1), (_s2, _e2) = bxm_real.WINDOWS
        _a = bxm_real.real_betas(_D, _s1, _e1)
        _b = bxm_real.real_betas(_D, _s2, _e2)
        check("real BXM 2002-2014, section 09's estimator: up-beta", _a["total"][0], 0.530, 0.002)
        check("...down-beta", _a["total"][1], 0.826, 0.002)
        check("...plain beta", _a["total"][2], 0.650, 0.002)
        check("...through the origin misses the down side", _a["through the origin"][1], 0.711, 0.002)
        check("real BXM 2002-2026: up-beta", _b["total"][0], 0.441, 0.002)
        check("...down-beta", _b["total"][1], 0.870, 0.002)
        check("...plain beta", _b["total"][2], 0.633, 0.002)
        _syn = bxm_real.synthetic(_D, _s2, _e2, bxm_real.trailing_iv())
        check("synthetic BXM on the real path, priced at each month's vol: up-beta",
              _syn["betas"][0], 0.471, 0.002)
        check("...down-beta", _syn["betas"][1], 0.850, 0.002)
        check("...its 21-day returns against the real index's", _syn["corr"], 0.965, 0.002)
        check("...at a constant 18% instead: up-beta",
              bxm_real.synthetic(_D, _s2, _e2, bxm_real.constant_iv(0.18))["betas"][0], 0.244, 0.002)
        _med, _sd, _ac, _co = bxm_real.swings(_D, *bxm_real.SWING_WINDOW)
        check("the S&P 500's monthly vol 1988-2026: sd of its log", _sd, 0.48, 0.005)
        check("...month-to-month autocorrelation", _ac, 0.64, 0.005)
        check("...a month's return against its change", _co, -0.43, 0.005)

    # This book under the same swings (`wheel_sim.py --scenario stochvol`),
    # rerun at the article's 1,280 paths and seed, so every figure is the one
    # quoted, to its printed digits (about 20 s).  A smaller run cannot carry
    # the holding-time figures: at 320 paths E[I]/lambda's standard error is
    # as large as the change.  The premium-less up-beta and the spread of a
    # rise are section 09's reason the up-beta's direction turns on the
    # leverage effect; the rise of volatility to assignment, the exits at the
    # first call expiry and the exit rate by depth are why inventory falls.
    # Re-pinned 2026-11-23, when the simulator's event clock took the float drift's
    # stray draws out of its paths: eight figures moved, each inside its standard
    # error (E[I] with the leverage effect the most, 9.909 to 9.939 lots), and none
    # at the precision section 09 quotes.  Re-pinned 2026-12-11 at the running example's
    # mu = 10% (TODO II-44): every figure moved but the spreads and the volatility at
    # assignment, which do not depend on the drift.
    print("--- Section 09: this book's betas and holding time under changing volatility ---")
    import wheel_sim as W
    _eta = W.SV_SD_LOGVOL * sqrt(2 * log(2) / W.SV_HALF_LIFE)
    _sv_runs = (dict(), dict(sv_eta=_eta, sv_half_life=W.SV_HALF_LIFE, sv_rho=0.0),
                dict(sv_eta=_eta, sv_half_life=W.SV_HALF_LIFE, sv_rho=W.SV_RHO_INDEX))
    _sv_P = [W.Params(delta=0.025, years=30.0, paths=1280, seed=20260722, **kw)
             for kw in _sv_runs]
    _sv_jobs = [W.batch_jobs(P) for P in _sv_P]
    _sv_out = pmap(W._batch, [j for js in _sv_jobs for j in js])
    _sv_agg, _k = [], 0
    for js in _sv_jobs:
        _sv_agg.append(W.merge_all(_sv_out[_k:_k + len(js)]))
        _k += len(js)
    _c, _n, _l = (W._sv_row(P, g) for P, g in zip(_sv_P, _sv_agg))
    _d3, _d4 = 0.0006, 0.00006       # half a unit in the printed third / fourth place
    for _name, _row, _g, _want in (
            ("one volatility", _c, _sv_agg[0],
             (None, None, None, None, 0.036, 0.110, 0.424, 8.086, 0.779,
              (0.355, 0.019), (0.0183, 0.0011))),
            ("moving, no leverage effect", _n, _sv_agg[1],
             (0.740, 0.967, 0.867, 0.714, 0.041, 0.140, 0.438, 7.451, 0.710,
              (0.338, 0.017), (0.0219, 0.0055))),
            ("moving, leverage effect", _l, _sv_agg[2],
             (0.850, 0.986, 0.931, 0.825, 0.036, 0.123, 0.492, 7.289, 0.717,
              (0.284, 0.021), (0.0152, 0.0021)))):
        up, dn, pl, upx, sd, near, first, inv, held, km, exits = _want
        for _key, _v in (("up-beta", up), ("down-beta", dn), ("plain beta", pl),
                         ("up-beta, no premium", upx)):
            if _v is not None:
                check(f"{_name}: {_key}", _row[_key], _v, _d3)
        check(f"{_name}: the spread of a four-week rise", _row["sd of a rise"], sd, _d3)
        check(f"{_name}: call periods begun within 2% of the strike",
              _row["within 2% of strike"], near, _d3)
        check(f"{_name}: lots leaving at their first call expiry",
              _row["left at first expiry"], first, _d3)
        check(f"{_name}: E[I], lots", _row["E[I], lots"], inv, _d3)
        check(f"{_name}: E[I]/lambda, years", _row["E[I]/lambda, years"], held, _d3)
        for _h, _s in zip((3, 120), W.km_survival(_g.durations, (3, 120))):
            check(f"{_name}: still held at {_h} months", _s, km[_h == 120], _d3)
        # The median, read off the Kaplan-Meier curve as the scenario prints it:
        # what does not move while the mean does.
        _med = next(t for t, s in zip(*W._km_curve(_g.durations)) if s <= 0.5)
        check(f"{_name}: median holding time, months (eight weeks)", _med, 1.85, 0.006)
        for _i, _r in zip((4, 5), exits):
            _b = _g.bins[_i]
            check(f"{_name}: exit rate a period at depth {W.DEPTH_EDGES[_i]:.2f}-"
                  f"{W.DEPTH_EDGES[_i + 1]:.2f}", _b[1] / _b[0], _r, _d4)
    check("one volatility: the volatility at assignment is the volatility at sale",
          _c["vol rise to assignment"], 1.0, 1e-12)
    check("moving, no leverage effect: volatility at assignment over at the put's sale",
          _n["vol rise to assignment"], 1.040, _d3)
    check("moving, leverage effect: the fall that assigns a lot raises volatility",
          _l["vol rise to assignment"], 1.299, _d3)
    # By identity, not by measurement: below its strike a lot without its
    # premium is the share, so every falling period's return is the stock's.
    for _g in _sv_agg[1:]:
        check("premium left out, the down-beta is exactly one whatever volatility does",
              _g.betas(premium=False)[1], 1.0, 1e-9)

    # ------------------------------------------------------------------
    # The example harness turns a command line into a Config, and it must not
    # pin a field that __post_init__ derives.  `cadence` is declared None and
    # resolved to tau_p; taking the parser's default off a CONSTRUCTED Config
    # therefore handed back 1/52 and made every `--tau-p` case silently wrong
    # (INF-6).  `holding_trapped.py` carries the behavioural case; this checks
    # the mechanism, so a new derived field cannot reopen the same trap
    # somewhere no Case happens to look.
    print("--- Structural: the example harness does not pin derived fields ---")
    from dataclasses import MISSING, fields
    from examples._harness import build_parser, params_from
    from examples import holding_trapped as _ht
    _defaults = vars(build_parser(_ht).parse_args([]))
    # `fld`, not `f`: main() already binds `f` to a far-grid result at the top
    # and reads it again several hundred lines below.
    for fld in fields(Config):
        if not fld.init or fld.name == "label":
            continue
        check(f"parser default for --{fld.name.replace('_', '-')} is declared",
              _defaults[fld.name] == fld.default, True, 0)
        check(f"...and {fld.name} declares one at all",
              fld.default is not MISSING, True, 0)
    # The whole point, stated as one assertion: no flags must reproduce the
    # model's own defaults exactly, or every headline figure is off by whatever
    # the harness pinned.
    check("an empty command line reproduces Config()",
          params_from(_ht, "")["cfg"] == Config(), True, 0)
    # And a derived field must follow its parent rather than sit where the
    # reference instance left it.
    for tp, want in ((1 / 52, 1 / 52), (1 / 12, 1 / 12), (0.25, 0.25)):
        check(f"cadence follows --tau-p {tp:.4f}",
              params_from(_ht, f"--tau-p {tp}")["cfg"].cadence, want, 1e-9)
    # An explicit --cadence still wins, which is the behaviour the flag exists
    # for: T > tau_p is a real configuration (a put every month at a weekly
    # tenor), and the fix must not have made the two fields one.
    _c = params_from(_ht, "--tau-p 0.0192308 --cadence 0.25")["cfg"]
    check("an explicit --cadence still overrides tau_p", _c.cadence, 0.25, 1e-9)
    check("...without disturbing tau_p", _c.tau_p, 0.0192308, 1e-9)

    # ------------------------------------------------------------------
    # The convolution has two implementations, and only one of them is the
    # reference: if numpy is installed everything above ran through it, so the
    # stdlib loop it replaced is exercised here on a short walk.
    print("--- Structural: numpy fast path == pure-Python reference ---")
    if model._np is None:
        print("SKIP  numpy not installed; the reference path is the only path")
    else:
        short = dict(j_max=40, min_steps=0)
        fast = occupation(STD, "P", **short)
        try:
            model._np, saved = None, model._np
            ref = occupation(STD, "P", **short)
        finally:
            model._np = saved
        for key in ("E[J]", "E[prem]", "E[basis]", "E[exitcost]", "P[exit]",
                    "q(x0)", "escaped"):
            check(f"{key}: numpy vs. reference (relative)",
                  fast[key] / ref[key] - 1.0, 0.0, 1e-12)
        check("survival curve: largest absolute disagreement",
              max(abs(a - b) for a, b in zip(fast["surv"], ref["surv"])),
              0.0, 1e-14)
        check("conditional depth: largest absolute disagreement",
              max(abs(a - b) for a, b in zip(fast["depth"], ref["depth"])),
              0.0, 1e-14)
        check("measured overshoot: disagreement",
              abs(fast["E[overshoot]"] - ref["E[overshoot]"]), 0.0, 1e-14)
        # The daily census convolves on its own, past the walk's step.
        edges = [0.0, 0.02, 0.05, 0.10, 0.20, 0.35, 0.60, 9.0]
        fast = model.daily_census(STD, "P", edges, horizon=1.0, h=0.02)
        try:
            model._np, saved = None, model._np
            ref = model.daily_census(STD, "P", edges, horizon=1.0, h=0.02)
        finally:
            model._np = saved
        check("daily census: numpy vs. reference, largest disagreement",
              max([abs(fast[0] - ref[0]), abs(fast[2] - ref[2])]
                  + [abs(a - b) for a, b in zip(fast[1], ref[1])]), 0.0, 1e-14)

    # ------------------------------------------------------------------
    # TODO IV-10.  Read once a period, on the grid day before the exits leave,
    # the daily census below the strike is the next period's start: the census
    # depth_census integrates, to the walk's eps.  The drift is raised so that
    # almost no mass is left at the period cap or past x_max, where the two
    # are built to differ.
    print("--- Structural: the daily census read once a period is the census ---")
    edges = [0.0, 0.02, 0.05, 0.10, 0.20, 0.35, 0.60, 9.0]
    fast_exit = model.replace(STD, mu=0.30)
    _, day_bins, day_mean = model.daily_census(fast_exit, "P", edges, days=1, h=0.02)
    grid_bins, grid_mean, _ = depth_census(fast_exit, "P", edges, h=0.02)
    check("mean depth, relative", day_mean / grid_mean - 1.0, 0.0, 1e-8)
    check("bins, largest disagreement",
          max(abs(a - b) for a, b in zip(day_bins, grid_bins)), 0.0, 1e-8)

    # ------------------------------------------------------------------
    print("--- Structural: no-arbitrage in the Q-world, delta theory in the real one ---")
    # Exact since TODO II-35: the ledger books every flow on the day it
    # happens, the account's cash earns r from the day it arrives, and a call's
    # upside surrendered carries its premium's weights over a finite window.
    # Before it the Q-world residual was 43bp at one year and 2.3bp at five,
    # which is why this check used to stop at five years at 3bp.
    for label, cfg, occ_world in (("Standard", STD, {"Q": occ_q, "P": occ_p}),
                                  ("Conservative", CON, {"Q": occ_cq, "P": occ_c})):
        for H in (1.0, 5.0, 10.0, 30.0):
            x = economics(cfg, "Q", occ_world["Q"], horizon=H)
            check(f"{label} @ {H:.0f}y: Q-world excess = -leak",
                  x["econ_excess"] + x["leak"] / x["mv_capital"], 0.0, 1e-6)
            x = economics(cfg, "P", occ_world["P"], horizon=H)
            inv, put = book_delta_life(cfg, "P", horizon=H)
            dbar = (x["I"] * inv + put) / x["mv_capital"]
            check(f"{label} @ {H:.0f}y: real-world excess = delta*(mu - r) - leak",
                  x["econ_excess"] - (dbar * (cfg.mu - cfg.r)
                                      - x["leak"] / x["mv_capital"]), 0.0, 1e-6)

    # ------------------------------------------------------------------
    print("--- Structural: the temporary components ---")
    # drafts/2026-12-08-model-temporary-components-plan.md, test 1: with both shares at
    # zero the variant's walk -- on (y, Z2) with the exact first period -- is the constant
    # model's, to floating point, in the walk and in the ledger.
    for label, cfg in (("Standard", STD), ("Conservative", CON)):
        zero = model.replace(cfg, temp="fitted", temp_fast=(0.0, 5.0), temp_slow=(0.0, 63.0))
        o0, o1 = occupation(cfg, "P"), occupation(zero, "P")
        for key in ("E[J]", "E[basis]", "E[exitcost]", "q(x0)"):
            check(f"{label}: temp at zero share, {key} (relative)", o1[key] / o0[key] - 1.0, 0.0, 1e-12)
        for H in (1.0, 30.0):
            check(f"{label} @ {H:.0f}y: temp at zero share, the excess",
                  economics(zero, "P", o1, horizon=H)["econ_excess"]
                  - economics(cfg, "P", o0, horizon=H)["econ_excess"], 0.0, 1e-12)
        # The book's delta, through each option's life: book_delta_life()'s census reaches
        # depth 8 and the walk's 4, which is all of the difference (exact at equal depth).
        inv0, put0 = book_delta_life(cfg, "P", horizon=30.0)
        inv1, put1 = model.temp_book_delta(zero, o1, horizon=30.0)
        check(f"{label} @ 30y: temp at zero share, the lots' life delta", inv1 - inv0, 0.0, 1e-5)
        check(f"{label} @ 30y: temp at zero share, the put's life delta", put1 - put0, 0.0, 1e-12)
    # Tests 2 and 3, the exact ones.  Under the pricing measure the components go with the
    # drift, so the variant there is the constant walk and nothing beats r.  In the real
    # world the stock's expected return moves with the components, and Black-Scholes's
    # identity holds with it inside the integral: every position earns
    # E[Delta_t S_t (mu_t - r)] (model.temp_delta_excess), computed from the components'
    # paths through each option's life, where the ledger reads only where each period
    # ends.  One grid suffices: the identity holds on each, so on their extrapolation.
    # Measured 2026-12-08 at about 1e-15; dropping a covariance, booking appreciation as
    # a log moment, or misstating one variance each moved it 6-80bp.
    for label, cfg in (("Standard", STD), ("Conservative", CON)):
        tmp = model.replace(cfg, temp="fitted")
        occ = occupation(tmp, "Q", h=0.01)
        for H in (1.0, 30.0):
            x = economics(tmp, "Q", occ, horizon=H)
            check(f"{label} @ {H:.0f}y: temp, pricing-drift excess = -leak",
                  x["econ_excess"] + x["leak"] / x["mv_capital"], 0.0, 1e-9)
        occ = occupation(tmp, "P", h=0.01)
        for H in (1.0, 5.0, 10.0, 30.0, None):
            x = economics(tmp, "P", occ, horizon=H)
            held, put = model.temp_delta_excess(tmp, occ, horizon=H)
            when = "stationary" if H is None else f"@ {H:.0f}y"
            check(f"{label} {when}: temp, excess = E[delta (mu_t - r)] - leak",
                  x["econ_excess"] - (held + put - x["leak"]) / x["mv_capital"], 0.0, 1e-9)
    # The capital boundary (model.temp_boundaries): the components' increments telescope,
    # so a surviving lot's capital grows at sP^2 - m a year in the long run, the permanent
    # variance in place of sigma^2.  Read off the walk itself, exits and all: a cohort's
    # E[e^x; held] over its hundredth year, where it grows and the walk settles within the
    # century: at mu = 7% both at sigma = 28% (measured 2026-12-08: +1.73% against +1.74%,
    # and the constant walk +3.31% against sigma^2 - m = +3.34%).  At 10% (2026-12-11) the
    # components settle at 34% (+1.67% against +1.70%) and the constant walk at 30% (+1.47%
    # against +1.50%); further out the constant walk is still a point short at a century.
    for temp, s in (("none", 0.30), ("fitted", 0.34)):
        hi = model.replace(STD, sigma=s, temp=temp)
        o = occupation(hi, "P", h=0.01, x_max=16.0, j_max=1300)
        b, w = o["basis"], 26
        late = log(b[-1] / b[-1 - w]) / (w * hi.tau_c)
        var = model.temp_boundaries(hi)["sp2"] if temp == "fitted" else hi.sigma ** 2
        what = "the components" if temp == "fitted" else "constant sigma"
        check(f"{what} @ sigma {s:.0%}: a cohort's capital grows at the long-run rate",
              late, var - (hi.mu - hi.delta), 0.0005)

    print("--- Section 06: a price that partly comes back ---")
    _check_temporary_process()
    print("--- Section 07: holding when part of a move comes back ---")
    _check_temporary_holding()
    print("--- Section 09: a second answer, falls that come back ---")
    _check_temporary_returns()
    print("--- Section 10: the boundaries in permanent variance ---")
    _check_temporary_boundaries()

    # ------------------------------------------------------------------
    # Section 11 is unwritten, so the working-capital closed forms sit with
    # the structural checks rather than under a section heading: what is
    # verified here is that the formulas agree with each other and with the
    # exponent the census already uses, not that some paragraph is right.
    print("--- Structural: the liquidation barrier and survival ---")
    # The defaults are the unconstrained operator, and that is II-3's
    # regression guard stated as a property rather than as a diff: shares paid
    # for in full, so no leverage is available, so nothing is ever sold out.
    check("default gamma_s is fully paid", STD.gamma_s, 1.0, 0.0)
    check("default leverage at the stopping rule u*", leverage(STD), 1.0, 0.0)
    check("an unlevered book is never liquidated", liquidation_prob(STD, "P"),
          0.0, 0.0)
    check("...nor over any finite horizon",
          liquidation_prob(STD, "P", horizon=30.0), 0.0, 0.0)
    # The barrier recovers the broker's own ceiling rather than assuming it:
    # at L = 1/gamma_s the position violates the requirement on day one.
    for gs in (0.50, 0.25, 0.15):
        check(f"f* = 1 at the broker's ceiling L = 1/{gs:g}",
              liquidation_barrier(1.0 / gs, gs), 1.0, 1e-12)
    check("f* = 0 for an unlevered book", liquidation_barrier(1.0, 0.25), 0.0, 0.0)

    # L_max over the gamma_s grid, on the unbounded horizon.  The hand figures
    # from the design discussion were 1.02 at eps = 1% and 1.14 at eps = 10%
    # for gamma_s = 0.25 at mu = 7%: the first was confirmed, the second was 1.13.
    check("survival exponent is the census exponent, not a new constant",
          crit_p["tail_exponent"], 2.75, 0.01)
    LMAX = [(1.00, 1.0000, 1.0000), (0.50, 1.1034, 1.2762),
            (0.25, 1.1635, 1.4807), (0.15, 1.1894, 1.5821)]
    print(f"      {'gamma_s':>8} {'ceiling':>8} {'L(eps=1%)':>10}"
          f" {'L(eps=10%)':>11} {'% of ceiling':>13}")
    for gs, l1, l10 in LMAX:
        Cg = Config(p_star=0.20, gamma_s=gs)
        got1, got10 = max_leverage(Cg, "P", 0.01), max_leverage(Cg, "P", 0.10)
        print(f"      {gs:>8.2f} {1 / gs:>8.2f} {got1:>10.4f} {got10:>11.4f}"
              f" {got10 * gs:>12.1%}")
        check(f"L_max at gamma_s = {gs:.2f}, eps = 1%", got1, l1, 0.0005)
        check(f"L_max at gamma_s = {gs:.2f}, eps = 10%", got10, l10, 0.0005)
        for eps, L in ((0.01, got1), (0.10, got10)):
            if L > 1.0:                     # gamma_s = 1 has nothing to invert
                check(f"round trip at gamma_s = {gs:.2f}: P at L_max = eps",
                      liquidation_prob(Cg, "P", L), eps, 1e-12)

    # What that leverage actually costs, and over what horizon.  The barrier
    # is far away -- an unbounded horizon is what makes a 10% risk of reaching
    # it -- so the finite-horizon form is the one an operator lives under.
    G = Config(p_star=0.20, gamma_s=0.25)
    L10 = max_leverage(G, "P", 0.10)
    f10 = liquidation_barrier(L10, G.gamma_s)
    check("barrier at the 10%-tolerance leverage", f10, 0.43288, 0.00005)
    check("...which is a drawdown of", 1 - f10, 0.56712, 0.00005)
    prev = -1.0
    for H, want, tol in [(5.0, 0.0168693, 1e-7), (10.0, 0.0466168, 1e-6),
                         (30.0, 0.0886782, 1e-6), (100.0, 0.0997790, 1e-6),
                         (1000.0, 0.1000000, 1e-6)]:
        got = liquidation_prob(G, "P", L10, horizon=H)
        check(f"P(liquidated by {H:.0f}y) at L = {L10:.4f}", got, want, tol)
        if got <= prev:
            FAILURES.append(f"first passage not monotone in the horizon at {H}y")
        prev = got
    # The unit test the two forms owe each other: the finite-horizon first
    # passage must collapse onto f*^theta as the horizon grows.
    nu_p, th_p = crit_p["nu"], crit_p["tail_exponent"]
    a10 = -log(f10)
    check("T -> infinity collapse of the finite-horizon first passage",
          first_passage_prob(a10, nu_p, STD.sigma, 1e6)
          / first_passage_prob(a10, nu_p, STD.sigma) - 1.0, 0.0, 1e-12)
    check("and that limit is f*^theta", f10 ** th_p, 0.10, 1e-9)
    # Section 07's first-passage time is the same formula read upwards, in two terms.
    check("the two terms of eq:touch-by add up to the first passage, drift reversed",
          sum(first_touch_terms(a10, nu_p, STD.sigma, 5.0))
          / first_passage_prob(a10, -nu_p, STD.sigma, 5.0) - 1.0, 0.0, 1e-12)

    # The Q-world matched pair.  At theta_Q = 0.25 the same book is priced as
    # one that gets sold out: the leverage carrying a 10% real-world risk
    # carries 81% under the pricing measure, alongside section 10's "the
    # market prices this stock as one whose inventory never clears".
    check("Q-world liquidation probability at the P-world's L_max",
          liquidation_prob(G, "Q", L10), 0.81113, 0.00005)
    check("Q-world liquidation probability at 30y",
          liquidation_prob(G, "Q", L10, horizon=30.0), 0.39883, 0.00005)
    check("Q-world L_max at eps = 10% is no leverage at all",
          max_leverage(G, "Q", 0.10), 1.0001, 0.0002)
    # The reflection term needs log N(z) in a tail where NormalDist.cdf is
    # exactly zero (below z = -8.3, erf having saturated), so the asymptotic
    # has to take over while the two still agree.  It does, at -7; the visible
    # disagreement further out is the CDF losing digits to cancellation, not
    # the series.  Getting this threshold wrong made short horizons raise.
    for z in (-3.0, -5.0, -6.9, -7.0):
        check(f"log N({z}) across the asymptotic crossover",
              model._log_ncdf(z) - log(N(z)), 0.0, 2e-5)
    # Out to a tenth of a year: at mu = 10% the 10% barrier is a 57% drawdown, and
    # a year's chance of reaching it is a few in a million rather than below 1e-12.
    for H in (1e-9, 1e-3, 0.1):
        p = first_passage_prob(a10, nu_p, STD.sigma, H)
        if not 0.0 <= p <= 1e-12:
            FAILURES.append(f"first passage at H = {H:g} is not a small probability")
    print(f"PASS  short horizons stay finite and tiny "
          f"(H = 1e-9 .. 0.1y at a = {a10:.3f})")

    # The cash policy enters as a displacement of nu, so the whole survival
    # block above is the g = 0 case: an operator who services the interest and
    # withdraws the rest.  The two policies that pin g exactly bracket it.
    D_ex, y_ex = 1.56, 0.772          # a saturated account's debit and income
    check("draw = None holds the debit flat", debit_growth(STD, D_ex, y_ex),
          0.0, 0.0)
    hold = Config(p_star=0.20, gamma_s=0.25, draw=y_ex - STD.r_b * D_ex)
    check("...and so does the draw that policy names",
          debit_growth(hold, D_ex, y_ex), 0.0, 1e-15)
    allout = Config(p_star=0.20, gamma_s=0.25, draw=y_ex)
    check("withdrawing income and accruing the interest gives g = r_b",
          debit_growth(allout, D_ex, y_ex), STD.r, 1e-15)
    check("survival exponent at g = 0 is the census exponent",
          2 * model._drift(STD, "P", 0.0)[0] / STD.sigma**2, th_p, 1e-12)
    # nu - g <= 0 is the third boundary: the debt outgrows the price's median.
    # At mu = 7% the operator who withdraws all income and accrues the interest,
    # g = r_b, was past it (nu 2.5% against 5%); at 10% nu clears r_b by half a
    # point, so the boundary is exercised a point past nu instead.
    check("the drift the debit-to-value ratio sees, at g = r_b",
          model._drift(STD, "P", STD.r_b)[0], 0.005, 1e-12)
    g_out = nu_p + 0.01
    check("liquidation is certain once the debt outgrows the price",
          liquidation_prob(G, "P", L10, g=g_out), 1.0, 0.0)
    check("...and no leverage survives it", max_leverage(G, "P", 0.10, g=g_out),
          1.0, 0.0)
    check("the boundary sits at g = nu", nu_p, 0.055, 1e-12)
    # And it is independent of the other two, which is what earns it a place
    # beside them in section 10 rather than a footnote: past g = nu the account
    # fails on a stock whose own two criteria are untouched by the financing.
    c_g = criteria(STD, "P", g=g_out)
    if not (c_g["count_ok"] and c_g["capital_ok"] and not c_g["account_ok"]):
        FAILURES.append("the account criterion is not independent of the other two")
    print("PASS  the account criterion fails where both of the stock's hold")
    # A deposit runs it the other way: g < 0 buys leverage back.
    if not (liquidation_prob(G, "P", L10, g=-0.01)
            < liquidation_prob(G, "P", L10)
            < liquidation_prob(G, "P", L10, g=0.01)):
        FAILURES.append("liquidation probability is not monotone in g")
    print(f"PASS  deposits lower and withdrawals raise the risk "
          f"({liquidation_prob(G,'P',L10,g=-0.01):.4f} < "
          f"{liquidation_prob(G,'P',L10):.4f} < "
          f"{liquidation_prob(G,'P',L10,g=0.01):.4f} at g = -1%, 0, +1%)")

    # ------------------------------------------------------------------
    print("--- Structural: capacity, saturation and the sustainable draw ---")
    G25 = Config(p_star=0.20, gamma_s=0.25)
    I_inf, lam = f["I"], f["lambda"]
    # Section 11's account is the model's own thirty-year capital at market value, as
    # section 09 quotes it -- 11.59 until the near grid was extrapolated (TODO II-32),
    # 11.52 until the running example's mu went to 10% (TODO II-44).
    A30 = 8.23
    check("section 11's account is section 09's thirty-year capital",
          model.economics(STD, "P", model.occupation(STD, "P"), horizon=30.0)["mv_capital"],
          A30, 0.005)
    L_max = max_leverage(G25, "P", 0.10)
    A_star = I_inf / L_max
    check("A*, the equity a wheel needs at portfolio margin (eps = 10%)",
          A_star, 6.81, 0.02)
    check("...unlevered, which is just E[I(inf)]",
          I_inf / max_leverage(STD, "P", 0.10), 10.08, 0.02)
    check("...and at the most aggressive margin available",
          I_inf / max_leverage(Config(p_star=0.20, gamma_s=0.15), "P", 0.10),
          6.37, 0.02)
    # At mu = 7% section 11's account, A30, was 0.6 of A*, so the stopping rule bound
    # on it; at 10% A30 exceeds A* and never fills.  The mechanism checks below that
    # need a binding account take one at the same 0.6 of A*.
    A_bind = 0.6 * A_star
    check("the stopping rule implementing a 10% tolerance",
          survival_utilization(G25, "P", 0.10), 0.25 * L_max, 1e-15)
    # Most of the eventual risk arrives within a career, so a career's tolerance buys
    # little: the leverage carrying 10% over thirty years, against 1.4807 for ever.
    lo_L, hi_L = 1.0, 1.0 / G25.gamma_s
    for _ in range(80):
        mid_L = 0.5 * (lo_L + hi_L)
        if liquidation_prob(G25, "P", L=mid_L, horizon=30.0) < 0.10:
            lo_L = mid_L
        else:
            hi_L = mid_L
    check("sec11: 10% over thirty years permits 1.51 times", lo_L, 1.51, 0.005)

    # The transient inverse.  Both entry points must agree exactly, since a
    # capacity of frac*E[I(inf)] lots IS a fraction frac of the stationary
    # inventory -- the two differ only in what units the caller thinks in.
    check("time_to_inventory and time_to_fraction are one map",
          time_to_inventory(STD, far_p, lam, 0.9 * I_inf)
          - time_to_fraction(STD, far_p, 0.9), 0.0, 1e-9)
    # Interpolating inside the call period: the answer must land in the period
    # the staircase named, and strictly below it (the staircase rounds up).
    worst, prev_t = 0.0, -1.0
    for cap in (c * I_inf for c in (0.046, 0.23, 0.52, 0.60, 0.78, 0.985)):
        t = time_to_inventory(STD, far_p, lam, cap)
        # what the map returned before interpolation: the right-hand end of
        # whichever call period the target fell in.
        acc, step = 0.0, float("inf")
        for j, S in enumerate(far_p["surv"]):
            acc += S
            if acc >= cap / (lam * STD.tau_c):
                step = (j + 1) * STD.tau_c
                break
        if not t <= step:
            FAILURES.append(f"interpolated T_sat above its own period at {cap}")
        if t <= prev_t:
            FAILURES.append(f"T_sat is not increasing in capacity at {cap}")
        prev_t, worst = t, max(worst, step - t)
    print(f"PASS  interpolation stays inside its call period "
          f"(worst {worst * 365:.1f} days of {STD.tau_c * 365:.0f})")
    check("...and it barely moves the 90%-of-stationary figure", t90, 19.0, 0.1)

    # Throughput retention is A/A* exactly, and the stopping rule binds --
    # realized leverage IS L_max -- everywhere below A*.  Above it the account
    # never fills, so capacity stops mattering and leverage falls away.
    for frac in (0.05, 0.30, 0.60, 0.99):
        s = saturation(G25, "P", far_p, 0.10, equity=frac * A_star, econ=f)
        if abs(s["throughput"] - frac) > 1e-12 or abs(s["L"] - L_max) > 1e-12:
            FAILURES.append(f"throughput/leverage off at A = {frac}*A*")
    print("PASS  below A*: throughput = A/A* and realized leverage = L_max")
    sat_star = saturation(G25, "P", far_p, 0.10, equity=A_star, econ=f)
    check("at A* the account fills exactly, and never saturates",
          sat_star["throughput"], 1.0, 1e-12)
    if sat_star["T_sat"] != float("inf"):
        FAILURES.append("T_sat is finite at A*")
    check("just below A* it does saturate, but only after decades",
          saturation(G25, "P", far_p, 0.10, equity=0.99 * A_star,
                     econ=f)["T_sat"], 56.2, 1.0)

    # The unconstrained limit, which is II-3's regression guard carried into
    # the capacity block: unlimited equity never blocks, never borrows, and
    # earns exactly the risk-free rate on the equity it is not using.
    inf_sat = saturation(STD, "P", far_p, 0.10, equity=float("inf"), econ=f)
    check("unlimited equity: full throughput", inf_sat["throughput"], 1.0, 0.0)
    check("...no debit", inf_sat["debit"], 0.0, 0.0)
    check("...and excess return on equity of zero (it all sits in cash)",
          inf_sat["roe_excess"], 0.0, 0.0)
    if inf_sat["T_sat"] != float("inf"):
        FAILURES.append("an account of unlimited equity saturates")
    full = saturation(STD, "P", far_p, 0.10, equity=10.0, econ=f)
    check("fully paid shares (the default gamma_s): capacity is the equity",
          full["capacity"], 10.0, 1e-12)
    check("...and A* is the stationary inventory itself", full["A*"], I_inf, 1e-12)

    # The gap between this block's shares-only excess and economics()'s Track B
    # excess is exactly the put collateral, deliberately excluded from capacity,
    # from the barrier and from the financing ledger alike.  economics() credits
    # it r and charges it r, so what is left of it is the denominator.
    shares_pnl = f["econ_pnl"] - f["collateral_interest"] - STD.r * I_inf
    check("the excluded put collateral, as a formula",
          full["econ_excess_shares"] - f["econ_excess"],
          shares_pnl * (f["mv_capital"] - I_inf) / (I_inf * f["mv_capital"]),
          1e-15)

    # The draw.  g_max inverts the same equation as L_max, in the other
    # variable, so at L = L_max(eps) it must return exactly the policy that
    # equation was solved under: g = 0, the operator who services the interest
    # and withdraws the rest.  That is a tautology and it is the point -- the
    # draw axis has no slack wherever the stopping rule binds.
    check("g_max at the survivable leverage is the interest-servicing policy",
          max_debit_growth(G25, "P", L_max, 0.10), 0.0, 1e-15)
    for L in (1.05, 1.1349, 1.25, 1.5, 2.0):
        gm = max_debit_growth(G25, "P", L, 0.10)
        if abs(liquidation_prob(G25, "P", L, g=gm) - 0.10) > 1e-12:
            FAILURES.append(f"g_max round trip fails at L = {L}")
        D, y = (L - 1.0) * A30, 0.6095
        draw = max_sustainable_draw(G25, "P", L, 0.10, y, D)
        if abs(debit_growth(Config(p_star=0.20, gamma_s=0.25, draw=draw),
                            D, y) - gm) > 1e-12:
            FAILURES.append(f"draw does not deliver g_max at L = {L}")
    print("PASS  g_max round-trips through the barrier, and the draw delivers it")
    check("an unlevered book may withdraw its income and no more",
          max_sustainable_draw(G25, "P", 1.0, 0.10, 0.6095, 0.0), 0.6095, 0.0)
    # -inf will not go through check(), which subtracts: inf - inf is nan.
    if max_debit_growth(G25, "P", 4.0, 0.10) != float("-inf"):
        FAILURES.append("some draw is sustainable at the broker's ceiling")
    print("PASS  nothing whatever is sustainable at the broker's ceiling "
          "(f* = 1, so g_max = -inf)")
    # The draw at the leverage an untended account drifts to: it is negative,
    # which is a demand for deposits rather than a permission to withdraw, and
    # it happens at a leverage whose reported return on equity is HIGHER.  On an
    # account the stopping rule binds on: A30 did at mu = 7% (-0.268 a year, and
    # -0.244 at A = 11.59 before II-32), but at 10% it drifts only to 1.22, short
    # of the survivable 1.48, so A_bind stands in.
    L_reach = I_inf / A_bind
    drift = saturation(G25, "P", far_p, 0.10, equity=A_bind,
                       L_max=L_reach, econ=f)
    check("...where the sustainable draw is a deposit, per year",
          drift["draw"], -0.402, 0.001)
    check("...while its excess return on equity reads higher, not lower",
          drift["roe_excess"], 0.1065, 0.0005)
    # Where the ladder turns negative, and the largest account that settles past it:
    # "a little past twice the equity", "only an account below about 4.6 share prices".
    lo_L, hi_L = L_max, 1.0 / G25.gamma_s - 1e-6
    for _ in range(80):
        mid_L = 0.5 * (lo_L + hi_L)
        if saturation(G25, "P", far_p, 0.10, equity=I_inf / mid_L * (1 - 1e-9),
                      L_max=mid_L, econ=f)["draw"] > 0:
            lo_L = mid_L
        else:
            hi_L = mid_L
    check("sec11: the draw crosses zero a little past twice the equity", lo_L, 2.19, 0.005)
    check("...which an account settles at below 4.6 share prices", I_inf / lo_L, 4.6, 0.05)

    # II-14's constrained no-arbitrage identity, in its analytic half.  Under
    # the pricing measure a blocked, levered wheel must still earn r on equity
    # up to the withholding leak, at every gamma_s and every account size:
    # blocking arrivals creates no arbitrage.  Uniform thinning makes the RATE
    # invariant, so the A-independence below is structural rather than
    # evidential -- what is evidential is the LEVEL, which no part of the
    # capacity block was fitted to.
    ee_q = saturation(STD, "Q", far_q, 0.10, equity=10.0,
                      econ=g)["econ_excess_shares"]
    for gs in (1.00, 0.50, 0.25, 0.15):
        Cg = Config(p_star=0.20, gamma_s=gs)
        for A in (1.0, 10.0, 50.0, 200.0):
            s = saturation(Cg, "Q", far_q, 0.10, equity=A, econ=g)
            if s["L"] > 0 and abs(s["roe_excess"] / s["L"] - ee_q) > 1e-12:
                FAILURES.append(f"Q-world RoE not r + ee*L at gamma_s={gs}, A={A}")
    print("PASS  Q-world return on equity is r + ee*L at every gamma_s and A")
    check("Q-world: a blocked levered wheel earns r less the withholding leak",
          ee_q + STD.delta * STD.withhold
          - STD.r * G25.gamma_p * strike(STD, "Q") / g["I"], 0.0, 0.003)

    # ------------------------------------------------------------------
    # The sensitivity sweep (II-7).  Section 11 is unwritten, so what is
    # pinned here is structural: the one exact identity the sweep contains,
    # the tail converger it needs, and the boundary guard that keeps it from
    # trying to resolve a cell that has no answer.
    print("--- Structural: the sensitivity sweep ---")

    # A* along the CADENCE is an identity, not a measurement: selling puts
    # half as often halves lambda and touches neither the walk nor E[W], so
    # A* halves exactly.  It is checked off the running example's own solve,
    # because reusing far_p for a different cadence is exactly the claim.
    A_star_T = {}
    for weeks in (1, 2, 4):
        CT = Config(p_star=0.20, gamma_s=0.25, cadence=weeks / 52)
        eT = economics(CT, "P", far_p)
        A_star_T[weeks] = saturation(CT, "P", far_p, 0.10, equity=1.0,
                                     econ=eT)["A*"]
        if abs(eT["E[T]"] - f["E[T]"]) > 1e-12:
            FAILURES.append(f"cadence moved E[W] at T = {weeks} weeks")
    for weeks in (2, 4):
        if abs(A_star_T[weeks] * weeks - A_star_T[1]) > 1e-9:
            FAILURES.append(f"A* is not exactly 1/T at T = {weeks} weeks")
    print(f"PASS  A* goes exactly as 1/T along the cadence "
          f"({A_star_T[1]:.2f} / {A_star_T[2]:.2f} / {A_star_T[4]:.2f} lots "
          f"at 1 / 2 / 4 weeks), and E[W] does not move")

    # The article's own stationary figures must not move when the period cap
    # is raised -- the sweep's converger exists for cells far from here, and
    # this says the running example was never one of them.
    check("doubling the period cap leaves the running example's E[J] alone",
          stationary(STD, "P", j_max=16000)["E[J]"] / far_p["E[J]"], 1.0, 1e-4)

    # Both sides of the converger's own verdict, on cheap cells.  A walk that
    # dies inside the cap is converged and never doubles; a cap set far too
    # low is a truncation and must be reported as one rather than averaged in.
    lo_vol = stationary_converged(Config(p_star=0.20, sigma=0.15), "P")
    if not lo_vol["tail_ok"] or lo_vol["tail_gap"] is not None:
        FAILURES.append("the converger doubled a walk that had already died")
    # The cap is set well inside the walk's settling time, sigma^2/nu^2 = 13 years
    # (170 periods) at mu = 10%; at 7%, 64 years, a cap of 1000-2000 did the same.
    cut = stationary_converged(STD, "P", j_max=200, j_cap=400)
    # Its E[J] then comes from Wald's identity, which a cap does not cut short.
    check("a walk cut off after 400 periods still has the whole mean, by Wald",
          cut["E[J]"] / far_p["E[J]"], 1.0, 5e-3)
    print(f"PASS  the tail converger leaves a walk that has died alone "
          f"(sigma=15% dies in {lo_vol['steps']} periods)")

    # The boundary guard.  sigma = 30% at mu = 7% was nu = 0 exactly, which
    # floating point delivered as 7e-18: theta*x_max > 8 then asks for a grid
    # of 4e18 cells.  The cell must be refused, not attempted.  At mu = 10% the
    # boundary is sqrt(0.15), and the float just below it delivers nu = +3e-17.
    s_zero = 0.38729833462074165
    edge = model._sweep_cell(Config(sigma=s_zero), "P", A_star, 0.25, 0.10)
    if edge["resolved"] or not edge["count_ok"]:
        FAILURES.append("the nu = 0 cell was not refused as unresolvable")
    print(f"PASS  the sweep refuses the boundary cell rather than resolving it "
          f"(sigma = {s_zero:.4%}: nu = {edge['nu']:.1e} > 0 by rounding alone)")

    # One pinned cell, at the cheap end of the sweep: a quieter stock needs
    # less than half the equity, and survivable leverage -- which is 1.48 at
    # the running example (1.13 at mu = 7%) -- buys half again as much discount.
    quiet = model._sweep_cell(Config(sigma=0.15), "P", A_star, 0.25, 0.10)
    check("A* at sigma = 15%", quiet["A*"], 3.31, 0.02)
    check("...E[W] there", quiet["E[W]"], 0.64, 0.005)
    check("...where survivable leverage is much higher", quiet["L_max"],
          1.9983, 0.001)
    check("...and the equity discount leverage buys, against 32% at sigma=20%",
          1 - 1 / quiet["L_max"], 0.500, 0.002)

    # ------------------------------------------------------------------
    # Section 11's own numbers.  The blocks above check that the working-capital
    # formulas agree with each other; this one checks that the PROSE quotes them
    # correctly, which is a different failure mode and the one an article has.
    #
    # What is deliberately absent: every simulated figure section 11 quotes --
    # the ratchet's 20.9% against 6.4%, the four cash policies, the census
    # depths, the thinning table, realized leverage of 0.88 -- comes from
    # `wheel_sim.py --scenario constrained --paths 16000`, which costs minutes
    # rather than seconds.  The small seeded run below pins the same machinery
    # at a configuration this file can afford; the section's figures are the
    # scenario's and are cited as such in the text.
    print("--- Section 11: the constrained wheel ---")

    # Three of this section's tables are now `examples/account_capacity.py`'s
    # cases and are not repeated here: the A* table down gamma_s (with the
    # income overstatement 1/(gamma_s*L_max) as its `permission_gap` column),
    # the throughput-and-T_sat frontier down account size, and the Q-world
    # A* of 93.65.  Section 08 quotes three of the T_sat figures too, and they
    # are those same cases -- one check, cited from two sections.
    #
    # The draw ladder, on an account the stopping rule binds on (A_bind, above).
    # Every column of section 11's own ladder is a case in `examples/account_cash.py`;
    # what is left here is the SHAPE the section claims, which no single case can
    # assert -- the two bottom rows of the table part company past the survivable
    # leverage.  The rungs: none, L_max at 1% and at 10%, two past it, and the
    # leverage at which the account's capacity meets the whole stationary book.
    L1 = max_leverage(G25, "P", 0.01)
    LADDER = (1.0, round(L1, 4), round(L_max, 4), round(L_max + 0.12, 4),
              round(L_max + 0.4, 4), round(I_inf / A_bind, 4))
    # At mu = 7% the draw was flat to within 2bp from L = 1 to L_max, and the claim
    # was flatness.  At 10% it rises to L_max -- 7.5% of equity unlevered, 8.7% there
    # -- because the barrier, a 57% drawdown away, tolerates a debit growing nearly
    # as fast as the interest on it.  What holds at both, and is checked here, is
    # that the draw peaks at the survivable leverage and collapses through zero past
    # it, while the reported return rises the whole way.
    prev_roe = -1.0
    draws = []
    for L in LADDER:
        s = saturation(G25, "P", far_p, 0.10, equity=A_bind, L_max=L, econ=f)
        if s["roe_excess"] <= prev_roe:
            FAILURES.append(f"RoE does not rise with leverage at L = {L}")
        prev_roe = s["roe_excess"]
        draws.append(s["draw"] / A_bind)
    if not all(a < b for a, b in zip(draws[:3], draws[1:3])):
        FAILURES.append("the draw does not rise to the survivable leverage")
    steep = draws[2:]
    if not all(b < a for a, b in zip(steep, steep[1:])) or steep[-1] >= 0:
        FAILURES.append("the draw does not collapse through zero past L_max")
    print("PASS  up the leverage ladder the reported return rises the whole "
          "way while the cash that may be drawn peaks at L_max, then falls through zero")

    # ...and it is flat along the OTHER axis, which is the tautology that makes
    # the frontier's A column constant: g_max solves the equation L_max was
    # solved from, so wherever the stopping rule binds it returns g = 0.
    for frac in (0.05, 0.26, 0.6, 0.99):
        s = saturation(G25, "P", far_p, 0.10, equity=frac * A_star, econ=f)
        check(f"draw is a flat 8.68% of equity at A = {frac:g} A*",
              s["draw"] / (frac * A_star), 0.0868, 0.0002)

    # Two quantities both called sustainable, a factor of five apart.  The draw
    # that keeps the account stationary in SHARES is derived, not tuned.
    # 2.05% since TODO II-35 credited the account's cash; 1.73% at mu = 10%.
    check("the draw that holds the account's size, r + excess - m",
          STD.r + f["econ_excess"] - (STD.mu - STD.delta), 0.0173, 0.0005)
    # Section 09's leverage subsection reads section 11's account, the thirty-year
    # capital (plan question 2, A): the draw unlevered and at survivable leverage, the
    # excess section 11 levers, and the most leverage that account ever carries.
    for L, want in ((1.0, 0.0748), (L_max, 0.0853)):
        check(f"sec09: the draw on the thirty-year account at L = {L:.4f}",
              saturation(G25, "P", far_p, 0.10, equity=A30, L_max=L, econ=f)["draw"] / A30,
              want, 0.00005)
    check("sec09: section 11 levers the stationary shares-only excess, 4.32%",
          full["econ_excess_shares"], 0.0432, 0.00005)
    check("sec09: the thirty-year account carries 1.22 times its equity at most",
          I_inf / A30, 1.22, 0.005)

    if not I_inf / A30 < 1.0 / G25.gamma_s:
        FAILURES.append("the strategy's own demand exceeds the broker's ceiling")

    # The capacity derivative, as an identity rather than an example: capacity
    # in lots is I/gamma_s + C/(gamma_s*S), so it rises as the price falls for a
    # net creditor and falls for a net debtor -- and it meets the book exactly
    # at the maintenance requirement, which is what a margin call is.
    for I_lots, C, S in ((10.0, 3.0, 1.0), (10.0, -3.0, 1.0), (10.0, 0.0, 1.0)):
        for S_new in (0.7, 1.0, 1.4):
            cap_direct = (C + I_lots * S_new) / (0.25 * S_new)
            cap_formula = I_lots / 0.25 + C / (0.25 * S_new)
            if abs(cap_direct - cap_formula) > 1e-12:
                FAILURES.append("the capacity decomposition does not hold")
        rising = ((C + I_lots * 0.7) / (0.25 * 0.7)
                  > (C + I_lots * 1.4) / (0.25 * 1.4))
        if rising != (C > 0):
            FAILURES.append(f"capacity moves the wrong way with the price at C={C}")
    # The margin call is capacity falling to meet the book: I_max = I exactly
    # when equity = gamma_s*I*S.  Solve for the price and it is the barrier.
    I_lots, D = 10.0, 3.0
    S_call = D / (I_lots * (1 - 0.25))
    check("capacity meets the book exactly at the liquidation barrier",
          S_call, liquidation_barrier(I_lots / (I_lots - D), 0.25), 1e-12)
    print("PASS  capacity in lots rises with a falling price for a net creditor "
          "and falls to meet the book for a net debtor")

    # Section 11's sweep figures.  The structural block pinned the cheap cell;
    # these are the ones the prose quotes, including the expensive one that
    # carries the whole "A* is a function of the stock" argument.  Six cells,
    # each its own stationary solve, so they go out together rather than one
    # after another -- serially they are half this script's runtime.
    # Every cell is sized against the running example's own A*, as an account the
    # running example fills exactly.  At mu = 7% sigma = 25% lay past the capital
    # boundary (21.2%); at 10% that boundary is 27.4%, and the cell past it that the
    # boundary check needs is sigma = 30%.
    s_edge = sqrt(STD.mu - STD.delta)
    loud, lo, hi, mu07, mu13, dead, edge, past = pmap(
        model._sweep_job,
        [(Config(sigma=0.25), "P", A_star, 0.25, 0.10),
         (Config(sigma=0.195), "P", A_star, 0.25, 0.10),
         (Config(sigma=0.205), "P", A_star, 0.25, 0.10),
         (Config(mu=0.07), "P", A_star, 0.25, 0.10),
         (Config(mu=0.13), "P", A_star, 0.25, 0.10),
         (Config(mu=0.04), "P", A_star, 0.25, 0.10),
         (Config(sigma=s_edge), "P", A_star, 0.25, 0.10),
         (Config(sigma=0.30), "P", A_star, 0.25, 0.10)])
    check("A* at sigma = 25%", loud["A*"], 13.41, 0.05)
    check("...E[W] there", loud["E[W]"], 1.51, 0.02)
    check("...what an account sized for the running example retains",
          loud["throughput"], 0.508, 0.003)
    check("...and how long it takes to find out", loud["T_sat"], 5.98, 0.3)
    check("...where survivable leverage has fallen to",
          1 - 1 / loud["L_max"], 0.145, 0.001)
    check("the ratio in equity required between a 20-vol and a 25-vol stock",
          loud["A*"] / A_star, 1.97, 0.05)
    # The elasticity is LOCAL, and the local value is not the secant out to
    # sigma = 25% (3.04), which is what makes the sensitivity worse as
    # volatility rises rather than constant.  Both are quoted, so both are here.
    check("d ln A* / d ln sigma at the running example",
          log(hi["A*"] / lo["A*"]) / log(0.205 / 0.195), 2.78, 0.05)
    check("...against the secant out to sigma = 25%",
          log(loud["A*"] / A_star) / log(0.25 / 0.20), 3.04, 0.05)
    for cell, mu, want in ((mu07, 0.07, 19.23), (mu13, 0.13, 3.74)):
        check(f"A* at mu = {mu:.0%}", cell["A*"], want, 0.02)
    if dead["count_ok"]:
        FAILURES.append("mu = 4% should have no stationary anything")
    print("PASS  at mu = 4% there is no A* at all (nu <= 0: lots never return)")

    # Section 10's reinterpretation of the capital boundary (II-12), which is a
    # figure about section 10 read off section 11's machinery, so it rides along
    # with the sweep batch rather than under the stability heading.  The point
    # of the cell is that theta = 1 is NOT a cliff for an account with a
    # balance: what diverges past the capital boundary is the equity demanded,
    # and the collapse to zero throughput belongs to the COUNT boundary.
    if abs(edge["theta"] - 1.0) > 0.005:
        FAILURES.append(f"sigma = {s_edge:.1%} is not the capital boundary")
    check(f"A* on the capital boundary itself (sigma = {s_edge:.1%})",
          edge["A*"], 18.46, 0.05)
    check("...what an account sized for the running example still runs there",
          edge["throughput"], 0.369, 0.005)
    check("sec10: A* at sigma = 30%, past the capital boundary", past["A*"], 26.58, 0.05)
    check("sec11: E[W] at sigma = 30%", past["E[W]"], 2.62, 0.005)
    check("...where the account sized for the running example runs a quarter of the wheel",
          past["throughput"], 0.256, 0.005)
    check("...and four times the running example's equity", past["A*"] / A_star, 3.9, 0.05)
    if not (edge["throughput"] > past["throughput"] > 0.0):
        FAILURES.append("throughput does not decay across the capital boundary")

    # ------------------------------------------------------------------
    # II-14's last requirement, and the only check in this file with teeth on
    # the working-capital block: everything above is closed forms agreeing
    # with each other, and uniform thinning makes most of that agreement
    # structural.  Here blocking is real, the debit is a jump process, the
    # barrier moves, and nothing was fitted.  It is a Monte Carlo, so it is
    # small, seeded, and reported with the standard error its own paths carry;
    # the full-size run is `wheel_sim.py --scenario constrained`.
    print("--- Structural: the constrained simulator against the closed forms ---")
    import wheel_sim as W
    GS, LEV, EQ, YEARS, NP = 0.25, 2.0, 2.5, 30.0, 384
    # The account is levered well past survivable on purpose: at L = 2 the
    # barrier is a 33% drawdown and the machinery is exercised against a
    # probability of order a half.  (At mu = 7% the survivable 1.13x put it an
    # 84% drawdown away, at a few parts in a thousand; at 10% the survivable
    # 1.48x is a 57% drawdown.)  Its equity is a quarter of the stationary
    # book, so that the capacity LEV*EQ is half of it, as 10 lots was of 21.8
    # at mu = 7%.
    w_stat = STD.r + f["econ_excess"] - (STD.mu - STD.delta)
    P_con = W.Params(delta=0.025, years=YEARS, paths=NP, seed=20260729,
                     gamma_s=GS, equity=EQ, u_star=GS * LEV,
                     draw="stationary", draw_frac=w_stat)
    P_free = W.Params(delta=0.025, years=YEARS, paths=NP // 2, seed=20260729)
    j_con, j_free = W.batch_jobs(P_con), W.batch_jobs(P_free)
    out = pmap(W._batch, j_con + j_free)
    con = W.merge_all(out[:len(j_con)])
    free = W.merge_all(out[len(j_con):])

    # The unconstrained limit, in the simulator this time: unlimited equity
    # refuses nothing, borrows nothing and cannot be sold out.  II-3's
    # regression guard, carried into the machinery that can actually break it.
    check("unlimited equity refuses no put", free.blocked, 0, 0)
    check("...and never reaches a barrier", len(free.t_liq), 0, 0)

    # The split beta on the simulator's own paths: each lot over one call
    # period, premium included, against model.split_beta's census integral --
    # machinery that shares nothing with it.  It is also the constant-sigma
    # reference that `--scenario stochvol`'s changing-volatility runs are read
    # against.  192 paths carry about 0.008 of standard error on the up side.
    up_s, dn_s, _ = free.betas()
    up_m, dn_m = model.split_beta(STD, "P", horizon=YEARS)
    check("simulated up-beta against model.split_beta", up_s, up_m, 0.025)
    check("...and the down-beta", dn_s, dn_m, 0.002)
    # Changing volatility off is inert: sv_eta = 0 keeps no state and draws
    # nothing, so setting its other knobs changes no path.
    a_off = W.simulate(W.Params(delta=0.025, years=5.0, paths=3, seed=7))
    a_knobs = W.simulate(W.Params(delta=0.025, years=5.0, paths=3, seed=7,
                                  sv_rho=-0.9, sv_half_life=0.5))
    check("constant volatility untouched by the changing-volatility code",
          (a_off.lot_time, a_off.beta) == (a_knobs.lot_time, a_knobs.beta), True, 0)

    # T_sat.  model.py reads it off the UNCONSTRAINED transient curve, so the
    # simulator's matching object is the unlimited run's mean inventory
    # reaching the same capacity -- not the constrained account, which starts
    # refusing puts well before its mean gets there.
    cap = LEV * EQ
    check("T_sat: unlimited equity reaching capacity, years",
          W._time_to_mean_inventory(free, P_free.cadence, cap),
          time_to_inventory(STD, far_p, lam, cap), 1.0)

    # The barrier itself.  `frozen` holds the book as it stood at the first
    # refused put and lets the price alone move it, which is exactly what
    # liquidation_prob computes -- so this compares a closed form against the
    # same statement measured, through a ledger and a Brownian-bridge crossing
    # test that share none of its machinery.
    nu_sim = crit_p["nu"]
    rows = W.survival_rows(con, nu_sim, STD.sigma, (5.0, 10.0, 20.0))
    print(f"      {'H':>4} {'paths':>6} {'closed':>8} {'frozen':>8} {'operating':>9}"
          f" {'operating-frozen':>16} {'frozen-closed':>16}")
    for H, n, cl, st, dy, co, er in rows:
        print(f"      {H:>3.0f}y {n:>6} {cl[0]:>8.4f} {st[0]:>8.4f} {dy[0]:>9.4f}"
              f" {co[0]:>+8.4f} +-{co[1]:.4f} {er[0]:>+11.4f} +-{er[1]:.4f}")
        if abs(er[0]) > 3 * er[1] + 1e-12:
            FAILURES.append(f"frozen barrier disagrees with the closed form at {H}y")
    print("PASS  the frozen barrier matches liquidation_prob within 3 s.e. "
          "at every horizon")

    # And the answer the item exists to produce: the operating book is sold out
    # MORE often than the frozen barrier says, and by a margin that grows with
    # the horizon.  A frozen book de-levers as the price rises; an operator
    # running a utilization rule buys instead, so the leverage that the closed
    # form lets decay is held at the stopping rule indefinitely.  Pinned,
    # because it is a result rather than an identity.
    # Re-pinned after TODO II-35: these runs draw r + excess - m, which the
    # credited cash moved from 2.00% to 2.05%, and a different draw re-samples
    # which puts are refused on every path.  The 20-year correction moved from
    # 0.210 to 0.159, two standard errors; the 5- and 10-year ones stayed in
    # tolerance (0.037 and 0.064 against 0.042 and 0.085).  Re-pinned 2026-12-11 at
    # mu = 10% (TODO II-44), on an account of 2.5 rather than 5: the closed form's
    # 20-year risk at L = 2 fell from 0.431 to 0.211, the operating book's from 0.62
    # to 0.60, so the correction more than doubled, 0.159 to 0.365.
    for (H, _, _, _, _, co, _), want in zip(rows, (0.0469, 0.1484, 0.3646)):
        check(f"the wheel's own correction to survival at {H:.0f}y", co[0],
              want, 0.03)
        if co[0] <= 0:
            FAILURES.append(f"the correction is not adverse at {H}y")
    check("operating-book liquidation by 20y at L = 2", rows[2][4][0], 0.6042,
          0.05)
    check("...against the closed form's", rows[2][2][0], 0.2105, 0.001)
    # The mechanism is a ratchet: a price rise lets the operator sell more
    # puts, so the debit grows with the book and the account never de-levers
    # the way a frozen one does, while a price fall blocks and leaves it where
    # it is.  It is visible as the drift of ln(M/D), which the closed form
    # takes to be nu - g -- but it is only MEASURABLE where most paths
    # survive, so the figure quoted for it is the prudent configuration's in
    # `--scenario constrained`, not this run's.  Here the survivors are the
    # price-up paths by construction.
    #
    # Uniform thinning is NOT checked here either.  At L = 2 most paths are
    # liquidated inside the run, so every steady-state figure is conditioned
    # on the price having risen, and a census read off it would be a
    # survivorship artifact.  That measurement belongs to the prudent
    # configuration, and it is `wheel_sim.py --scenario constrained`'s.

    # ------------------------------------------------------------------
    if args.full:
        print("--- Stationary figures, Richardson-extrapolated (slow) ---")
        check("stationary E[T] (Standard, P), years", f["E[T]"], 0.97, 0.03)
        check("Siegmund closed form for E[T]", f["E[T]_siegmund"], 0.87, 0.03)
        check("stationary E[I] (Standard, P)", f["I"], 10.08, 0.30)
        check("years to reach 90% of stationary E[I]", t90, 19.0, 1.0)
        # At nu = 0.5% the walk meets its period cap, and E[J] comes from Wald.
        check("stationary E[T] (Standard, Q), years", g["E[T]"], 10.37, 0.05)
        check("stationary E[I] (Standard, Q)", g["I"], 107.9, 0.5)

    # ------------------------------------------------------------------
    # The moving volatility (drafts/2026-11-22-model-moving-volatility-plan.md):
    # the lattice walk behind Config.vol.  Its lattices take ten to twenty-five
    # minutes each to build, so this reads them from the cache and says so when
    # one is missing (python code/lattice.py builds the running example's) rather
    # than building it here; the walks themselves are cached once run.
    print("--- Section 06: the volatility that moves ---")
    _check_volatility_process()
    print("--- Structural: the moving volatility's lattice ---")
    _check_moving_volatility()
    print("--- Section 06: the gap at assignment ---")
    _check_gaps()
    print("--- Section 06: exit and premium in three volatility states ---")
    _check_depth_states()
    print("--- Section 06: the smile of the second model ---")
    _check_smile()
    print("--- Section 07: the holding time under the fitted process ---")
    _check_holding_fitted()
    print("--- Section 08: the inventory under the fitted process ---")
    _check_inventory_fitted()
    print("--- Section 09: the two ledgers under the fitted process ---")
    _check_returns_fitted()

    # ------------------------------------------------------------------
    # The worked examples: one runnable script per numbered formula, each
    # carrying the article's own invocations as frozen cases.  This is the
    # half a reader can reproduce -- a Case holds a *command line*, so the
    # command a footnote prints is the command checked here.  The needs of
    # every case are unioned and solved in one parallel batch.
    print("--- Worked examples (code/examples/, one script per formula) ---")
    from examples import _harness as H, _report as R
    mods = H.discover(strict=True)
    ctx = H.solve_all(H.collect_needs(mods))
    FAILURES.extend(H.report_cases(mods, ctx, quiet=True))
    print(f"  {sum(len(m.CASES) for m in mods)} cases over {len(mods)} modules, "
          f"{len({n.key for n in H.collect_needs(mods)})} distinct solves")

    # And the policy itself, as a test rather than an aspiration: every
    # numbered formula has a script, and every script is reachable from the
    # prose -- by its formula's number, or by an explicit #repro: link.
    print("--- Reproducibility coverage ---")
    FAILURES.extend(R.coverage(mods))

    # The same policy for citations: every #ref: the prose cites is an entry
    # in the bibliography, and no section declares one of its own.
    print("--- Citation coverage ---")
    FAILURES.extend(R.references())

    # And section 00 against the sections it claims to be the source of truth
    # for: both checks above read the sections directly, so its hand-maintained
    # anchor registers were the one cross-reference set nothing was reading.
    print("--- Register coverage ---")
    FAILURES.extend(R.registers())

    # The derivations appendix, on the same terms as the bibliography: every
    # #drv: link resolves, every entry is reached from somewhere, and no
    # derivation re-declares the {#eq:} anchor of the formula it derives.
    print("--- Derivation coverage ---")
    FAILURES.extend(R.derivations())

    # Figures: every {#fig:} is drawn by a module and committed, and -- when
    # matplotlib is installed, the one dependency only figures need -- every
    # committed SVG matches a fresh draw, so a model change cannot leave a
    # figure showing the old numbers.
    print("--- Figures ---")
    FAILURES.extend(R.figures(mods))
    FAILURES.extend(R.figure_drift(mods) or [])

    # The reproduction appendix, on the figures' terms: generated, so a fresh
    # one must match the committed file.  Twice in September a change moved
    # what a command prints and the file was not regenerated.
    print("--- Reproduction appendix ---")
    FAILURES.extend(R.appendix_drift(mods, ctx))

    # Prose that rests on another part of the article: every signed claim, and
    # what it rests on, must read as it did when someone last read the two
    # together.  Section 02's "four years" outlived the cadence change by weeks
    # because nothing but prose carried it.
    print("--- Signed claims ---")
    from examples import _claims
    FAILURES.extend(_claims.check())

    print()
    if FAILURES:
        raise SystemExit(f"{len(FAILURES)} check(s) FAILED: {FAILURES}")
    print("All checks passed.")


if __name__ == "__main__":
    main()
