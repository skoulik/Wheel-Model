"""The spine evaluated per name and mixed, against the live book (TODO III-1).

`model_vs_live.py` runs the model once, at one sigma and one drift pooled across
every name the account holds, and the model then exits lots too fast and holds
them too shallow. Two causes were candidates. Pooling sigma: inventory
self-sorts onto the volatile names, and a mixture of slow and fast names is not
the walk at their average volatility. Or the drift: the one measured while the
lots are held is not the one the names have.

This script separates them. Each lot is evaluated at its own name's parameters,
and the book-level prediction is the mixture over the lots actually held --
survival averaged lot by lot, the depth census mixed by lots x expected time
held, the gap below the strike at assignment averaged over the assigned units:

    V0  pooled sigma, pooled drift          model_vs_live as it stands
    V1  each name's sigma, pooled drift      the sigma heterogeneity alone
    V2  each name's sigma and drift          the drift over the whole window,
                                             not only the days a lot is held
    V3  each name's sigma, the article's mu  the article's market, for reference

A name's sigma is the mean over its lots of the 120-day realised volatility at
each lot's end, the quantity `measure_parameters` pools; its drift is its mean
daily simple return over the window, x 365. The clocks stay pooled -- they are
the operator's rhythm, not the names'.

Then the drift itself, like for like: the held-days drift against the same
names' whole-window drift weighted by the same lot-days, and the drift over the
month before each entry. Under the model's walk the days a lot is held are a
window chosen by stopping times -- assignment, then call-away or the window's
end -- so they earn the name's drift in expectation. A gap is reversion after
entry, which a constant drift cannot produce. Its uncertainty is a bootstrap
clustered two ways, by name and by calendar month, because lots of one name
share a path and lots of different names share a market. The same excess is then
profiled by days since entry -- the month before, the first week, and onward,
each with a name-clustered bootstrap -- with the cumulative excess of a lot
still held, which is the shape any post-entry drift would have to reproduce.

Run:  python code/per_name_spine.py            (from the repo root; ~5 min)
"""

import argparse
import contextlib
import io
import random
import sys
from collections import defaultdict
from datetime import timedelta

import prices
import statements
from analyze_statement import (build_lots, excluded_symbols,
                               parse, units)
from live_ledger import realized_vol, wheel_universe
from model import (Config, census_weights, depth_census, expected_drop, occupation,
                   strike)
import model_vs_live as mvl

DELTA = 0.025
DAYS = (30, 60, 90, 120, 180, 270, 365)
EDGES = [0.0, 0.02, 0.05, 0.10, 0.20, 0.35, 0.60, 9.0]
DRAWS = 10_000


def _quiet(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a, **k)


def daily_returns(ser, a, b):
    """(day, simple return) for each calendar day from a to b, adjusted prices."""
    out, day = [], a
    while day < b:
        p0, p1 = ser.adj_on_or_before(day), ser.adj_on_or_before(day + timedelta(days=1))
        if p0 and p1:
            out.append((day, p1 / p0 - 1))
        day += timedelta(days=1)
    return out


def kaplan_meier(completed, open_lots, end):
    events = sorted([((l["out_day"] - l["in_day"]).days, 1) for l in completed] +
                    [((end - l["in_day"]).days, 0) for l in open_lots])
    at_risk, surv, curve, i = len(events), 1.0, [], 0
    while i < len(events):
        t = events[i][0]
        d = sum(1 for tt, e in events[i:] if tt == t and e == 1)
        c = sum(1 for tt, e in events[i:] if tt == t)
        if d:
            surv *= 1 - d / at_risk
        curve.append((t, surv))
        at_risk -= c
        i += c
    return {T: next((s for t, s in reversed(curve) if t <= T), 1.0) for T in DAYS}


def quantile(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    statements.add_through(ap)
    args = ap.parse_args()

    positions, stock_tx, _divs, _live = _quiet(parse, args.through)
    excluded = excluded_symbols()
    universe = wheel_universe(positions, stock_tx, excluded)
    completed, open_lots = build_lots(stock_tx, excluded)
    end = max(max(p["close"] for p in positions), max(d for d, *_ in stock_tx))
    start = min(min(p["open"] for p in positions), min(d for d, *_ in stock_tx))
    horizon = (end - start).days / 365.25
    px = prices.load_all(universe)
    opts = units(positions)
    sig_pool, drift_pool, tau_p, tau_c = _quiet(
        mvl.measure_parameters, opts, completed, open_lots, px, start, end)
    lots = [l for l in completed + open_lots if px.get(l["sym"])
            and px[l["sym"]].close_on_or_before(l["in_day"])]

    # Per-name parameters.
    vols = defaultdict(list)
    for l in lots:
        ser = px[l["sym"]]
        vols[l["sym"]].append(realized_vol(ser, ser.own_day(min(end, l.get("out_day") or end)),
                                           days=120))
    sigma = {s: sum(v) / len(v) for s, v in vols.items()}
    # The name's drift over the window, stopping where its price stopped being
    # its own (prices.EXITS: a takeover's leak). Should that come before the
    # window opens, the year before it stands in.
    window = {}
    for s in sigma:
        stop = px[s].own_day(end)
        window[s] = daily_returns(px[s], start if stop > start else stop - timedelta(days=365),
                                  stop)
    drift = {s: sum(r for _, r in w) / len(w) * 365 for s, w in window.items()}
    n_lots = defaultdict(int)
    for l in lots:
        n_lots[l["sym"]] += 1
    assigned = defaultdict(int)
    gaps = []
    for p in opts:
        if p["right"] == "P" and p["how"] == "assigned" and p["sym"] in sigma:
            assigned[p["sym"]] += 1
            s1 = px[p["sym"]].close_on_or_before(p["exp"])
            if s1:
                gaps.append(1 - s1 / p["strike"])

    print(f"window {start} .. {end} ({horizon:.2f} y): {len(lots)} lots in {len(sigma)} names")
    print(f"pooled: sigma {sig_pool:.1%}, drift {drift_pool:+.1%}; clocks "
          f"tau_p {tau_p*365:.0f} d, tau_c {tau_c*365:.0f} d")
    sv, dv = sorted(sigma.values()), sorted(drift.values())
    print(f"per name: sigma {sv[0]:.1%} .. {sv[len(sv)//2]:.1%} (median) .. {sv[-1]:.1%}; "
          f"window drift {dv[0]:+.1%} .. {dv[len(dv)//2]:+.1%} .. {dv[-1]:+.1%}; "
          f"{sum(1 for s in sigma if drift[s] < sigma[s]**2 / 2)} of {len(sigma)} "
          f"below sigma^2/2")

    # ---------------------------------------------------------------- the drift
    held = defaultdict(lambda: defaultdict(lambda: [0.0, 0]))    # name -> month -> [sum, n]
    pre = []
    for l in lots:
        s = l["sym"]
        for day, r in daily_returns(px[s], l["in_day"], l.get("out_day") or end):
            cell = held[s][(day.year, day.month)]
            cell[0] += r - drift[s] / 365        # the excess over the name's own drift
            cell[1] += 1
        pre += [r for _, r in daily_returns(px[s], l["in_day"] - timedelta(days=30),
                                            l["in_day"])]
    n_held = sum(c[1] for m in held.values() for c in m.values())
    excess = sum(c[0] for m in held.values() for c in m.values()) / n_held * 365
    same_names = sum(drift[s] * c[1] for s, m in held.items() for c in m.values()) / n_held
    print("\n=== the drift, like for like ===")
    print(f"  held-days drift                                {same_names + excess:+7.1%}")
    print(f"  the same names over the whole window,")
    print(f"    weighted by the same lot-days                {same_names:+7.1%}")
    print(f"  the 30 days before each lot's entry            {sum(pre)/len(pre)*365:+7.1%}")
    print(f"  gap, held minus whole window                   {excess:+7.1%}")

    rng = random.Random(20261208)
    by_name = [(sum(c[0] for c in m.values()), sum(c[1] for c in m.values()))
               for m in held.values()]
    by_month = defaultdict(lambda: [0.0, 0])
    for m in held.values():
        for key, c in m.items():
            by_month[key][0] += c[0]
            by_month[key][1] += c[1]
    by_month = list(by_month.values())
    for label, cells in (("names", by_name), ("calendar months", by_month)):
        draws = []
        for _ in range(DRAWS):
            pick = [cells[rng.randrange(len(cells))] for _ in cells]
            draws.append(sum(c[0] for c in pick) / sum(c[1] for c in pick) * 365)
        print(f"  bootstrap over {len(cells)} {label:16s} 90% CI "
              f"{quantile(draws, .05):+6.1%} .. {quantile(draws, .95):+6.1%}   "
              f"P(gap <= 0) = {sum(1 for d in draws if d <= 0) / DRAWS:.1%}")

    # ---------------------------------------- the profile, by days since entry
    # A lot still held at day k has not been called away, but under the walk
    # its next returns are unbiased all the same, so each bin is a fair test;
    # the later bins hold the slower lots.
    bins = ((-30, -1), (0, 6), (7, 13), (14, 29), (30, 59), (60, 89), (90, 179), (180, None))
    cells = {b: defaultdict(lambda: [0.0, 0]) for b in bins}
    lots_in = defaultdict(set)
    by_day = defaultdict(lambda: [0.0, 0])
    for i, l in enumerate(lots):
        s = l["sym"]
        for day, r in daily_returns(px[s], l["in_day"] - timedelta(days=30),
                                    l.get("out_day") or end):
            k = (day - l["in_day"]).days
            for b in bins:
                if b[0] <= k and (b[1] is None or k <= b[1]):
                    cells[b][s][0] += r - drift[s] / 365
                    cells[b][s][1] += 1
                    lots_in[b].add(i)
            if k >= 0:
                by_day[k][0] += r - drift[s] / 365
                by_day[k][1] += 1
    print("\n=== excess over the name's own drift, by days since entry ===")
    print(f"  {'days':>10s} {'lots':>5s} {'lot-days':>9s} {'excess/yr':>10s}   "
          f"{'90% CI by name':>18s}  P(<= 0)")
    for b in bins:
        cs = list(cells[b].values())
        n = sum(c[1] for c in cs)
        draws = []
        for _ in range(DRAWS):
            pick = [cs[rng.randrange(len(cs))] for _ in cs]
            draws.append(sum(c[0] for c in pick) / sum(c[1] for c in pick) * 365)
        label = f"{b[0]}..{b[1]}" if b[1] is not None else f"{b[0]}+"
        print(f"  {label:>10s} {len(lots_in[b]):5d} {n:9d} "
              f"{sum(c[0] for c in cs) / n * 365:+10.0%}   {quantile(draws, .05):+7.0%} .. "
              f"{quantile(draws, .95):+5.0%}  {sum(1 for d in draws if d <= 0) / DRAWS:6.1%}")
    total, marks = 0.0, (7, 14, 30, 60, 90, 120, 180, 270, 365)
    line = []
    for k in range(366):
        if by_day[k][1]:
            total += by_day[k][0] / by_day[k][1]
        if k in marks:
            line.append(f"day {k} {total:+.1%} ({by_day[k][1]})")
    print("  cumulative excess of a held lot (lots still held): " + ", ".join(line))

    # ---------------------------------------------------------------- the spine
    cache = {}

    def evaluate(sig, m):
        key = (round(sig, 6), round(m, 6))
        if key not in cache:
            C = mvl.live_config(sig, tau_p, tau_c, mu=m + DELTA, delta=DELTA)
            occ = occupation(C, "P")
            S = occ["surv"]
            j = {T: int(T / 365 / C.tau_c) for T in DAYS}
            _, mean_x, _ = depth_census(C, "P", EDGES, horizon=horizon)
            _, U = census_weights(C, "P", horizon, 0.01, 8.0, 8000, 1e-9)
            cache[key] = dict(S={T: S[j[T]] if j[T] < len(S) else S[-1] for T in DAYS},
                              mean_x=mean_x, mass=sum(U),
                              gap=1 - (1 - expected_drop(C, "P")) / strike(C, "P"))
        return cache[key]

    variants = (("V0 pooled sigma, pooled drift", lambda s: (sig_pool, drift_pool)),
                ("V1 name sigma, pooled drift", lambda s: (sigma[s], drift_pool)),
                ("V2 name sigma, name drift", lambda s: (sigma[s], drift[s])),
                (f"V3 name sigma, mu = {Config().mu:.0%}",
                 lambda s: (sigma[s], Config().mu - DELTA)))
    depths = mvl.lot_day_depths(completed, open_lots, px, end)
    positive = [x for _, _, x, _ in depths if x > 0]
    live_S = kaplan_meier(completed, open_lots, end)

    print("\n=== survival, depth and the gap below K at assignment, mixed over the lots held ===")
    print(f"  {'':31s}" + "".join(f"{f'S({T}d)':>8s}" for T in DAYS)
          + f"{'depth':>7s}{'gap<K':>8s}")
    print(f"  {'live':31s}" + "".join(f"{live_S[T]:8.1%}" for T in DAYS)
          + f"{sum(positive)/len(positive):7.3f}{sum(gaps)/len(gaps):8.3f}")
    for label, par in variants:
        ev = {s: evaluate(*par(s)) for s in sigma}
        S = {T: sum(ev[l["sym"]]["S"][T] for l in lots) / len(lots) for T in DAYS}
        w = {s: n_lots[s] * ev[s]["mass"] for s in sigma}
        mean_x = sum(w[s] * ev[s]["mean_x"] for s in sigma) / sum(w.values())
        drop = sum(assigned[s] * ev[s]["gap"] for s in sigma) / sum(assigned.values())
        print(f"  {label:31s}" + "".join(f"{S[T]:8.1%}" for T in DAYS)
              + f"{mean_x:7.3f}{drop:8.3f}")


if __name__ == "__main__":
    main()
