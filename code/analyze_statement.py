"""Wheel-strategy statistics from the live account's record.

Takes the account's trades and dividends from `statements.py`, which reads them
out of IBKR-to-Xero's store, drops the names outside the universe, matches every
close to its open, and prints the aggregates cited in
drafts/2026-07-10-statement-vs-model-observations.md: option outcome rates by
tenor bucket, premium levels, inventory lot lifecycles, aging open inventory,
and assignment-date clustering. `parse()` is what every other live script
starts from.

Run:  python code/analyze_statement.py [--through DATE]     (from the repo root)

Caveats baked into the analysis:
  * Universe: defined by exclusion. Every out-of-universe name is listed
    explicitly in EXCLUDED_LIST below (see there) — there is no price rule or
    other heuristic. A price threshold was tried and dropped: it is a proxy
    for "not wheel-grade" that both over- and under-fires, and the operator's
    judgement is the thing actually being encoded. The list is applied in
    parse(), so an excluded name is absent from every figure below as though
    it had never been traded.
  * Lot matching: a sale is first matched to an open lot whose entry price
    equals the sale price (the wheel's default exit — the call struck at that
    lot's basis was exercised), then to remaining lots FIFO. Plain FIFO
    misreads layered names: ADP held lots at 240 and 217.5, and the exit at
    217.5 is the LOWER layer resolving at its own strike while the 240 layer
    stays held — not the 240 lot capitulating. Shares are fungible, so any
    attribution is a convention; this one matches the operator's intent.
  * Completed-lot statistics are right-censored: lots still open (often the
    oldest, highest-basis ones) never enter them. Read them as "fast lane"
    numbers, not unconditional averages.
  * Corporate-action ticker variants are folded into their underlying before
    anything is keyed on the symbol — see `_variant_map`. A contract renamed
    mid-life otherwise loses both of its legs at once.

Stdlib only, but for IBKR-to-Xero, which `statements.py` reads through.
"""

import argparse
import re
import sys
from collections import Counter, defaultdict
from datetime import date

import statements
# Model formulas: model.py is the single source (same directory).
from model import Config, assign_prob, bs_call, expected_drop, strike

# Symbols outside the universe the article claims to trade. Every name is
# listed explicitly -- there is no price rule or other heuristic -- and the
# list is enforced in parse(): a row naming one of these is dropped as it is
# read, so nothing here reaches any analysis. The position was never opened,
# the shares were never assigned, the dividend was never received.
#
# Anything appearing in the statements and NOT listed here is the universe the
# model is verified against, so a new symbol counts as in-universe by default
# and must be ruled out by hand.
#
# What is in here, roughly in the order the groups below are written:
#
#   * Legacy losers and bankruptcy remnants -- penny-priced positions being
#     liquidated, the residue of strategies that predate the wheel.
#   * Speculative single names -- high-beta growth, China ADRs, pre-profit
#     story stocks, spin-offs and renamings. They trade at normal prices but
#     are not hold-forever assets, and the wheel's premise (assignment is an
#     acceptable outcome) does not hold for them.
#   * Non-equity or non-single-name instruments -- ETFs, bond funds and
#     preferreds. Wheel-able, but their return process is not the lognormal
#     single-stock walk the model is built on, so they cannot verify it. STRF
#     is the wheeled preferred already noted as an out-of-scope outlier.
#   * Corporate-action ticker variants. IBKR appends a digit to the symbol of
#     an option whose deliverable a corporate action has changed, so an
#     excluded name reappears under a name the list does not hold. CHPT1 and
#     KYNB1 are the two observed, from a 1-for-20 reverse split and a merger.
#     These now resolve to their underlying in `_variant_map` and would be
#     excluded through it, but they stay listed: the map is inferred from what
#     the statements happen to mention, and an exclusion should not depend on
#     an inference. The hit is recorded under the name the statement wrote, so
#     these go on reporting as traded rather than as stale list entries.
#
# ALT and BEKE were once carried as exceptions, the wheel having entered them
# by assignment inside the window; they were the only empirical handle on the
# permanent-impairment hazard (TODO #13). They are now excluded like the rest:
# neither is a name the strategy would knowingly enter, so measuring the hazard
# from them would measure a universe the article does not claim. That leaves no
# impairment observations at all -- the honest state, pending a genuine
# in-universe assignment that goes against us.
#
# EMLC and 9988 were found missing on 2026-07-28 (TODO IV-5) by enumerating
# every symbol the statements mention rather than every symbol the analysis
# reaches. Both are legacy holdings the wheel never traded -- an EM local
# currency bond ETF and an HK listing -- and both were in universe by this
# list's own default rule while being invisible to universe_report(), which
# is built from closed option positions and stock rows and so cannot see a
# name that only pays dividends.
EXCLUDED_LIST = {
    "ALT", "API", "BB", "BLNK", "BTBT", "BYND", "BZUN", "CHPT", "CLNE",
    "CLOV", "CRON", "FOSL", "FUBO", "GOTU", "HYLN", "KNDI", "KODK", "LAZR",
    "MPT", "MPW", "NIO", "NNDM", "NNOX", "PLUG", "QS", "RLX", "TLRY", "TPIC",
    "VIR",

    "9988", "ATHM", "BEKE", "CLSK", "D", "DIDI", "DIDIY", "DQ", "EH", "FOLD",
    "GDS", "JKS", "JOYY", "KVUE", "KYNB", "MCRB", "MOMO", "NBIS", "RBLX",
    "RIVN", "RSI", "SCLX", "SHLS", "TAL", "TME", "VSNT", "WBA", "XPEV",
    "ZYME",

    "AMLP", "EMLC", "EWM", "EWY", "KWEB", "LTPZ", "STRF", "TLT",

    "CHPT1", "KYNB1",
}

# Excluded symbols actually encountered while parsing, and how many rows each
# cost. Populated by parse(); read by universe_report() to show what was
# dropped and to flag entries that no longer appear in the statements at all.
EXCLUDED_SEEN = Counter()

# Every symbol the raw rows mention, folded onto its underlying, counted by
# row kind: {symbol: Counter({"OPTION": n, "STOCK": n, "DIVIDEND": n, ...})}.
# Populated by parse(); read by universe_report() to name the symbols the
# analysis never reaches. That report is the one that could have caught TODO
# IV-5 and did not, because it was built from what the analysis had already
# consumed rather than from what the statements say.
SYMBOLS_SEEN = {}

# Corporate-action ticker variant -> the underlying it belongs to, inferred by
# `_variant_map` from the corpus. Populated by parse(), reported by
# universe_report().
VARIANT_PARENT = {}

# An adjusted option's symbol: a letters-only root with one digit appended.
# The digit-only tickers in the statements (9988, an HK listing) are not this
# shape, and would find no parent even if they were.
VARIANT = re.compile(r"^([A-Z][A-Z.]*)(\d)$")


def _excluded(sym, parent=None):
    """True if `sym` is out of universe; records the hit for the report.

    `parent` is the underlying `sym` was renamed from, if any: an excluded
    name must stay excluded when a corporate action renames its options. The
    hit is recorded under the symbol the statement actually wrote, so a list
    entry covering a variant (CHPT1, KYNB1) goes on showing as traded rather
    than as an entry that no longer matches anything.
    """
    if sym not in EXCLUDED_LIST and (parent or sym) not in EXCLUDED_LIST:
        return False
    EXCLUDED_SEEN[sym] += 1
    return True


def _variant_map(census):
    """Corporate-action ticker variants, mapped back to their underlying.

    IBKR renames an option whose deliverable a corporate action has changed:
    by the OCC convention the root is truncated to four characters and a
    sequence digit appended, so CMCSA -> CMCS1 and TRI -> TRI1. Nothing else
    about the contract changes, so the two legs of one position end up keyed
    under two different symbols — the close matches no open and is discarded,
    and the open is never closed and stands as a short position forever. Three
    contracts in the window (TODO IV-6).

    `census` is {symbol: Counter(row kind)} over the raw rows. A candidate is
    a symbol of the adjusted shape whose stem is the four-character root of
    another symbol the statements mention. CORP rows are the corroborating
    authority — they name the underlying whose deliverable changed — but they
    are NOT sufficient alone: KYNB1 appears with no CORP row in the window,
    its merger having posted outside it. So a mapping the CORP rows do not
    confirm is applied and reported rather than silently trusted or silently
    dropped, and an ambiguous one is refused.
    """
    corp = {s for s, kinds in census.items() if kinds["CORP"]}
    parent, unconfirmed = {}, []
    for sym in sorted(census):
        m = VARIANT.match(sym)
        if not m:
            continue
        cands = [s for s in census if s != sym and s[:4] == m[1]]
        if not cands:
            continue
        backed = [s for s in cands if s in corp]
        if len(backed) == 1:
            parent[sym] = backed[0]
        elif len(cands) == 1:
            parent[sym] = cands[0]
            unconfirmed.append(sym)
        else:
            print(f"AMBIGUOUS TICKER VARIANT: {sym} -> {sorted(cands)}, "
                  "not resolved", file=sys.stderr)
    for sym in unconfirmed:
        print(f"TICKER VARIANT {sym} -> {parent[sym]}: no CORP row confirms it "
              "(the corporate action posted outside the window)", file=sys.stderr)
    return parent


def parse(through=None):
    """Return (option_positions, stock_transactions, dividend_rows, live).

    `through` cuts the record at a report date (statements.read); None reads
    all of it. Option positions are open/close pairs matched FIFO per contract
    (symbol, expiry, strike, right), and `live` the contracts still open. Closes
    without a matching open (contract opened before the record starts) are
    dropped. Dividend rows keep every dividend-related cash flow (receipt,
    payment in lieu, withholding tax, fee) tagged by kind.

    Matching is by CONTRACT COUNT, not by row: an order can carry any number of
    contracts (1 is the mode, but 2, 3, 6 and even 60 all occur), and an open
    of six can be closed by two orders of three. Each emitted position therefore
    carries `qty`, and its commission is prorated to that quantity. Ignoring the
    count understates gross premium by 14% on the put leg and 30% on the call
    leg, which is enough to flip the calls/puts income ratio from 0.90 to 1.03.

    Rows naming a symbol in EXCLUDED_LIST are dropped here, at the point of
    reading, rather than filtered downstream. That is the whole enforcement:
    an excluded name cannot reach an analysis by being forgotten in one call
    site, because it never enters the data. Both legs of an excluded option go
    together, so the open/close matching below never sees a half pair.

    Every symbol is folded onto its underlying before it is used as a key --
    see `_variant_map`. Without it the two legs of a renamed contract never
    meet. The record comes in time order, which the matching relies on.
    """
    opens = {}
    positions = []
    stock_tx = []
    divs = []
    EXCLUDED_SEEN.clear()          # parse() may be called more than once
    SYMBOLS_SEEN.clear()
    VARIANT_PARENT.clear()

    record = statements.read(through)
    census = defaultdict(Counter)
    for kind, syms in (("OPTION", (o.sym for o in record.options)),
                       ("STOCK", (s.sym for s in record.shares)),
                       ("DIVIDEND", (d.sym for d in record.dividends)),
                       ("CORP", record.actions)):
        for sym in syms:
            census[sym][kind] += 1
    VARIANT_PARENT.update(_variant_map(census))
    for sym, kinds in census.items():          # the census, folded on parents
        SYMBOLS_SEEN.setdefault(VARIANT_PARENT.get(sym, sym), Counter()).update(kinds)

    for o in record.options:
        sym = VARIANT_PARENT.get(o.sym, o.sym)
        if _excluded(o.sym, sym):
            continue
        key = (sym, o.exp, o.strike, o.right)
        if o.qty < 0:
            opens.setdefault(key, []).append(dict(
                day=o.day, qty=-o.qty, px=o.px, comm_per=o.comm / -o.qty))
            continue
        pending = opens.get(key, [])
        remaining = o.qty
        while remaining > 0 and pending:
            sold = pending[0]
            take = min(remaining, sold["qty"])
            positions.append(dict(
                sym=sym, exp=o.exp, strike=o.strike, right=o.right,
                open=sold["day"], close=o.day, qty=take, open_px=sold["px"],
                comm=sold["comm_per"] * take, close_comm=o.comm / o.qty * take,
                how=o.how or "closed", close_px=o.px))
            sold["qty"] -= take
            remaining -= take
            if sold["qty"] == 0:
                pending.pop(0)
    for s in record.shares:
        sym = VARIANT_PARENT.get(s.sym, s.sym)
        if not _excluded(s.sym, sym):
            stock_tx.append((s.day, sym, s.qty, s.px, s.assigned))
    for d in record.dividends:
        sym = VARIANT_PARENT.get(d.sym, d.sym)
        if not _excluded(d.sym, sym):
            divs.append(dict(day=d.day, sym=sym, amount=d.amount, kind=d.kind,
                             country=d.country, pil=d.pil, per_share=d.per_share))
    for sym, text in record.unread:
        # Cash on a lot that nothing here counts has to say so: dropped in
        # silence, it leaves every figure a little wrong and nothing to notice
        # it by.
        if not {sym, VARIANT_PARENT.get(sym, sym)} & EXCLUDED_LIST:
            print("UNREAD SECURITY ROW:", text, file=sys.stderr)

    live = [dict(sym=k[0], exp=k[1], strike=k[2], right=k[3],
                 open=o["day"], qty=o["qty"], open_px=o["px"],
                 comm=o["comm_per"] * o["qty"])
            for k, v in opens.items() for o in v if o["qty"]]
    still_open = sum(o["qty"] for o in live)
    n_contracts = sum(p["qty"] for p in positions)
    print(f"the record through {record.last}: {len(positions)} closed option "
          f"positions ({n_contracts} contracts; {still_open} contracts still "
          f"open), {len(stock_tx)} stock transactions, "
          f"{len(divs)} dividend-related cash flows")
    print(f"        ({sum(EXCLUDED_SEEN.values())} rows in "
          f"{len(EXCLUDED_SEEN)} excluded symbols dropped at read; "
          f"see EXCLUDED_LIST)")
    if VARIANT_PARENT:
        print("        (corporate-action renames folded onto the underlying: "
              + " ".join(f"{v}->{p}" for v, p in sorted(VARIANT_PARENT.items()))
              + ")")
    _check_live(live, record.last)
    return positions, stock_tx, divs, live


def _check_live(live, last_day):
    """Warn about contracts left standing that the record says are gone.

    A contract still in `live` at the end of the read has no close anywhere in
    the record. If it expired BEFORE the record's last day, that is not a
    live position — it is a lost close, and the open will be carried as a
    standing short for the rest of time. Today's cost is a misclassification;
    the expensive version is a ledger whose window ends before such an expiry,
    which marks a Black-Scholes liability against a contract that no longer
    exists.

    A warning rather than a hard failure: the next tranche of statements can
    bring a corporate action this map has never seen, and that is exactly when
    the output is wanted rather than a traceback.
    """
    stale = sorted((o for o in live if last_day and o["exp"] < last_day),
                   key=lambda o: o["exp"])
    for o in stale:
        print(f"STALE OPEN CONTRACT: {o['sym']} {o['exp']} {o['strike']:g}"
              f"{o['right']} x{o['qty']} opened {o['open']} — expired before "
              f"the record's last day, {last_day}, and was never closed; its "
              "close is probably keyed under a renamed symbol (TODO IV-6)",
              file=sys.stderr)


def excluded_symbols():
    """Symbols outside the universe — a copy of the fixed EXCLUDED_LIST.

    Kept as a function so callers read it the same way they always did, but it
    no longer filters anything by itself: parse() has already dropped these
    rows. Downstream uses are belt-and-braces on data that cannot contain
    them.
    """
    return set(EXCLUDED_LIST)


def all_symbols(positions, stock_tx):
    return {p["sym"] for p in positions} | {sym for _, sym, _, _, _ in stock_tx}


def units(positions):
    """One record per name x right x strike x expiry: what every test counts.

    Every contract at one strike and expiry on one name is exercised or not
    together, so however many were written they are one outcome, and every
    statistic that counts options -- the entry law, q(x), the acquisition gap,
    the volatility panel, the assignment rates below -- counts that outcome
    once. Counting contracts instead let a cheap name dominate: a thousand
    shares of a $9 stock are ten contracts and one bet, and the census,
    survival and entry-depth tests already counted that lot once. Dollar
    figures -- premium, commissions, the ledger -- still sum over
    `positions`, since there each contract is money.

    The record is the unit's first sale (its day, and so its spot and
    tenor), with `qty` 1, `contracts` the unit's total, `open_px` the
    contract-weighted premium and `comm` the summed commission. Three units
    in the corpus to 2026-12 were written on more than one day; none has
    members with different outcomes, which a shared strike and expiry rule
    out except for a buy-back, so the first sale's outcome stands for all.
    """
    groups = {}
    for p in sorted(positions, key=lambda p: p["open"]):
        groups.setdefault((p["sym"], p["right"], p["exp"], p["strike"]),
                          []).append(p)
    out = []
    for members in groups.values():
        n = sum(m["qty"] for m in members)
        out.append(dict(
            members[0], qty=1, contracts=n,
            open_px=sum(m["open_px"] * m["qty"] for m in members) / n,
            comm=sum(m["comm"] for m in members)))
    return out


def median(sorted_vals):
    return sorted_vals[len(sorted_vals) // 2] if sorted_vals else float("nan")


def option_report(positions, excluded):
    # Calendar days between trade and expiry. The dominant pattern is
    # Mon-open/Fri-close = 4d; a put sold the previous Friday for the same
    # expiry is a true 7d weekly, hence the split at 6-8.
    buckets = {"P": [(1, 5, "intraweek(<=5d)"), (6, 8, "weekly(7d)"),
                     (9, 14, "~2wk"), (15, 27, "2-4wk"), (28, 45, "monthly")],
               "C": [(1, 7, "<=1wk"), (8, 21, "1-3wk"),
                     (22, 45, "~monthly"), (46, 400, "long")]}
    for right in "PC":
        ps = [p for p in units(positions)
              if p["right"] == right and p["sym"] not in excluded]
        outcomes = Counter(p["how"] for p in ps)
        premium = sorted(p["open_px"] / p["strike"] for p in ps)
        print(f"\n=== {right} options: {len(ps)} closed units ===")
        print(f"outcomes: {dict(outcomes)}  "
              f"assign rate: {outcomes['assigned'] / len(ps):.3f}  "
              f"premium/strike median: {median(premium) * 100:.2f}%")
        for lo, hi, name in buckets[right]:
            sub = [p for p in ps if lo <= (p["exp"] - p["open"]).days <= hi]
            if not sub:
                continue
            assigned = sum(1 for p in sub if p["how"] == "assigned")
            prem = sorted(p["open_px"] / p["strike"] for p in sub)
            comm = sorted(-p["comm"] / (p["open_px"] * 100 * p["contracts"])
                          for p in sub if p["open_px"])
            print(f"  {name:12s} n={len(sub):4d}  assign rate={assigned / len(sub):.3f}  "
                  f"premium median={median(prem) * 100:.2f}%  "
                  f"comm/premium median={median(comm) * 100:.1f}%")
        early = [p for p in ps if p["how"] == "closed" and p["open_px"]]
        if early:
            frac = sorted(p["close_px"] / p["open_px"] for p in early)
            print(f"  early buy-backs: {len(early)} ({len(early) / len(ps):.0%}), "
                  f"repurchased at median {median(frac):.0%} of premium received")
    # Gross premium counts contracts, not rows -- see the parse() docstring.
    total = {r: sum(p["open_px"] * 100 * p["qty"] for p in positions
                    if p["right"] == r and p["sym"] not in excluded) for r in "PC"}
    print(f"\ngross premium (closed): puts ${total['P']:,.0f}, "
          f"calls ${total['C']:,.0f}, calls/puts = {total['C'] / total['P']:.2f}")


def build_lots(stock_tx, excluded):
    """Reconstruct inventory lots from stock rows.

    Returns (completed, open_lots). A lot is a parcel of shares acquired on one
    day at one price; `completed` records its exit, `open_lots` the parcels
    still held at the end of the statement. Sales that match no open lot are
    legacy shares bought before the window and are dropped.

    Matching is price-first, then FIFO -- see the module docstring. `excluded`
    is the set of symbols to skip; parse() has already dropped EXCLUDED_LIST,
    so this is normally redundant and kept only as an explicit guard.
    """
    buys = defaultdict(list)
    completed = []
    for day, sym, qty, px, _ in sorted(stock_tx):
        if sym in excluded:
            continue
        if qty > 0:
            buys[sym].append([day, qty, px])
        else:
            remaining = -qty
            # Price-match first, then FIFO — see docstring caveat.
            while remaining > 0 and buys[sym]:
                lot = next((l for l in buys[sym] if abs(l[2] - px) < 1e-9),
                           buys[sym][0])
                b_day, b_qty, b_px = lot
                take = min(remaining, b_qty)
                completed.append(dict(sym=sym, in_day=b_day, out_day=day,
                                      in_px=b_px, out_px=px, qty=take))
                lot[1] -= take
                remaining -= take
                if lot[1] == 0:
                    buys[sym].remove(lot)
            # remaining > 0 here means legacy shares bought before the
            # statement window were sold; not a wheel lot, ignore.
    open_lots = [dict(sym=sym, in_day=d, in_px=px, qty=q)
                 for sym, lst in buys.items() for d, q, px in lst]
    return completed, sorted(open_lots, key=lambda l: l["in_day"])


def inventory_report(stock_tx, excluded, today):
    completed, open_lots = build_lots(stock_tx, excluded)
    hold = sorted((l["out_day"] - l["in_day"]).days for l in completed)
    same = sum(1 for l in completed if abs(l["out_px"] - l["in_px"]) < 1e-9)
    above = sum(1 for l in completed if l["out_px"] > l["in_px"] + 1e-9)
    below = sum(1 for l in completed if l["out_px"] < l["in_px"] - 1e-9)
    print(f"\n=== inventory lots (price-match-then-FIFO) ===")
    below_lots = [l for l in completed if l["out_px"] < l["in_px"] - 1e-9]
    for l in below_lots:
        print(f"  below-basis exit: {l['sym']} {l['qty']} in @{l['in_px']} "
              f"{l['in_day']} -> out @{l['out_px']} {l['out_day']}")
    print(f"completed: {len(completed)}  holding days median {median(hold)}, "
          f"max {hold[-1] if hold else '-'}  "
          f"exit vs entry strike same/above/below: {same}/{above}/{below}")
    print("open lots (right-censored — the aging tail):")
    for l in open_lots:
        print(f"  {l['sym']:6s} {l['qty']:5d} @ {l['in_px']:8.2f}  "
              f"since {l['in_day']}  ({(today - l['in_day']).days}d)")


def _implied_spot(c_over_k, tau, sigma, r):
    """Invert the Black-Scholes call price (strike = 1) for spot, by bisection."""
    lo, hi = 0.3, 1.5
    for _ in range(60):
        mid = (lo + hi) / 2
        if bs_call(mid, 1.0, tau, sigma, r) < c_over_k:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def assignment_depth_report(positions, excluded, r=0.05):
    """How deep below the strike do assignments land? (draft finding #12)

    Empirical check of the article's derived E[d | assignment]. The statements
    record no market prices, but the first covered call sold at the lot's
    basis prices the gap: inverting Black-Scholes on its premium/strike/tenor
    implies the spot at the moment the call was sold. Caveats: a few days pass
    between expiry-assignment and the call sale (the market can bounce, so
    implied spots slightly ABOVE the strike are common and expected), and a
    volatility must be assumed - results are bracketed with sigma 20%/30%.
    """
    in_universe = [p for p in units(positions) if p["sym"] not in excluded]
    assigned = [p for p in in_universe
                if p["right"] == "P" and p["how"] == "assigned"]
    calls = [p for p in in_universe if p["right"] == "C"]
    rows = []
    for ap in assigned:
        cands = [c for c in calls
                 if c["sym"] == ap["sym"]
                 and abs(c["strike"] - ap["strike"]) < 1e-9
                 and 0 <= (c["open"] - ap["close"]).days <= 21]
        if not cands:
            continue
        c = min(cands, key=lambda c: (c["open"] - ap["close"]).days)
        tau = (c["exp"] - c["open"]).days / 365
        if tau > 0 and c["open_px"]:
            rows.append((ap, c, tau))
    lags = sorted((c["open"] - ap["close"]).days for ap, c, _ in rows)
    print(f"\n=== assignment depth via first at-basis call "
          f"(assigned puts: {len(assigned)}, usable: {len(rows)}, "
          f"median lag {median(lags)}d) ===")
    for sigma in (0.20, 0.30):
        gaps = sorted(1 - _implied_spot(c["open_px"] / c["strike"], tau, sigma, r)
                      for _, c, tau in rows)
        m = len(gaps)
        deep = sum(1 for g in gaps if g > 0.10)
        neg = sum(1 for g in gaps if g < 0)
        print(f"  implied gap below strike (sigma={sigma:.0%}): quartiles "
              f"{gaps[m // 4]:+.3f} / {gaps[m // 2]:+.3f} / {gaps[3 * m // 4]:+.3f}  "
              f"mean {sum(gaps) / m:+.3f}  >10% deep: {deep / m:.0%}  "
              f"above strike: {neg / m:.0%}")
    print("  model-predicted E[gap] = 1 - (1 - E[d|A])/k at the observed "
          "assignment rates (finding #2):")
    # The weekly put runs Monday open to Friday close. That is 5 sessions of
    # trading time but only 4 calendar days, and at this tenor the convention
    # nearly doubles tau_p, so both ends of the bracket are reported.
    for label, tau_p, p_emp in (("Mon-Fri puts (5/252 trading)", 5 / 252, 0.09),
                                ("Mon-Fri puts (4/365 calendar)", 4 / 365, 0.09),
                                ("monthly puts", 1 / 12, 0.118)):
        for sigma in (0.20, 0.30):
            # delta=0, no IV spread: measure "Q" is then the plain drift r,
            # matching the convention this diagnostic has always used.
            C = Config(p_star=p_emp, tau_p=tau_p, sigma=sigma, r=r, delta=0.0)
            k = strike(C, "Q")
            ed = expected_drop(C, "Q")
            print(f"    {label:30s} sigma={sigma:.0%}: k*={k:.3f}  E[d|A]={ed:.3f}  "
                  f"E[gap]={1 - (1 - ed) / k:+.3f}")
    # Config is parameterized by p*, so reach k = 0.95 through the p* that
    # produces it rather than re-deriving the formula outside model.py.
    C = Config(p_star=assign_prob(0.95, 1 / 12, 0.20, r), tau_p=1 / 12,
               sigma=0.20, r=r, delta=0.0)
    ed = expected_drop(C, "Q")
    print(f"    article example (k=0.95, monthly, sigma=20%): E[d|A]={ed:.3f}  "
          f"E[gap]={1 - (1 - ed) / 0.95:+.3f}  (d=0.15 would put E[gap] near +0.11)")


def dividend_report(divs, positions, stock_tx, excluded):
    """Dividend flows, with withholding and wheel attribution.

    Attribution caveat: a receipt is credited to wheel inventory when the
    reconstructed wheel position (from statement stock rows) is > 0 on the
    PAYMENT date; the entitlement actually fixes on the record date a few
    days to weeks earlier, so lots assigned or called away in between can be
    mis-bucketed. Receipts on wheel names with zero reconstructed position
    are legacy shares held from before the statement window.
    """
    wheel = {p["sym"] for p in positions} | {t[1] for t in stock_tx}

    def bucket(sym):
        return "wheel" if sym in wheel else "non-wheel"

    agg = defaultdict(lambda: defaultdict(float))
    for r in divs:
        kind = ("pil" if r["kind"] == "recv" and r["pil"]
                else "cash" if r["kind"] == "recv" else r["kind"])
        agg[bucket(r["sym"])][kind] += r["amount"]
    print(f"\n=== dividend flows ({min(r['day'] for r in divs)} .. "
          f"{max(r['day'] for r in divs)}) ===")
    for b in ("wheel", "non-wheel"):
        a = agg[b]
        gross = a["cash"] + a["pil"]
        if not gross:
            continue
        print(f"  {b:13s} gross ${gross:8,.0f} (cash {a['cash']:,.0f} "
              f"+ in-lieu {a['pil']:,.0f})  net tax {a['tax']:,.0f} "
              f"({-a['tax'] / gross:.1%})  fees {a['fee']:,.0f}  "
              f"net ${gross + a['tax'] + a['fee']:,.0f}")

    # Wheel-inventory attribution: reconstructed position on payment date.
    events = defaultdict(list)
    for day, sym, qty, _, _ in sorted(stock_tx):
        events[sym].append((day, qty))

    def held(sym, day):
        return sum(q for d, q in events[sym] if d <= day)

    per_sym = defaultdict(lambda: defaultdict(float))
    for r in divs:
        if r["sym"] not in wheel:
            continue
        key = "recv" if r["kind"] == "recv" else r["kind"]
        on_wheel = held(r["sym"], r["day"]) > 0
        per_sym[r["sym"]][key] += r["amount"]
        per_sym[r["sym"]]["recv_wheel" if on_wheel else "recv_legacy"] += (
            r["amount"] if r["kind"] == "recv" else 0)
        if r["kind"] == "recv" and on_wheel:
            per_sym[r["sym"]]["n_wheel"] += 1
    tot_wheel = sum(s["recv_wheel"] for s in per_sym.values())
    tot_legacy = sum(s["recv_legacy"] for s in per_sym.values())
    print(f"in-universe receipts on wheel inventory ${tot_wheel:,.0f} vs "
          f"legacy shares ${tot_legacy:,.0f}; by symbol (wheel part only):")
    for sym in sorted(per_sym, key=lambda s: -per_sym[s]["recv_wheel"]):
        s = per_sym[sym]
        if not s["recv_wheel"]:
            continue
        rate = -s["tax"] / s["recv"] if s["recv"] else 0
        print(f"  {sym:6s} {s['n_wheel']:2.0f} receipt rows  "
              f"gross ${s['recv_wheel']:7,.0f}  "
              f"(symbol-level tax rate {rate:.1%})")
    premium = {r: sum(p["open_px"] * 100 * p["qty"] for p in positions
                      if p["right"] == r and p["sym"] not in excluded)
               for r in "PC"}
    print(f"wheel-inventory dividends vs gross premium: "
          f"${tot_wheel:,.0f} / ${premium['P'] + premium['C']:,.0f} = "
          f"{tot_wheel / (premium['P'] + premium['C']):.1%}")


def universe_report(positions, stock_tx, excluded):
    """Print what was excluded, what remains as the universe, and what neither.

    The last part is the one that matters. `all_symbols` sees only what the
    analysis consumed — closed option positions and stock rows — so a name
    that only pays dividends, or only carries a contract that never closed, is
    in universe by EXCLUDED_LIST's default rule and invisible to the only
    report that could say so. Two such names went unnoticed for months (TODO
    IV-5) and finding them took enumerating the raw rows by hand. SYMBOLS_SEEN
    is that enumeration, kept: every symbol the statements mention, against
    every symbol the analysis reaches.
    """
    seen = all_symbols(positions, stock_tx)      # already excluded-free
    dropped = sorted(EXCLUDED_SEEN)
    print(f"\nexcluded, dropped at read ({len(dropped)} symbols, "
          f"{sum(EXCLUDED_SEEN.values())} rows): {' '.join(dropped)}")
    stale = sorted(excluded - set(EXCLUDED_SEEN))
    if stale:  # listed by hand but absent from the statements
        print(f"  listed but not traded in-window ({len(stale)}): "
              f"{' '.join(stale)}")
    unreached = sorted(set(SYMBOLS_SEEN) - seen - excluded - set(EXCLUDED_SEEN))
    detail = " ".join(
        f"{s}({','.join(f'{k}:{n}' for k, n in sorted(SYMBOLS_SEEN[s].items()))})"
        for s in unreached)
    print(f"mentioned in the raw rows ({len(SYMBOLS_SEEN)}), of which never "
          f"reached by any analysis and not excluded ({len(unreached)})"
          + (f": {detail}" if detail else ""))
    print(f"universe ({len(seen)}): {' '.join(sorted(seen))}")


def cluster_report(stock_tx, excluded):
    clusters = Counter(day for day, sym, qty, _, assigned in stock_tx
                       if qty > 0 and assigned and sym not in excluded)
    top = [(str(d), c) for d, c in clusters.most_common(6) if c > 1]
    print(f"\nassignment-day clusters (common shocks): {top}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    statements.add_through(ap)
    args = ap.parse_args()
    positions, stock_tx, divs, _live = parse(args.through)
    excluded = excluded_symbols()
    universe_report(positions, stock_tx, excluded)
    option_report(positions, excluded)
    inventory_report(stock_tx, excluded, date.today())
    cluster_report(stock_tx, excluded)
    dividend_report(divs, positions, stock_tx, excluded)
    assignment_depth_report(positions, excluded)


if __name__ == "__main__":
    main()
