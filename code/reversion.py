"""The temporary components' parameters, measured on the calibration universe (TODO III-1).

`model.Config`'s temp_idio, temp_fast and temp_slow pin what this prints, the way
`volprocess.py` pins what `volfit.py` fits. The price behind them is a permanent random walk
plus two temporary parts that decay back (Fama and French 1988); its signature is a
variance ratio below one. Under a random walk the variance of q-session returns is q times
the one-session variance; when part of each move comes back it grows more slowly, and

    VR(q)  =  1 - theta_1 - theta_2  +  sum_i theta_i (1 - phi_i^q) / (q (1 - phi_i)),

theta_i the share of a session's variance component i carries and phi_i its daily
persistence, phi = 2^(-1 / half-life).

**The returns** are those `earnings.py`'s universe holds: the 68 aristocrats, daily log
returns of the split-adjusted close, each kept while its name is in the sample, 2005 to the
window's end. Three choices, each from step 1 of `drafts/2026-12-08-transient-component.md`:

- **Net of the market.** Each name's return less its beta times the equal-weight mean of the
  universe's returns that day, because the model applies the shares to the name-specific
  part of sigma^2 only, the market part held permanent (the plan's decision A).
- **Earnings windows zeroed**, the filing day of each results 8-K and the session after: a
  move on results is news, and news is permanent. Zeroed rather than dropped, so that a
  q-session sum still spans q sessions.
- **The two crises dropped**, 2008-06 to 2009-12 and 2020, whose swings would carry the
  ratios.

The overlapping estimator of Lo and MacKinlay (1988) reads low by about q/n with n sessions
a name; each ratio is divided by 1 - q/n. The fit is least squares on a grid: shares in
steps of 0.01, half-lives from a list of round numbers of sessions. The name-specific share
is 1 - R^2 of each name on the equal-weight index of the others, averaged over names.

**The full correction.** At long horizons q/n is too little: a year's ratio reads 0.89 on a
random walk in this panel, where 1 - q/n has 0.93. `walk_ratios` is what the estimator
expects of a random walk made of the data's own daily moves, and `measure` gives the ratios
and the fit with that divided out as well. It is the second fit in the third model's appendix, there to
say how certain the pinned parameters are; the pinned ones stay on 1 - q/n.

**The market's own ratios** (`market_ratios`) are those of the S&P 500's daily total return since
1988, crises in, by the same estimator. The model keeps the market's part permanent (section 06
says why); `with_market` refits the two components to the whole return, the pinned ones on
the name-specific share of sigma^2 and the index's ratios on the rest, for section 09's reading of
what that leaves out.

    python code/reversion.py
"""

import sys
import warnings
from bisect import bisect_left
from datetime import date

import numpy as np

import earnings

QS = (2, 5, 10, 21, 42, 63, 126, 252)
CRISES = ((date(2008, 6, 1), date(2009, 12, 31)), (date(2020, 2, 1), date(2020, 12, 31)))
MIN_SESSIONS = 500
FAST_HALF_LIVES = (1, 2, 3, 5, 8, 13, 20)
SLOW_HALF_LIVES = (20, 30, 45, 63, 90, 126, 180, 250, 375, 500, 750, 1000)


def universe_matrix():
    """(names, R, E): daily log returns, one row a name and one column a session of the
    whole universe, NaN outside a name's sample and in the crises; E marks earnings windows."""
    U = earnings.load_universe()
    names = sorted(U)
    days = sorted({d for n in U.values() for d in n.series.days})
    pos = {d: i for i, d in enumerate(days)}
    R = np.full((len(names), len(days)), np.nan)
    E = np.zeros(R.shape, dtype=bool)
    for j, s in enumerate(names):
        n, prev = U[s], None
        for d in n.series.days:
            px = n.series.adj_close(d)
            if prev and px and n.in_sample(d):
                R[j, pos[d]] = np.log(px / prev)
            prev = px
        for ed in n.dates:
            k = bisect_left(days, ed)
            for kk in (k, k + 1):
                if kk < len(days):
                    E[j, kk] = True
    crisis = np.array([any(a <= d <= b for a, b in CRISES) for d in days])
    R[:, crisis] = np.nan
    return names, R, E


def residuals(R, E):
    """Each name's returns less beta times the equal-weight mean, earnings windows zeroed."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)      # a session no name holds
        mkt = np.nanmean(R, axis=0)
    out = np.full_like(R, np.nan)
    for j in range(R.shape[0]):
        ok = ~np.isnan(R[j]) & ~np.isnan(mkt)
        b = np.cov(R[j, ok], mkt[ok])[0, 1] / np.var(mkt[ok])
        out[j] = R[j] - b * mkt
    return np.where(E, 0.0, out)


def clean_rows(X):
    """The clean sessions of each name that has at least MIN_SESSIONS of them."""
    rows = [row[~np.isnan(row)] for row in X]
    return [x for x in rows if len(x) >= MIN_SESSIONS]


def raw_ratios(X, qs=QS):
    """{q: VR(q)}: the overlapping estimator per name, averaged over names, uncorrected."""
    vr = {q: [] for q in qs}
    for x in clean_rows(X):
        x = x - x.mean()
        v1 = x.var()
        c = np.cumsum(np.concatenate([[0.0], x]))
        for q in qs:
            vr[q].append((c[q:] - c[:-q]).var() / (q * v1))
    return {q: float(np.mean(vr[q])) for q in qs}


def variance_ratios(X, qs=QS):
    """`raw_ratios` with the small-sample bias divided out as 1 - q/n, n the mean sessions."""
    n_bar = float(np.mean([len(x) for x in clean_rows(X)]))
    return {q: v / (1 - q / n_bar) for q, v in raw_ratios(X, qs).items()}


def walk_ratios(X, qs=QS):
    """{q: what `raw_ratios` expects of a random walk made of X's own moves}.

    The walk keeps the size of every daily move and gives each a random sign, so E[x_i x_j]
    is zero for i != j and x_i^2 for i = j. With m = n - q + 1 overlapping windows, w_t the
    sum over window t and c_i the number of windows that hold session i,

        E[var(w)]  =  sum_i c_i x_i^2 / m  -  sum_i c_i^2 x_i^2 / m^2,

    and the daily variance's is (1/n - 1/n^2) sum_i x_i^2. Their ratio is the estimator's
    expectation but for the covariance of the two, which is under 0.0001 here. One sign
    for the whole panel's session, which keeps the names' correlation, gives the same mean.
    """
    out = {q: [] for q in qs}
    for x in clean_rows(X):
        n, x2 = len(x), x * x
        i = np.arange(n)
        for q in qs:
            m = n - q + 1
            c = np.minimum(np.minimum(i + 1, n - i), min(q, m)).astype(float)
            num = (c * x2).sum() / m - (c * c * x2).sum() / m ** 2
            out[q].append(num / (q * x2.sum() * (1 / n - 1 / n ** 2)))
    return {q: float(np.mean(out[q])) for q in qs}


def model_vr(theta1, hl1, theta2, hl2, q):
    """VR(q) of a permanent walk plus two AR(1) parts of daily shares theta_i, half-lives hl_i."""
    out = 1.0 - theta1 - theta2
    for theta, hl in ((theta1, hl1), (theta2, hl2)):
        phi = 0.5 ** (1.0 / hl)
        out += theta * (1 - phi ** q) / (q * (1 - phi))
    return out


def fit(VR):
    """(theta1, hl1, theta2, hl2, rms): least squares on the grid of the module's docstring."""
    qs = np.array(sorted(VR), dtype=float)
    want = np.array([VR[q] for q in sorted(VR)])
    t1 = np.round(np.linspace(0.0, 0.4, 41), 2)
    t2 = np.round(np.linspace(0.0, 0.6, 61), 2)

    def shape(hl):
        phi = 0.5 ** (1.0 / hl)
        return (1 - phi ** qs) / (qs * (1 - phi)) - 1.0     # VR's response to a unit share

    best = None
    for hl1 in FAST_HALF_LIVES:
        g1 = shape(hl1)
        for hl2 in SLOW_HALF_LIVES:
            g2 = shape(hl2)
            pred = 1.0 + t1[:, None, None] * g1 + t2[None, :, None] * g2
            err = ((pred - want) ** 2).sum(axis=2)
            err[t1[:, None] + t2[None, :] >= 0.95] = np.inf
            i, k = np.unravel_index(np.argmin(err), err.shape)
            if best is None or err[i, k] < best[0]:
                best = (float(err[i, k]), float(t1[i]), hl1, float(t2[k]), hl2)
    err, a, h1, b, h2 = best
    return a, h1, b, h2, (err / len(qs)) ** 0.5


def name_specific_share(R):
    """1 - R^2 of each name's returns on the equal-weight index of the others, averaged."""
    r2 = []
    for j in range(R.shape[0]):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            others = np.nanmean(np.delete(R, j, axis=0), axis=0)
        ok = ~np.isnan(R[j]) & ~np.isnan(others)
        if ok.sum() < MIN_SESSIONS:
            continue
        r2.append(np.corrcoef(R[j, ok], others[ok])[0, 1] ** 2)
    return 1.0 - float(np.mean(r2)), len(r2)


def measure():
    """Everything model.Config pins, from the cached universe."""
    names, R, E = universe_matrix()
    X = residuals(R, E)
    VR = variance_ratios(X)
    a, h1, b, h2, rms = fit(VR)
    raw, walk = raw_ratios(X), walk_ratios(X)
    full = {q: raw[q] / walk[q] for q in QS}
    fa, fh1, fb, fh2, _ = fit(full)
    idio, n = name_specific_share(R)
    return {"names": len(names), "VR": VR, "fast": (a, h1), "slow": (b, h2), "rms": rms,
            "walk": walk, "full VR": full, "full fast": (fa, fh1), "full slow": (fb, fh2),
            "idio": idio, "idio names": n}


def market_ratios(root="."):
    """{q: VR(q)} of the S&P 500's daily total return, data/market/SP500TR.csv."""
    import bxm_real
    px = bxm_real._read(bxm_real._path("spx", root), "%Y-%m-%d", "close")
    r = np.diff(np.log([px[d] for d in sorted(px)]))
    return variance_ratios(r[None, :])


def with_market(C, VR_market):
    """(temp_fast, temp_slow) for a Config whose market part comes back as VR_market says:
    fitted to the whole return's ratios, in Config's units of name-specific variance."""
    w = C.temp_idio
    whole = {q: w * model_vr(*C.temp_fast, *C.temp_slow, q) + (1 - w) * VR_market[q] for q in QS}
    a, h1, b, h2, _ = fit(whole)
    return (round(a / w, 3), float(h1)), (round(b / w, 3), float(h2))


def main():
    sys.path.insert(0, "code")
    import model
    out = measure()
    C = model.Config()
    print(f"{out['names']} names, name-specific returns, earnings windows zeroed, crises out")
    print("variance ratio  " + "  ".join(f"{q:>5d}" for q in QS))
    print("  measured      " + "  ".join(f"{out['VR'][q]:5.3f}" for q in QS))
    a, h1 = out["fast"]
    b, h2 = out["slow"]
    print("  fitted        " + "  ".join(f"{model_vr(a, h1, b, h2, q):5.3f}" for q in QS))
    print(f"fast component: {a:.0%} of a session's variance, half-life {h1} sessions"
          f"   (pinned {C.temp_fast[0]:.0%}, {C.temp_fast[1]:g})")
    print(f"slow component: {b:.0%}, half-life {h2} sessions"
          f"   (pinned {C.temp_slow[0]:.0%}, {C.temp_slow[1]:g})")
    print(f"root-mean-square error {out['rms']:.4f}")
    print("a random walk   " + "  ".join(f"{out['walk'][q]:5.3f}" for q in QS) + "   uncorrected")
    print("  corrected     " + "  ".join(f"{out['full VR'][q]:5.3f}" for q in QS) + "   the bias divided out in full")
    (a, h1), (b, h2) = out["full fast"], out["full slow"]
    print(f"  closest fit: fast {a:.0%} with a half-life of {h1} sessions, slow {b:.0%} with one of {h2}")
    print(f"name-specific share of sigma^2, 1 - R^2 over {out['idio names']} names: "
          f"{out['idio']:.3f}   (pinned {C.temp_idio:.3f})")
    try:
        VR = market_ratios()
    except FileNotFoundError:
        print("the S&P 500's own ratios: skipped, data/market/SP500TR.csv is not there "
              "(bxm_real.py says how to build it)")
        return
    fast, slow = with_market(C, VR)
    print("the S&P 500 since 1988  " + "  ".join(f"{VR[q]:5.3f}" for q in QS))
    print(f"  with them in the market's part: temp_fast = {fast}, temp_slow = {slow}")


if __name__ == "__main__":
    main()
