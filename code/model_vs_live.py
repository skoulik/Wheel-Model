"""The model's own predictions, tested against the live account.

`live_ledger.py` compares the live account with the *market* — buy-and-hold of
the same names. This module compares it with the *model*: it feeds `model.py`
the live account's measured parameters and checks the spine link by link.

    entry law  ->  survival  ->  E[W]  ->  Little's law  ->  depth census

Every one of these tests needs the spot price on a particular day, which is why
none of them was possible from the cash statement alone. Each counts options by
`analyze_statement.units`: one name x strike x expiry is one outcome, however
many contracts were written on it, as one lot is one lot in T3 and T5.

    T1  the entry law      does the strike policy actually run produce the
                           assignment rate N(-d2) says it should?
    T2  the entry depth    is E[d | assignment] the depth assignments land at?
    T3  the depth census   is standing inventory distributed over depth the way
                           the killed walk says? -- the sharpest test, because
                           the census is what carries income and capital
    T4  q(x)               does the exit rate rise with shallowness as the
                           one-step exit probability predicts?
    T5  survival           does the holding-time distribution match first
                           passage, with the censoring handled properly?
                           (the open empirical half of TODO #9)

A note on drift, because it decides how to read T3 and T4. The window's realised
price drift was far above the article's mu = 7%, so the model is run twice: at
the article's assumption, which tests the *parameterisation*, and at the
realised drift, which tests the *mechanism*. Only the second is a fair test of
the depth process itself.

Run:  python code/model_vs_live.py            (from the repo root)
"""

import glob
import sys
from collections import defaultdict
from datetime import timedelta
from math import exp, log, sqrt

import prices
from analyze_statement import (STATEMENTS_GLOB, build_lots,
                               excluded_symbols, parse, units)
from live_ledger import realized_vol, wheel_universe
from model import (N, Config, assign_prob, depth_census, expected_drop,
                   k_star_drift, occupation, strike)

TRADING_DAYS = 252


def measure_parameters(positions, completed, open_lots, px, start, end):
    """The live account's parameters, measured rather than assumed.

    Every lot weighs the same, whatever its share count or price, as one
    lot is one walker in the model and one lot in T3 and T5. Weighting by
    the lot's dollar value instead let a few expensive names set the drift:
    on the corpus to 2026-12 it read +54.9% against +41.9% lot by lot.
    """
    # Volatility: the mean realised vol of the lots actually held.
    lots = completed + open_lots
    vols = []
    for l in lots:
        ser = px.get(l["sym"])
        if ser is None or not ser.close_on_or_before(l["in_day"]):
            continue
        vols.append(realized_vol(ser, ser.own_day(min(end, l.get("out_day") or end)),
                                 days=120))
    sigma = sum(vols) / len(vols) if vols else 0.20

    # Realised drift, over the days inventory was actually held, each lot-day
    # one observation. Measuring it from the window's start instead would
    # answer a different question -- what the held names did over the whole
    # window, including the falls that caused the assignments in the first
    # place -- and would feed the depth process a drift the lots never
    # experienced.
    num = den = 0
    for l in lots:
        ser = px.get(l["sym"])
        if ser is None:
            continue
        day, d1 = l["in_day"], l.get("out_day") or end
        while day < d1:
            nxt = day + timedelta(days=1)
            a, b = ser.adj_on_or_before(day), ser.adj_on_or_before(nxt)
            if a and b:
                num += b / a - 1
                den += 1
            day = nxt
    # num/den is a per-calendar-day return over held days.
    drift = (num / den) * 365 if den else 0.0

    # Tenors: the medians the operator actually trades.
    def med(vals):
        vals = sorted(vals)
        return vals[len(vals) // 2] if vals else 0

    tau_p = med([(p["exp"] - p["open"]).days for p in positions
                 if p["right"] == "P"]) / 365
    tau_c = med([(p["exp"] - p["open"]).days for p in positions
                 if p["right"] == "C"]) / 365
    return sigma, drift, tau_p, tau_c


def live_config(sigma, tau_p, tau_c, mu, delta):
    """A Config carrying the live account's clocks and market."""
    n = max(1, round(tau_c / tau_p))
    return Config(p_star=0.09, tau_p=tau_p, n=n, sigma=sigma, mu=mu,
                  delta=delta, label="live")


# ----------------------------------------------------------------------
# T1: the entry law
# ----------------------------------------------------------------------
def test_entry_law(positions, px, universe, sigma_by_sym, drift,
                   art_tau=1 / 52, art_drift=0.045):
    """Predicted assignment probability per put vs. what actually happened.

    For each put the model says P(assigned) = N(-d2) at the strike fraction
    k = K/S actually written. Summing those probabilities gives the number of
    assignments the model expects; the statement gives the number that
    occurred. This is the entry law tested directly, and it could not be done
    before because k needs the spot on the trade date.

    The same rows also answer a second question -- **the revealed strike dial**.
    The raw assignment rate is not comparable with the article's p\\*, for two
    reasons that push the same way. The window drifted many times faster than
    the article's +4.5%; and `tau` above is in *calendar* years while `sigma` is
    annualised over 252 sessions, so the dominant put -- written Monday at the
    open, expiring Friday at the close, five sessions -- is priced here as four
    days. Re-pricing the operator's own moneyness at `art_tau` and `art_drift`
    holds the strike policy fixed and fixes both: note that the article's
    tau_p = 1/52 is 4.85 sessions, so putting a five-session put on the
    article's week is a change of clock only on paper.

    The calendar/session mismatch is left as it is rather than corrected, and
    that is a decision, not an oversight: neither clock fits. Priced on the
    inclusive session count `iv_panel.session_tenor` uses, the puts overshoot
    the assignments that occurred by about a fifth; on the calendar count they
    fall short by about a seventh (2026-11-05, on the corrected price dates --
    the earlier reading that the calendar count fits was the misdated cache,
    see drafts/tranche-record.md). Which to use, and why the truth sits between,
    is TODO IV-1's business -- see the note there before changing anything
    here. See also [the entry section](#sec:entry).
    """
    rows = []
    for p in positions:
        if p["right"] != "P" or p["sym"] not in universe:
            continue
        ser = px.get(p["sym"])
        if ser is None:
            continue
        # Open at entry, close at expiry: the position was written in the
        # first hour of the session, but it expires at the bell. See
        # prices.Series.open().
        s0 = ser.open_on_or_before(p["open"])
        s1 = ser.close_on_or_before(p["exp"])
        tau = (p["exp"] - p["open"]).days / 365
        if not s0 or not s1 or tau <= 0:
            continue
        # Volatility as known ON THE TRADE DATE. Using a vol measured at the
        # end of the window would leak the outcome into the prediction.
        sig = realized_vol(ser, p["open"], days=120)
        k = p["strike"] / s0
        rows.append(dict(
            sym=p["sym"], qty=p["qty"], k=k, tau=tau, sigma=sig,
            p_pred=assign_prob(k, tau, sig, drift),
            itm=s1 < p["strike"],
            assigned=p["how"] == "assigned"))
    n = sum(r["qty"] for r in rows)
    pred = sum(r["p_pred"] * r["qty"] for r in rows)
    itm = sum(r["qty"] for r in rows if r["itm"])
    asg = sum(r["qty"] for r in rows if r["assigned"])
    print("\n=== T1: the entry law ===")
    print(f"  puts priced against a known spot: {n} units "
          f"(name x strike x expiry)")
    print(f"  model expects assigned          {pred:8.1f} units "
          f"({pred/n:.1%})")
    print(f"  finished below the strike       {itm:8.0f} units "
          f"({itm/n:.1%})   <- the model's own event")
    print(f"  actually assigned               {asg:8.0f} units "
          f"({asg/n:.1%})")

    # The revealed dial: the same strikes, re-priced on the article's clock and
    # in the article's world. Each step is reported so the two corrections can
    # be told apart -- the drift is worth ~2 points, the tenor another ~1.2.
    own_art = sum(assign_prob(r["k"], r["tau"], r["sigma"], art_drift)
                  * r["qty"] for r in rows)
    art_art = sum(assign_prob(r["k"], art_tau, r["sigma"], art_drift)
                  * r["qty"] for r in rows)
    print(f"  revealed dial -- same moneyness, re-priced:")
    print(f"    at the article's drift, own tenor  {own_art/n:8.1%}")
    print(f"    at the article's drift and tenor   {art_art/n:8.1%}"
          f"   <- the p* this account runs")
    otm = sorted(1 - r["k"] for r in rows)
    sig = sorted(r["sigma"] for r in rows)
    med_otm, med_sig = otm[len(otm) // 2], sig[len(sig) // 2]
    print(f"    median put written {med_otm:.1%} out of the money, at a name "
          f"carrying sigma {med_sig:.1%};")
    print(f"    a p*=10% strike at that sigma and tenor sits "
          f"{1 - k_star_drift(0.10, art_tau, med_sig, art_drift):.1%} out")

    # Calibration: does the predicted probability track the realised rate?
    print("  calibration by predicted probability:")
    buckets = [(0, .02), (.02, .05), (.05, .10), (.10, .20), (.20, 1.01)]
    for lo, hi in buckets:
        sub = [r for r in rows if lo <= r["p_pred"] < hi]
        if not sub:
            continue
        m = sum(r["qty"] for r in sub)
        print(f"    p_pred {lo:.0%}-{hi:.0%}: n={m:5.0f}  "
              f"mean predicted {sum(r['p_pred']*r['qty'] for r in sub)/m:.1%}  "
              f"realised ITM {sum(r['qty'] for r in sub if r['itm'])/m:.1%}  "
              f"assigned {sum(r['qty'] for r in sub if r['assigned'])/m:.1%}")
    return rows


# ----------------------------------------------------------------------
# T2: the entry depth
# ----------------------------------------------------------------------
def test_entry_depth(rows, C, drift):
    """How far assignments land: below the spot the put was sold at, and
    below its strike.

    `expected_drop` is E[d | assignment] in the article's sense, the fall
    from the price the put was sold at (S'/S = 1 - d), so its live comparand
    is 1 - S(expiry)/S. The gap below the strike is the same event measured
    from K, 1 - (1 - E[d])/k*. Until 2026-12-08 this test set the live gap
    below the strike against the model's drop from the spot, and read the
    model as landing assignments twice as deep as the account; on matching
    definitions the account lands deeper.
    """
    rows = [r for r in rows if r.get("k_exit")]
    print("\n=== T2: the entry depth ===")
    if not rows:
        print("  no priced assignments")
        return
    n = len(rows)
    drops = sorted(1 - r["s_ratio"] for r in rows)
    ds = sorted(1 - r["k_exit"] for r in rows)
    ed, k = expected_drop(C, "P"), strike(C, "P")

    def q(xs):
        return (f"quartiles {xs[n//4]:+.3f} / {xs[n//2]:+.3f} / {xs[3*n//4]:+.3f}"
                f"   mean {sum(xs)/n:+.3f}")
    print(f"  over {n} assigned units, live against the model at the live clocks:")
    print(f"    drop from the spot at sale, 1 - S(expiry)/S   {q(drops)}   "
          f"model {ed:+.3f}")
    print(f"    gap below the strike, 1 - S(expiry)/K         {q(ds)}   "
          f"model {1 - (1 - ed) / k:+.3f}")
    print(f"    strikes at k = K/S {sum(r['k'] for r in rows)/n:.3f} live, "
          f"{k:.3f} in the model (p* {C.p_star:.0%})")
    print(f"  live mean/median ratio of the gap {(sum(ds)/n)/max(ds[n//2],1e-9):.1f}x "
          f"-- the distribution is right-skewed, so the mean is carried by a "
          f"tail of crash assignments the lognormal has little room for")


# ----------------------------------------------------------------------
# T3: the depth census
# ----------------------------------------------------------------------
def lot_day_depths(completed, open_lots, px, end):
    """x = ln(K_c/S) for every lot on every day it was held.

    K_c is the lot's frozen basis, exactly the model's call strike. Depth is
    the model's one state variable, so this is the empirical census.
    """
    out = []
    lots = [(l["sym"], l["in_day"], l["out_day"], l["in_px"], l["qty"])
            for l in completed]
    lots += [(l["sym"], l["in_day"], None, l["in_px"], l["qty"])
             for l in open_lots]
    for sym, d0, d1, basis, qty in lots:
        ser = px.get(sym)
        if ser is None:
            continue
        day = d0
        stop = d1 or end
        while day <= stop:
            s = ser.close_on_or_before(day)
            if s:
                out.append((sym, day, log(basis / s), qty))
            day += timedelta(days=1)
    return out


def test_census(depths, C, horizon):
    """The empirical depth census against the killed walk's."""
    edges = [-9.0, 0.0, 0.02, 0.05, 0.10, 0.20, 0.35, 0.60, 9.0]
    labels = ["above strike", "0-2%", "2-5%", "5-10%", "10-20%",
              "20-35%", "35-60%", ">60%"]
    emp = [0.0] * (len(edges) - 1)
    for _, _, x, _ in depths:
        b = min(len(emp) - 1, max(0, sum(1 for e in edges[1:] if x >= e)))
        emp[b] += 1
    tot = sum(emp)
    emp = [e / tot for e in emp]

    # The model's census excludes x <= 0 by construction (the walk is killed
    # there), so compare on the live part and report the killed mass separately.
    model_edges = [0.0, 0.02, 0.05, 0.10, 0.20, 0.35, 0.60, 9.0]
    shares, mean_x, mean_q = depth_census(C, "P", model_edges, horizon=horizon)
    print("\n=== T3: the depth census ===")
    print(f"  {tot:,.0f} lot-days over {len({d for _, d, _, _ in depths})} "
          f"calendar days")
    print(f"  {'bin':>14s}  {'live':>8s}  {'model':>8s}")
    print(f"  {'above strike':>14s}  {emp[0]:7.1%}  {'(killed)':>8s}"
          f"   <- the call-grid tax: lots above their strike, not yet called")
    live_rest = sum(emp[1:])
    for lab, e, m in zip(labels[1:], emp[1:], shares):
        print(f"  {lab:>14s}  {e/live_rest:7.1%}  {m:7.1%}")
    emp_mean = sum(x for _, _, x, _ in depths if x > 0) / \
        max(sum(1 for _, _, x, _ in depths if x > 0), 1)
    print(f"  {'mean depth':>14s}  {emp_mean:7.3f}  {mean_x:7.3f}")
    return emp[0]


# ----------------------------------------------------------------------
# T4: q(x)
# ----------------------------------------------------------------------
def test_q_of_x(positions, px, universe, C, drift):
    """q(x) against the operator's actual calls.

    q(x) is the probability that a call written on a lot at depth x is
    exercised at its expiry, so the empirical analogue is one observation per
    call actually written: read x = ln(K_c/S) at the moment the call was sold,
    and score whether it was assigned.

    Two wrong ways were tried first and are recorded so they are not retried.
    Reading the depth on the day before the exit throws away almost every exit,
    because a lot that is called away is by definition ABOVE its strike that
    day. Sampling each lot every tau_c days from its own entry date is better
    but still wrong: it scores lot-periods the operator never wrote a call
    against, at tenors they never traded, and it made the model look 2x too
    aggressive when the fault was in the sampling.
    """
    rows = []
    for p in positions:
        if p["right"] != "C" or p["sym"] not in universe:
            continue
        ser = px.get(p["sym"])
        if ser is None:
            continue
        # Open at entry, close at expiry: the position was written in the
        # first hour of the session, but it expires at the bell. See
        # prices.Series.open().
        s0 = ser.open_on_or_before(p["open"])
        s1 = ser.close_on_or_before(p["exp"])
        tau = (p["exp"] - p["open"]).days / 365
        if not s0 or not s1 or tau <= 0:
            continue
        sig = realized_vol(ser, p["open"], days=120)
        x = log(p["strike"] / s0)
        nu = drift - sig * sig / 2
        rows.append(dict(x=x, qty=p["qty"], tau=tau,
                         q_pred=N((nu * tau - x) / (sig * sqrt(tau))),
                         assigned=p["how"] == "assigned",
                         itm=s1 > p["strike"]))
    n = sum(r["qty"] for r in rows)
    print("\n=== T4: q(x), against the calls actually written ===")
    print(f"  calls priced against a known spot: {n} units "
          f"(median tenor "
          f"{sorted(r['tau'] for r in rows)[len(rows)//2]*365:.0f} d)")
    print(f"  model expects exercised   {sum(r['q_pred']*r['qty'] for r in rows):7.1f}"
          f"  ({sum(r['q_pred']*r['qty'] for r in rows)/n:.1%})")
    print(f"  finished above the strike {sum(r['qty'] for r in rows if r['itm']):7.0f}"
          f"  ({sum(r['qty'] for r in rows if r['itm'])/n:.1%})")
    print(f"  actually assigned         {sum(r['qty'] for r in rows if r['assigned']):7.0f}"
          f"  ({sum(r['qty'] for r in rows if r['assigned'])/n:.1%})")
    edges = [-9, -0.02, 0.0, 0.02, 0.05, 0.10, 0.20, 9]
    labels = ["ITM (x<-2%)", "-2..0%", "0-2%", "2-5%", "5-10%", "10-20%", ">20%"]
    print(f"  {'depth at write':>14s}  {'n':>5s}  {'model q':>8s}  "
          f"{'realised':>9s}")
    for i, lab in enumerate(labels):
        sub = [r for r in rows if edges[i] <= r["x"] < edges[i + 1]]
        if not sub:
            continue
        m = sum(r["qty"] for r in sub)
        print(f"  {lab:>14s}  {m:5.0f}  "
              f"{sum(r['q_pred']*r['qty'] for r in sub)/m:8.3f}  "
              f"{sum(r['qty'] for r in sub if r['assigned'])/m:9.3f}")



# ----------------------------------------------------------------------
# T5: survival
# ----------------------------------------------------------------------
def test_survival(completed, open_lots, C, end):
    """Kaplan-Meier holding-time survival against the model's first passage."""
    events = sorted([((l["out_day"] - l["in_day"]).days, 1) for l in completed] +
                    [((end - l["in_day"]).days, 0) for l in open_lots])
    n_at_risk = len(events)
    surv, curve = 1.0, []
    i = 0
    while i < len(events):
        t = events[i][0]
        d = sum(1 for tt, e in events[i:] if tt == t and e == 1)
        c = sum(1 for tt, e in events[i:] if tt == t)
        if d:
            surv *= (1 - d / n_at_risk)
        curve.append((t, surv))
        n_at_risk -= c
        i += c
    occ = occupation(C, "P")
    S = occ["surv"]
    print("\n=== T5: holding-time survival ===")
    print(f"  {len(completed)} exits, {len(open_lots)} still held (censored)")
    print(f"  {'days':>6s}  {'live S(t)':>10s}  {'model S(t)':>11s}")
    for target in (30, 60, 90, 120, 180, 270, 365):
        live = next((s for t, s in reversed(curve) if t <= target), 1.0)
        j = int(target / 365 / C.tau_c)
        mod = S[j] if j < len(S) else S[-1]
        print(f"  {target:6d}  {live:10.1%}  {mod:11.1%}")
    naive = sorted((l["out_day"] - l["in_day"]).days for l in completed)
    km_med = next((t for t, s in curve if s <= 0.5), None)
    print(f"  median holding time: completed-lots-only "
          f"{naive[len(naive)//2]}d, Kaplan-Meier "
          f"{km_med if km_med is not None else 'not reached'}"
          f"{'d' if km_med is not None else ' (S never falls to 50%)'}")
    ET = occ["E[J]"] * C.tau_c
    print(f"  model mean holding time {ET:.2f} y ({ET*365:.0f} d), "
          f"E[J] = {occ['E[J]']:.2f} call periods")


def main():
    paths = sorted(glob.glob(STATEMENTS_GLOB))
    if not paths:
        sys.exit(f"no statement files found at {STATEMENTS_GLOB}")
    positions, stock_tx, divs, live = parse(paths)
    excluded = excluded_symbols()
    universe = wheel_universe(positions, stock_tx, excluded)
    completed, open_lots = build_lots(stock_tx, excluded)
    opts = units(positions)
    end = max(max(p["close"] for p in positions),
              max(d for d, *_ in stock_tx))
    start = min(min(p["open"] for p in positions),
                min(d for d, *_ in stock_tx))
    horizon = (end - start).days / 365.25
    px = prices.load_all(universe)

    sigma, drift, tau_p, tau_c = measure_parameters(
        opts, completed, open_lots, px, start, end)
    sigma_by_sym = {s: realized_vol(ser, ser.own_day(end), days=120)
                    for s, ser in px.items()}
    delta = 0.025

    print(f"\nmeasured live parameters over {start} .. {end} ({horizon:.2f} y):")
    print(f"  sigma (realised, mean over lots)      {sigma:.1%}")
    print(f"  realised price drift of held names    {drift:+.1%}")
    print(f"  median put tenor                      {tau_p*365:.0f} d")
    print(f"  median call tenor                     {tau_c*365:.0f} d  "
          f"(n = {max(1, round(tau_c/tau_p))})")

    # Two worlds: the article's assumption, and what actually happened.
    C_art = live_config(sigma, tau_p, tau_c, mu=0.07, delta=delta)
    C_real = live_config(sigma, tau_p, tau_c, mu=drift + delta, delta=delta)

    rows = test_entry_law(opts, px, universe, sigma_by_sym,
                          C_real.mu - delta)

    # Attach the realised exit ratio to assigned puts for T2.
    assigned_rows = []
    for p in opts:
        if p["right"] != "P" or p["how"] != "assigned" or p["sym"] not in universe:
            continue
        ser = px.get(p["sym"])
        s0 = ser.open_on_or_before(p["open"]) if ser else None
        s1 = ser.close_on_or_before(p["exp"]) if ser else None
        if s0 and s1:
            assigned_rows.append({"k_exit": s1 / p["strike"], "s_ratio": s1 / s0,
                                  "k": p["strike"] / s0})
    test_entry_depth(assigned_rows, C_real, drift)

    depths = lot_day_depths(completed, open_lots, px, end)
    print("\n--- run at the ARTICLE's mu = 7% (tests the parameterisation) ---")
    test_census(depths, C_art, horizon)
    print(f"\n--- run at the REALISED drift mu = {C_real.mu:.1%} "
          f"(tests the mechanism) ---")
    test_census(depths, C_real, horizon)
    test_q_of_x(opts, px, universe, C_real, C_real.mu - delta)
    test_survival(completed, open_lots, C_real, end)


if __name__ == "__main__":
    main()
