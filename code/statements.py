"""The live account's trades and dividends, read from IBKR-to-Xero's store.

IBKR-to-Xero (https://github.com/skoulik/IBKR-to-Xero) fetches the account's
Flex reports from Interactive Brokers into an encrypted store on the operator's
computer, and `ibkr_to_xero.reading` hands its records to another program.
Nothing of the account is in this repository, and the scripts that call this
module run only where the store is. They read it and never change it.

`read()` is the whole interface: the record's option, share and dividend rows
and its corporate actions, in time order, as `analyze_statement.parse` wants
them. Excluding names, folding renamed tickers and matching opens to closes are
`parse`'s business, not this module's.

**The day of a trade is New York's.** IBKR stamps this account in Sydney time,
fourteen to sixteen hours ahead, so most of a US session carries the next day's
date. Every stamp is converted: an executed trade lands on its session, and an
expiry or an assignment, stamped early the next morning, on the contract's own
expiry date. `report_date` is no substitute, since an expiry can be reported on
the next business day. Until 2027-01-02 the record was read from CSV exports
that carried the Sydney date alone, and the first half hour of a session
between April and October came out a day early, a Monday sale on the Friday
before (drafts/tranche-record.md, 2027-01-02).

**The record starts on 2025-05-02** (RECORD_START). The store reaches further
back, and those trades stay out: the strategy's rules were different in them.

Every script that reads the account takes `--through DATE`: the account as it
was known at the end of that day, by the date IBKR reported each row. It is how
an earlier tranche's figures are reproduced.
"""

import re
import sys
import time
from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

# The first day the record covers. The operator's rules were different before it
# (Sergei, 2027-01-02, decided before any figure was run on the earlier trades).
RECORD_START = date(2025, 5, 2)

# The time zone IBKR stamps this account's rows in, and the one a US trade's day
# is read in.
ACCOUNT_ZONE, MARKET_ZONE = ZoneInfo("Australia/Sydney"), ZoneInfo("America/New_York")

CURRENCY = "USD"

# The tranches of the record, each by the last day IBKR had reported when it was
# ingested. The first eight carry the names of the CSV files they arrived in,
# which drafts/tranche-record.md uses; a new one is named for its month. Add a
# line at each ingest.
TRANCHES = (
    ("USD", date(2026, 5, 1)),
    ("USD1", date(2026, 7, 9)),
    ("USD2", date(2026, 7, 30)),
    ("USD3", date(2026, 8, 31)),
    ("USD4", date(2026, 9, 29)),
    ("USD5", date(2026, 10, 30)),
    ("USD6", date(2026, 11, 30)),
    ("USD7", date(2026, 12, 31)),
)

# How long to wait for a store another window or script is reading.
BUSY_SECONDS = 60

OPTION = re.compile(r"^(\S+) (\d{2}[A-Z]{3}\d{2}) ([\d.]+) ([PC])$")
# "ZTS(US98978V1035) CASH DIVIDEND USD 0.53 PER SHARE - US TAX"; the space is
# optional: "TRI (CA...)".
SECURITY = re.compile(r"^(\S+?) ?\((\S+)\) (.*)$")
PER_SHARE = re.compile(r"USD ([\d.]+) per Share", re.I)
TAX_COUNTRY = re.compile(r"- ([A-Z]{2}) Tax$", re.I)


@dataclass(frozen=True)
class Option:
    """One order on one contract: qty is negative for a sale, which in this
    account always opens, and positive for what ends a position."""

    day: date
    sym: str
    exp: date
    strike: float
    right: str                # "P" or "C"
    qty: int
    px: float
    comm: float               # negative when charged
    how: str                  # "expired", "assigned", or "" for a trade


@dataclass(frozen=True)
class Shares:
    day: date
    sym: str
    qty: int
    px: float
    assigned: bool


@dataclass(frozen=True)
class Dividend:
    """A receipt, a withholding or a fee on one: signed, and both signs occur in
    the withholdings, a correction refunding what an earlier row withheld."""

    day: date
    sym: str
    kind: str                 # "recv", "tax" or "fee"
    amount: float
    country: str              # the taxing country's code, or None
    pil: bool                 # paid in lieu, on shares lent out
    per_share: float          # None where the row does not say


@dataclass(frozen=True)
class Record:
    last: date                # the last day IBKR had reported
    options: list
    shares: list
    dividends: list
    actions: list             # the symbol each corporate action names
    unread: list              # [(symbol, text)] of cash rows naming a security


def read(through=None):
    """The record from RECORD_START, as known at the end of `through` or of the
    stored data. Exits with a plain message where there is no store to read."""
    account = _account()
    last = min(through, account.last) if through else account.last
    options, shares, dividends, actions, unread = [], [], [], [], []

    for t in account.trades:
        kind = t.asset_class.value
        day = _market_day(t.when)
        if (t.currency != CURRENCY or kind not in ("OPTION", "STOCK")
                or day < RECORD_START or t.report_date > last):
            continue
        how = ("expired" if "Ep" in t.codes
               else "assigned" if "A" in t.codes else "")
        px, comm = float(t.price or 0), float(t.commission)
        if kind == "STOCK":
            shares.append(Shares(day, t.symbol, _whole(t), px, how == "assigned"))
            continue
        m = OPTION.match(t.symbol)
        if not m or (t.quantity < 0) != ("O" in t.codes):
            raise ValueError(f"an option trade this reader does not know: "
                             f"{t.symbol} {t.quantity} {sorted(t.codes)}")
        options.append(Option(
            day, m[1], datetime.strptime(m[2], "%d%b%y").date(), float(m[3]),
            m[4], _whole(t), px, comm, how))

    for c in account.cash_txns:
        m = SECURITY.match(c.description)
        if (c.currency != CURRENCY or not m or c.report_date > last
                or c.report_date < RECORD_START):
            continue                   # interest, fees and transfers name none
        sym, rest = m[1], m[3]
        if "dividend" not in rest.lower():
            unread.append((sym, c.description))
            continue
        kind = {"Dividends": "recv", "Withholding Tax": "tax"}.get(c.kind.value, "fee")
        tax, per_share = TAX_COUNTRY.search(rest), PER_SHARE.search(rest)
        # The row's own date is Sydney's, a day after the payment's; the report
        # date is the payment's, except on a correction, reported weeks later.
        dividends.append(Dividend(
            min(c.date, c.report_date), sym, kind, float(c.amount),
            tax[1].upper() if tax else None, "in lieu" in rest.lower(),
            float(per_share[1]) if per_share else None))

    for a in account.corporate_actions:
        m = SECURITY.match(a.description)
        if m and a.currency == CURRENCY and RECORD_START <= a.report_date <= last:
            actions.append(m[1])
    return Record(last, options, shares, dividends, actions, unread)


def windows(last):
    """[(name, start, end)]: one contiguous window per tranche up to `last`.

    Each runs from the previous tranche's end to its own, so they tile the
    record and every day of market history is counted once. Days stored past the
    last listed tranche make a window of their own, named for what it is.
    """
    out, start = [], RECORD_START
    for name, end in TRANCHES:
        if end <= last:
            out.append((name, start, end))
            start = end
    if start < last:
        out.append(("not in TRANCHES", start, last))
    return out


def symbols():
    """Every symbol the record trades, excluded and legacy names included: the
    superset of names `prices.py` fetches."""
    record = read()
    return sorted({r.sym for r in record.options + record.shares})


def add_through(parser):
    """Give a script's argument parser `--through DATE`."""
    parser.add_argument(
        "--through", type=date.fromisoformat, metavar="DATE",
        help="the account as known at the end of this day (YYYY-MM-DD), by "
             "IBKR's report dates; the default is everything stored")


def _market_day(stamp):
    return stamp.replace(tzinfo=ACCOUNT_ZONE).astimezone(MARKET_ZONE).date()


def _whole(trade):
    n = int(trade.quantity)
    if n != trade.quantity:
        raise ValueError(f"a fraction of a share or contract: {trade.symbol} "
                         f"{trade.quantity}")
    return n


def _account():
    try:
        from ibkr_to_xero.database import DatabaseError
        from ibkr_to_xero.reading import read_account
        from ibkr_to_xero.store import StoreBusy, StoreError
    except ImportError as error:
        sys.exit(f"the live account is read through IBKR-to-Xero, which is not "
                 f"installed here ({error})")
    until = time.monotonic() + BUSY_SECONDS
    while True:
        try:
            return read_account()
        except StoreBusy as error:
            # Scripts run side by side each hold the store for a moment.
            if time.monotonic() > until:
                sys.exit(f"the live account's store is in use: {error}")
            time.sleep(0.2)
        except (StoreError, DatabaseError) as error:
            sys.exit(f"the live account's store cannot be read here: {error}")
