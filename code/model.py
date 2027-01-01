"""The article's analytic core: the wheel as a first-passage problem in depth.

One derivation chain, parameterized by the price drift m.  A lot's depth
x = ln(K_c/S) is, on the call grid, a Gaussian random walk with per-period
drift -nu*tau_c and volatility sigma*sqrt(tau_c), where

    nu = m - sigma^2/2,

and the lot leaves inventory at the first grid point with x <= 0.  A
"measure" is a value of m: the P-world uses (mu - delta, sigma_RV), the
Q-world uses (r - delta, sigma_IV).  Both are self-consistent worlds; the
same code computes either.

From the walk everything else follows:

  entry law for x0  ->  survival sequence S_j = P(J > j)  ->  E[T] = tau_c*E[J]
  ->  Little's law E[I] = lambda*E[T]  ->  the stationary depth census
  ->  income and capital as integrals against that census.

Two stability criteria fall out, and they are different:

  * lot count:  nu > 0            (depths mean-revert; otherwise lots are
                                   trapped forever with positive probability)
  * capital:    m > sigma^2       (a lot's basis relative to *current* spot
                                   is e^x, and E[1/S_t] must decay; equivalently
                                   the killed walk's tail exponent 2nu/sigma^2
                                   must exceed 1)

A third failure mode arrives with working capital, and it is the only fast
one: an account carrying shares on borrowed money is liquidated the first time
the price crosses a barrier fixed by its leverage.  That is a first passage
governed by the same tail exponent 2nu/sigma^2, and the closed forms for it
sit in their own block near the end of this file.  They are inert at the
defaults -- gamma_s = 1, A = inf -- which is the unconstrained operator every
figure in Parts I and II reports.

Numerics: finite-horizon quantities come from occupation() on a near grid
(x_max = 4), Richardson-extrapolated from h = 0.01 and 0.005 (TODO II-32): a
single grid starts every lot on cells as wide as its typical entry depth and
reads E[x0] 1.58% where the closed form says 1.55%.  The stationary ones come
from stationary(), which extrapolates two grids for the same reason, a
single one biasing E[T] upward by O(h^2) accumulated over the whole tail.
The census's functionals -- its shares, the betas, the book delta -- are
extrapolated as figures, the two grids' cells not being the same cells.
`code/mc_holding.py` is the grid-free check on both.

Stdlib only -- with one optional accelerator.  The whole runtime of this
project is DepthWalk.step(), a convolution of a 400-cell density with a
69-point kernel, run for thousands of periods.  If numpy is importable it
does that convolution instead of the Python loop; the pure-Python path is
kept as the reference and is used verbatim when numpy is absent.  The two
agree to floating-point noise, which verify_examples.py checks.

Run:  python code/model.py

The sensitivity sweep re-solves the walk once per parameter cell and is most
of the runtime; --no-sweep skips it.
"""

import argparse
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field, replace
from math import ceil, cos, exp, floor, log, pi, sqrt
from statistics import NormalDist


def available_workers():
    """The processes a pool may take: WHEEL_WORKERS when it is set, otherwise nine tenths
    of the machine's cores, a tenth being left for other work (Sergei, 2026-12-08)."""
    env = int(os.environ.get("WHEEL_WORKERS", 0))
    return env if env > 0 else max(1, (os.cpu_count() or 1) * 9 // 10)


# numpy's linear algebra threads, under the same cap.  Read when numpy is first imported,
# so a script that imports numpy before this module keeps its own.
_BLAS_VARS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
for _v in _BLAS_VARS:
    os.environ.setdefault(_v, str(available_workers()))

try:                                   # optional accelerator, see module docstring
    import numpy as _np
except ImportError:                    # pragma: no cover - the stdlib fallback
    _np = None


def pmap(fn, jobs, workers=None):
    """Map fn over independent jobs, in parallel when that pays.

    Every sweep in this project is a list of *independent* configurations, each
    of which runs its own killed walk: embarrassingly parallel.  `fn` must be a
    module-level function and the jobs picklable, since Windows spawns fresh
    interpreters.  Set WHEEL_WORKERS=1 to force the serial path (for profiling,
    or inside a worker -- pmap is only ever called from top-level code, never
    from a job, because nested pools deadlock more than they help).
    """
    jobs = list(jobs)
    if workers is None:
        workers = available_workers()
    workers = min(workers, len(jobs))
    if workers <= 1:
        return [fn(j) for j in jobs]
    # Each worker's numpy threads take its share of the cap, so the pool as a whole stays
    # inside available_workers(); the workers inherit the setting when they start.
    saved = {v: os.environ.get(v) for v in _BLAS_VARS}
    for v in _BLAS_VARS:
        os.environ[v] = str(max(1, available_workers() // workers))
    try:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            return list(ex.map(fn, jobs))
    finally:
        for v, val in saved.items():
            if val is None:
                os.environ.pop(v, None)
            else:
                os.environ[v] = val

N = NormalDist().cdf
Ninv = NormalDist().inv_cdf

BETA = 0.5826  # -zeta(1/2)/sqrt(2*pi), the limiting expected overshoot

# zeta(1/2 - r) for r = 0, 1, 2: the coefficients of Janssen & van
# Leeuwaarden's series (see trapped_zero_depth).  Successive terms carry
# (-theta^2/2)^r and theta < 0.04 at anything the article runs, so r = 1 is
# already worth 4e-5 of the leading term and r = 2 worth 1e-9.  BETA is
# -ZETA_HALF[0]/sqrt(2*pi) to the four decimals it is quoted at.
ZETA_HALF = (-1.4603545088095868, -0.20788622497735458, -0.025485201889833)


def phi(z):
    return exp(-z * z / 2) / sqrt(2 * pi)


def normal_density(y, mu_y, sigma_y):
    """Density of a normal with mean mu_y and spread sigma_y, section 05's
    eq:normal.

    Written out from the exponential rather than as phi((y-mu)/sigma)/sigma
    ON PURPOSE.  The article's claim is that those two are the same thing --
    standardization plus the 1/sigma Jacobian -- and `entry_normal.py` checks
    it.  Defining this one in terms of the other would make that check
    incapable of failing.
    """
    if sigma_y <= 0:
        raise ValueError(f"sigma_y must be positive, got {sigma_y}")
    return exp(-((y - mu_y) ** 2) / (2 * sigma_y**2)) / (sigma_y * sqrt(2 * pi))


# ----------------------------------------------------------------------
# Primitives.  Probabilities take a price drift m and are evaluated in
# whichever world m names.  Prices are quotes: they take r and delta
# SEPARATELY, at the implied volatility, and never take m.  The two rates do
# combine into the drift r - delta inside d1 and d2, but they also discount
# the two legs on their own -- k*e^(-r*tau) and e^(-delta*tau) -- so a price
# is not a function of r - delta alone.  Holding r - delta fixed at 2.5% and
# moving (r, delta) from (5.0, 2.5) to (2.5, 0) moves a weekly put's premium
# in the sixth decimal.  Section 05 said "priced at r - delta" until
# 2026-08-07, which is the misreading this comment now exists to prevent.
# ----------------------------------------------------------------------

def d2(k, tau, sigma, m):
    """Black-Scholes d2 for strike fraction k = K/S under price drift m."""
    return (-log(k) + (m - sigma**2 / 2) * tau) / (sigma * sqrt(tau))


def assign_prob(k, tau_p, sigma, m):
    """Probability the put finishes in the money: p = N(-d2)."""
    return N(-d2(k, tau_p, sigma, m))


def k_star_drift(p_target, tau_p, sigma, m):
    """Strike fraction delivering assignment probability p_target."""
    return exp(Ninv(p_target) * sigma * sqrt(tau_p) + (m - sigma**2 / 2) * tau_p)


def bs_put(k, tau, sigma, r, delta=0.0):
    """European put price as a fraction of spot (S0 = 1).  A quote."""
    _d2 = d2(k, tau, sigma, r - delta)
    _d1 = _d2 + sigma * sqrt(tau)
    return k * exp(-r * tau) * N(-_d2) - exp(-delta * tau) * N(-_d1)


def bs_call(s, k, tau, sigma, r, delta=0.0):
    """European call price; s and k as fractions of S0.  A quote."""
    _d1 = (log(s / k) + (r - delta + sigma**2 / 2) * tau) / (sigma * sqrt(tau))
    _d2 = _d1 - sigma * sqrt(tau)
    return s * exp(-delta * tau) * N(_d1) - k * exp(-r * tau) * N(_d2)


def implied_vol(premium, k, tau, r, delta=0.0, right="P", lo=1e-4, hi=5.0,
                iters=80):
    """Section 05's eq:iv: the sigma at which bs_put/bs_call returns `premium`.

    This is the definition of implied volatility, and it is a definition by
    inversion -- the price is the datum and the volatility is read back out of
    it.  There is no simple formula for it in general; bisection is what the
    article means by "trying values until the price fits".  (At the money
    forward the price does collapse to something invertible in closed form,
    which is where the rule of thumb that an at-the-money option costs about
    0.4*sigma*sqrt(tau) comes from.  Nothing here needs that case, so nothing
    here special-cases it.)

    Monotone in sigma, so bisection cannot miss; 80 halvings of [1e-4, 5]
    lands well inside double precision.  Returns None when the premium is
    outside what any sigma in range can produce, which is what a bad or stale
    quote looks like.

    NOTE: `iv_panel.py` carries its own copy of this inversion, which predates
    this one and feeds section 09's live figures.  See TODO INF-8: that copy
    should delegate here once section 09 is being worked on, and not before,
    since the two must be shown to agree before any live figure moves.
    """
    def price(sig):
        return (bs_put(k, tau, sig, r, delta) if right == "P"
                else bs_call(1.0, k, tau, sig, r, delta))

    if not price(lo) <= premium <= price(hi):
        return None
    for _ in range(iters):
        mid = (lo + hi) / 2
        if price(mid) < premium:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ----------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------

@dataclass
class Config:
    """Strategy and market parameters.  Defaults = the Standard regime.

    The working-capital block is inert at its defaults, and deliberately so:
    an operator who pays for shares in full (gamma_s = 1), has unlimited
    equity (A = inf) and borrows at the risk-free rate (fin_spread = 0) never
    has a put blocked and never receives a margin call.  That operator is the
    one every figure in Parts I and II reports, so the defaults reproduce the
    unconstrained model exactly and the constrained one is a departure from
    them.  Nothing above the "Working capital" block below reads these fields.
    """

    p_star: float = 0.20       # strike policy: assignment probability per put
    tau_p: float = 1 / 52      # put tenor: one week, the live-account cadence
    n: int = 4                 # tau_c = n * tau_p = 4 weeks, the "monthly" call
    cadence: float = None      # T >= tau_p; None -> T = tau_p
    r: float = 0.05
    mu: float = 0.10           # TOTAL expected return; price drifts at mu - delta
    sigma: float = 0.20        # realized volatility
    delta: float = 0.025       # gross dividend yield
    withhold: float = 0.15
    iv_spread: float = 0.0     # sigma_IV = sigma + spread (0 = no vol risk premium)
    vol: str = "constant"      # "constant", or the fitted process: "factors" (the two
                               # volatility factors alone), "jumps" (with the jumps and
                               # their kick), "fitted" (with earnings too) -- the lattice
                               # walk (code/lattice.py), numpy only
    vol_hs: float = 0.1        # the lattice's h_slow spacing (decision 2; 0.05 its fallback)
    vol_hf: float = 0.1        # ... and h_fast's
    temp: str = "none"         # "none", or "fitted": a price that partly comes back, two
                               # temporary components on the name-specific part of sigma^2
                               # (drafts/2026-12-08-model-temporary-components-plan.md),
                               # the real world only; numpy only
    temp_idio: float = 0.678   # the name-specific share of sigma^2, 1 - R^2 on the index
    temp_fast: tuple = (0.140, 5.0)    # (share of daily name-specific variance, half-life
    temp_slow: tuple = (0.150, 63.0)   #  in sessions): the calibration universe's fit
    gamma_p: float = 0.20      # margin fraction required against a short put
    # -- working capital.  Initial and maintenance requirements are one
    # parameter each, deliberately: the difference is small next to the
    # question of whether the account survives at all.
    gamma_s: float = 1.0       # equity fraction required against held shares:
                               # 1.00 fully paid, 0.50 Reg T, 0.25 portfolio
                               # margin, 0.15 aggressive PM
    equity: float = float("inf")   # A, account equity in share prices (one
                                   # unit = one share at today's spot)
    u_star: float = 1.0        # utilization at which the operator stops
                               # selling puts; u* = 1 runs to the broker's
                               # own limit, where L = 1/gamma_s
    fin_spread: float = 0.0    # r_b - r, charged on a debit balance
    draw: float = None         # cash withdrawn per year, in share prices;
                               # negative deposits.  None = the policy that
                               # holds the debit flat (see debit_growth)
    label: str = "Standard"

    tau_c: float = field(init=False)
    delta_net: float = field(init=False)
    sigma_iv: float = field(init=False)
    r_b: float = field(init=False)

    def __post_init__(self):
        if self.cadence is None:
            self.cadence = self.tau_p
        self.tau_c = self.n * self.tau_p
        self.delta_net = self.delta * (1 - self.withhold)
        self.sigma_iv = self.sigma + self.iv_spread
        self.r_b = self.r + self.fin_spread

    def world(self, measure):
        """(price drift m, dynamics volatility) of the chosen world."""
        if measure == "P":
            return self.mu - self.delta, self.sigma
        if measure == "Q":
            return self.r - self.delta, self.sigma_iv
        raise ValueError(f"unknown measure {measure!r}")


# ----------------------------------------------------------------------
# Entry: strike policy and the law of the entry depth
# ----------------------------------------------------------------------

def strike(C, measure):
    """Strike fraction k* delivering assignment probability p* in `measure`."""
    if _temp_on(C, measure):
        return _temp_put(C)["k"]
    m, s = C.world(measure)
    return k_star_drift(C.p_star, C.tau_p, s, m)


def entry_law(C, measure):
    """Law of the entry depth x0 = ln(K/S') given assignment.

    z = ln(S_T/S0) ~ Normal((m - s^2/2) tau_p, s^2 tau_p) conditioned on
    z < ln k; x0 = ln k - z > 0.  By construction of k* the conditioning
    event has probability exactly p*.

    Returns (k, realized assignment prob, E[x0], density of x0).
    """
    if _temp_on(C, measure):
        return _temp_put(C)["law"]
    m, s = C.world(measure)
    k = strike(C, measure)
    mean_z = (m - s**2 / 2) * C.tau_p
    sd_z = s * sqrt(C.tau_p)
    alpha = (log(k) - mean_z) / sd_z            # = Ninv(p*) by construction
    Z = N(alpha)
    mean_x0 = log(k) - mean_z + sd_z * phi(alpha) / Z

    def dens(x):
        return phi((log(k) - x - mean_z) / sd_z) / (sd_z * Z) if x > 0 else 0.0

    return k, Z, mean_x0, dens


def entry_mean(C, measure):
    """eq:x0-mean: E[x0] in closed form -- one period's move times a factor
    the strike dial alone decides.

    No drift appears.  k* absorbs it (eq:kstar sets the strike to deliver
    p* whatever m is), so alpha is Ninv(p*) exactly and m cancels out of
    the conditional mean.  Two worlds differing only in drift therefore
    agree on this number exactly, not approximately -- which is what
    examples/entry_depth.py checks by differencing this against
    entry_law's own expression, computed from the actual strike and drift.
    """
    if _temp_on(C, measure):
        return _temp_put(C)["x0"]
    _, s = C.world(measure)
    sd = s * sqrt(C.tau_p)
    alpha = Ninv(C.p_star)
    return sd * (alpha + phi(alpha) / C.p_star)


def entry_median(C, measure):
    """Median entry depth, the companion to entry_mean's average.

    x0 = sd (Ninv(p*) - Z) conditioned on Z < Ninv(p*), so P(x0 <= x) is
    (N(a) - N(a - x/sd)) / p* with a = Ninv(p*).  Setting that to a half
    puts N(a - x/sd) at p*/2, and

        median  =  sigma sqrt(tau_p) (Ninv(p*) - Ninv(p*/2))

    One period's move times a factor the dial alone decides, exactly as
    eq:x0-mean is, and drift-free for the same reason -- the conditional
    law of x0 knows only p* and sigma sqrt(tau_p).  It sits below the mean
    because the conditional law is a bell curve's tail: most assignments
    are shallow and the occasional deep one carries the average out.
    """
    if _temp_on(C, measure):
        return _temp_put(C)["x0 median"]
    _, s = C.world(measure)
    return s * sqrt(C.tau_p) * (Ninv(C.p_star) - Ninv(C.p_star / 2))


def entry_basis_ratio(C, measure):
    """E[e^x0 | assignment] = E[K/S'], the strike paid per unit of the price
    it was paid against — the immediate mark loss factor at acquisition."""
    if _temp_on(C, measure):
        return _temp_put(C)["basis ratio"]
    m, s = C.world(measure)
    k = strike(C, measure)
    mean_z = (m - s**2 / 2) * C.tau_p
    sd_z = s * sqrt(C.tau_p)
    alpha = (log(k) - mean_z) / sd_z
    return k * exp(-mean_z + sd_z**2 / 2) * N(alpha + sd_z) / N(alpha)


def entry_depth_factor(C, measure):
    """E[e^-x0 | assignment], the second factor of eq:fall-split.

    The fall from the price the put was written at is two steps,
    S_T/S0 = k* e^-x0: the strike's own distance out of the money, then the
    depth below it.  This is the second, and it carries no drift -- x0 is
    measured from the strike, and k* is where the drift went.  That is why
    E[x0] has no m in it while eq:d-mean, measured from the far side of the
    strike, does.

    Same truncated-lognormal shape as `entry_basis_ratio` with the sign of
    the exponent flipped, so the two are independent enough that a slip in
    either shows.  Multiplying by k* must return 1 - expected_drop;
    examples/entry_depth.py asserts that it does.
    """
    if _temp_on(C, measure):
        return _temp_put(C)["depth factor"]
    m, s = C.world(measure)
    k = strike(C, measure)
    mean_z = (m - s**2 / 2) * C.tau_p
    sd_z = s * sqrt(C.tau_p)
    alpha = (log(k) - mean_z) / sd_z
    return exp(mean_z + sd_z**2 / 2) * N(alpha - sd_z) / (k * N(alpha))


def expected_drop(C, measure):
    """E[d | assignment], the fractional drop from the pre-assignment price."""
    if _temp_on(C, measure):
        return _temp_put(C)["d"]
    m, s = C.world(measure)
    k = strike(C, measure)
    _d2 = d2(k, C.tau_p, s, m)
    _d1 = _d2 + s * sqrt(C.tau_p)
    return 1 - exp(m * C.tau_p) * N(-_d1) / N(-_d2)


def entry_mark_loss(C, measure):
    """E[(K - S')/S | assignment]: the mark loss at acquisition, per lot.

    The strike paid less what the shares are worth on the day, measured
    against the price S the put was sold at -- the capital the period started
    with, as every flow in the economic ledger is (TODO II-34).  Since
    S'/S = 1 - d, it is k* - (1 - E[d]), and needs nothing beyond
    `expected_drop`.  Per put sold it is E[(k - R')^+], an undiscounted
    Black-Scholes put at the world's own drift.

    `entry_basis_ratio` - 1 is the same loss measured against S' instead,
    which is larger by the factor S/S'; it is what the ledger booked before
    2026-11-06.
    """
    return strike(C, measure) - 1.0 + expected_drop(C, measure)


def screen_prob(C, measure):
    """N(-d2) at the policy's strike, read in the pricing world.

    What a broker's screen calls the probability of assignment, and what
    practitioners quote to each other.  It is the same strike the policy
    picked in `measure`, priced under Q -- so it differs from p* by the
    asset's Sharpe ratio over the tenor, and by nothing else.
    """
    m, s = C.world("Q")
    return assign_prob(strike(C, measure), C.tau_p, s, m)


def screen_gap(C, in_prob=False):
    """The distance between the two worlds at the same strike.

    The drifts differ by mu - r, so over one tenor the d2 argument shifts by
    the asset's Sharpe ratio times sqrt(tau_p):

        gap_z  =  (mu - r) * sqrt(tau_p) / sigma

    That is a shift in *d2 units*, not in probability.  Converting back is
    exact and needs no approximation, because -d2 in the real world IS
    N^-1(p*) by construction of the dial, so section 05's eq:gap-prob is

        gap_p  =  N( N^-1(p*) + gap_z )  -  p*

    which reproduces screen_prob() - p* to machine precision.  This returned
    the LINEARIZATION phi(N^-1(p*)) * gap_z until 2026-08-07 -- 0.003882
    against the true 0.003905, agreeing only because the article rounds to
    0.0039, while `entry_strike.py` printed the exact p_screen and p_real two
    lines above it.  The linearization is still the useful thing to say in
    prose, because phi(N^-1(p*)) is the height of the bell curve where the
    strike sits and that is WHY the probability gap depends on the strike
    while the d2 gap does not.  It is not the useful thing to return.

    EXACT ONLY AT sigma_IV = sigma, which is the article's standing assumption.
    The derivation subtracts d2 at the two drifts and needs the sigma^2/2 terms
    and the sigma in the denominator to cancel, which they do only when both
    worlds carry the same volatility -- and world("Q") returns sigma_iv while
    world("P") returns sigma.  At iv_spread = 0.03 the true d2 gap is 0.1257
    against the 0.0139 this returns.  The function implements section 05's
    displayed formula rather than the true difference, deliberately: it is what
    eq:screen-gap backs.  A reader varying --iv-spread should know it stops
    describing the other numbers on the page.
    """
    gap_z = (C.mu - C.r) * sqrt(C.tau_p) / C.sigma
    if not in_prob:
        return gap_z
    return N(Ninv(C.p_star) + gap_z) - C.p_star


def put_delta(C, measure):
    """The short put's delta magnitude, e^(-delta*tau_p) * N(-d1).

    What a broker's screen usually shows instead of screen_prob.  Close to it
    for short tenors, and not the same.

    The dividend discount is the stock leg of the replicating portfolio: the
    option's holder collects no dividends, so hedging one share of expiry
    exposure takes only e^(-delta*tau) shares today.  Dropping it gives the
    textbook delta = N(-d1), which is exact only at delta = 0.  That shorthand
    was here until 2026-08-07 and is worth 0.05% at the running example -- but
    9.5% at a two-year tenor on a 5% yielder, and this is a function readers
    drive to their own parameters.  `entry_pricing.py` checks it against a
    numerical derivative of the price rather than against the formula.
    """
    m, s = C.world("Q")
    k = strike(C, measure)
    d1 = d2(k, C.tau_p, s, m) + s * sqrt(C.tau_p)
    return exp(-C.delta * C.tau_p) * N(-d1)


def grid_tax(C, measure):
    """beta*sigma*sqrt(tau_c), Siegmund's correction.

    A lot may only leave when a call expires, so the walk is sampled on the
    call grid rather than acted on continuously.  By the time a crossing
    counts the walk is typically already past zero, and this is the size of
    that excess -- the depth a lot must climb past purely to be standing on
    the right side on the right day.  Nothing here shifts the exit level:
    occupation() absorbs at x <= 0 throughout, and the shifted barrier
    belongs to the Siegmund/BGK closed form rather than to the walk.
    """
    _, s = C.world(measure)
    return BETA * s * sqrt(C.tau_c)


def barrier_distance(C, measure):
    """E[x0] / (sigma*sqrt(tau_c)): how far a fresh lot sits from its exit,
    measured in the only unit the walk has -- one call period's step.

    This is the b that BETA's own asymptotics run in, and the article sits at
    0.28 of a step.  Note what it does not contain: E[x0] and the step both
    scale with sigma, so b is independent of volatility, and b = 0.5582/sqrt(n)
    falls as calls outrun puts.  The one lever that makes the grid tax matter
    is the same lever that makes BETA's far-barrier limit less appropriate.
    """
    _, s = C.world(measure)
    _, _, mean_x0, _ = entry_law(C, measure)
    return mean_x0 / (s * sqrt(C.tau_c))


def overshoot_wald(C, measure, occ):
    """What the call grid actually charges, from Wald's identity.

    A lot exits at the first grid point with x <= 0, so

        E[W] = ( E[x0] + E[overshoot] ) / nu

    holds exactly, the overshoot being how far past zero the depth stands when
    the walk is finally looked at.  eq:holding-siegmund substitutes BETA for
    that overshoot.  BETA is its b -> infinity limit, and the article applies
    it at b = 0.28 (barrier_distance), where the true overshoot is larger --
    so running the identity backwards off an exact E[W] recovers the overshoot
    the model is really paying, with nothing simulated and no constant assumed.

    Returns that overshoot in units of one period's step, the tax in depth
    units, its multiple over the entry depth (section 07's headline ratio) and
    the entry's share of the hole a lot must climb.  `far` and `near` are the
    two published constants that bracket it, with the E[W] each implies:
    rho(theta) = BETA + theta/4 is the far-barrier expansion, and the mean
    first ladder height E_theta S_tau = e^(BETA*theta)/sqrt(2) is the overshoot
    of a barrier the walk starts *on* -- b = 0 rather than b = infinity.  Both
    are Chang & Peres; the article's b sits between them and so does its E[W].
    """
    _, s = C.world(measure)
    _, _, mean_x0, _ = entry_law(C, measure)
    nu, sc = occ["nu"], s * sqrt(C.tau_c)
    theta = nu * sqrt(C.tau_c) / s              # drift per step, in step units
    EW = occ["E[J]"] * C.tau_c
    shot = (nu * EW - mean_x0) / sc if nu > 0 else float("nan")
    far, near = BETA + theta / 4, exp(BETA * theta) / sqrt(2)
    return {
        "overshoot": shot, "tax": shot * sc, "b": mean_x0 / sc, "theta": theta,
        "ratio": shot * sc / mean_x0,
        "entry_share": mean_x0 / (mean_x0 + shot * sc),
        "far": far, "near": near,
        "E[T]_far": (mean_x0 + far * sc) / nu if nu > 0 else float("inf"),
        "E[T]_near": (mean_x0 + near * sc) / nu if nu > 0 else float("inf"),
    }


def median_periods(occ):
    """The first period with S_j < 1/2: the median lifetime, in call periods.

    None if the survival curve never crosses a half, which happens when a
    fixed fraction of lots is trapped (see trapped_fraction).
    """
    return next((j for j, s in enumerate(occ["surv"]) if s < 0.5), None)


def account_record(C, surv, years):
    """What an account `years` old shows of its lots' holding times, in expectation.

    One lot for every put date, each on the survival sequence `surv`, and each followed
    only until today: a lot of age a has completed floor(a/tau_c) calls.  Returns, as
    shares of all the lots bought,

        ended[i], left[i]   the lots whose call i+1 has expired, and those that left at it
        closed              the lots that have left
        mean, median        the holding time of those lots alone, in years and in calls

    `kaplan_meier(left, ended)` turns the first two back into `surv`; the mean and the
    median of the closed lots do not.  It is the shares of an average account: the lots
    of one stock share a price path, which moves an account's own counts, not these.
    """
    n = int(years / C.cadence + 1e-9)
    done = [int((years - k * C.cadence) / C.tau_c + 1e-9) for k in range(1, n + 1)]
    ended, left = [], []
    for i in range(max(done)):
        reached = sum(1 for d in done if d > i) / n
        ended.append(reached * surv[i])
        left.append(reached * (surv[i] - surv[i + 1]))
    closed = sum(left)
    c, median = 0.0, None
    for i, v in enumerate(left):
        c += v
        if c >= closed / 2:
            median = i + 1
            break
    mean = C.tau_c * sum((i + 1) * v for i, v in enumerate(left)) / closed
    return {"ended": ended, "left": left, "closed": closed, "mean": mean, "median": median}


def kaplan_meier(left, ended):
    """S_1, S_2, ... from the lots that left at each call and those it ended for:
    S_j = prod_{i <= j} (1 - left_i/ended_i).                     [eq:kaplan-meier]"""
    out, s = [], 1.0
    for a, b in zip(left, ended):
        s *= 1.0 - a / b
        out.append(s)
    return out


def q_exit(C, measure, x):
    """One-step (per call period) exit probability from depth x."""
    m, s = C.world(measure)
    nu = m - s**2 / 2
    return N((nu * C.tau_c - x) / (s * sqrt(C.tau_c)))


def call_premium(C, x):
    """Call premium at depth x, as a fraction of the current spot.

    The lot's strike sits at K_c = S*e^x, so in spot units the call is
    struck at e^x.  A price: quoted at implied volatility.
    """
    return bs_call(1.0, exp(x), C.tau_c, C.sigma_iv, C.r, C.delta)


def early_exercise_threshold(C, days, div=None):
    """eq:early-exercise-call: how far above its strike the price must stand for
    a call to be worth exercising early, `days` before it expires.

    Only a dividend can make it pay, and only on the last day before the shares
    go ex-dividend (Merton 1973).  Exercising collects the dividend and gives up
    the time value the call would have the next day, when the price has dropped
    by the dividend.  `div` is the dividend as a fraction of the price after the
    drop, delta/4 by default, one quarter's.

    The call is priced after the drop with a yield of ZERO: no other dividend
    falls within its life, and this one is already counted as `div`.

    Returns the u for which the price before the drop is K*(1 + u), the price
    the holder sees when deciding.  Until 2026-12-25 this read 5.5% for 7.5% at
    28 days, for two reasons: the yield was left inside the call's price as
    well, which counted the dividend twice (6.8% without it), and u was
    measured from the price after the drop, lower by the dividend.  The second
    also took it to zero two days before expiry, where it now gets there at
    expiry itself.
    """
    tau = days / 365.0
    if div is None:
        div = C.delta / 4.0
    if div <= 0.0:
        raise ValueError("without a dividend a call is never exercised early")

    # In the strike as a fraction of the price after the drop, the time value
    # rises from 0 at k = 0, and at k = 1 + div it is above div.
    lo, hi = 0.0, 1.0 + div
    for _ in range(200):
        k = (lo + hi) / 2.0
        if bs_call(1.0, k, tau, C.sigma_iv, C.r) - (1.0 - k) > div:
            hi = k
        else:
            lo = k
    return (1.0 + div) / k - 1.0


def call_early_exercise(C, measure, x, div=None, dates=20, day=None):
    """(chance, worth) of a call sold at depth x being exercised before it expires.

    A dividend `div`, defaulting to delta/4 of the price at sale, is paid every
    quarter, so one falls inside the call with probability tau_c/(1/4), on a day
    uniform over its life; both figures are averages over every call sold, the
    ones that meet no dividend included.  The holder exercises on the last day
    before the shares go ex-dividend, the only day it can pay (Merton 1973), and
    exactly when that is worth more than holding: ex + D - K against the price of
    what is left, which is eq:early-exercise-call.

    `chance` is at the drift of `measure`, the shares returning m + delta in all;
    `worth` is the right's fair price as a fraction of the share price at sale,
    at r and sigma_IV, the amount by which the American call is dearer than the
    European one.  The dividend is known, and the price less its present value
    is what diffuses, the usual treatment; `examples/entry_early_exercise.py`
    checks `worth` against a binomial tree free to exercise on any day.

    One dividend per call at most, so tau_c may not pass a quarter.  With `day`,
    both figures are of one call whose dividend is due then.
    """
    if C.vol != "constant":
        raise NotImplementedError("early exercise is worked out at one sigma")
    if C.tau_c > 0.25:
        raise ValueError("a call longer than a quarter can meet two dividends")
    D = C.delta / 4.0 if div is None else div
    if D <= 0.0:
        return 0.0, 0.0
    m, s = C.world(measure)
    siv, K = C.sigma_iv, exp(x)
    nodes, weights = _GL
    top = 8.0
    chance = worth = 0.0
    days = [day] if day is not None else [C.tau_c * (i + 0.5) / dates
                                          for i in range(dates)]
    for t in days:
        left = C.tau_c - t

        def gain(ex):
            return ex + D - K - bs_call(ex, K, left, siv, C.r)

        # The gain rises with the price towards D - K*(1 - e^(-r*left)), the
        # dividend less the interest the strike would still earn, so there is
        # one threshold or none.
        if D <= K * (1.0 - exp(-C.r * left)):
            continue
        lo, hi = 1e-6 * K, 2.0 * K
        while gain(hi) <= 0.0:
            hi *= 2.0
        for _ in range(80):
            mid = (lo + hi) / 2.0
            lo, hi = (mid, hi) if gain(mid) <= 0.0 else (lo, mid)
        start = log(1.0 - D * exp(-C.r * t))
        z = (log(hi) - start - (m + C.delta - s * s / 2) * t) / (s * sqrt(t))
        chance += N(-z) / len(days)
        zq = (log(hi) - start - (C.r - siv * siv / 2) * t) / (siv * sqrt(t))
        if zq < top:
            acc = 0.0
            for node, w in zip(nodes, weights):
                y = zq + (node + 1.0) * (top - zq) / 2.0
                ex = exp(start + (C.r - siv * siv / 2) * t + siv * sqrt(t) * y)
                acc += w * gain(ex) * phi(y)
            worth += exp(-C.r * t) * acc * (top - zq) / 2.0 / len(days)
    inside = 1.0 if day is not None else C.tau_c / 0.25
    return chance * inside, worth * inside


def book_early_exercise(C, measure, horizon=None, **census_kw):
    """(chance, worth) of call_early_exercise averaged over the calls the book sells.

    Every lot held sells a call at the depth it stands at, so the weights are the
    census's.  `worth` is per call, as a fraction of the lot's market value;
    divide by tau_c for a year of calls.
    """
    if census_kw.get("h") is None:     # the near grid's pair, as figures (TODO II-32)
        return _near_pair(book_early_exercise, C, (measure, horizon), census_kw)
    xs, wts = census_weights(C, measure, horizon, **census_kw)
    total = sum(wts)
    chance = worth = 0.0
    for x, w in zip(xs, wts):
        if w <= 0.0:
            continue
        c, v = call_early_exercise(C, measure, x)
        if c < 1e-12 and v < 1e-15:    # deeper lots only less so
            break
        chance += c * w / total
        worth += v * w / total
    return chance, worth


def put_exercise_tree(C, measure, day=None, steps=800):
    """(early, more, worth, thresholds) of one put, its holder free to exercise at any step.

    No formula gives an American put's price, so this is two binomial trees on
    the price less the dividend's present value.  The first, at r and sigma_IV,
    prices the put both ways and finds, at each step, the price below which
    exercising beats holding; the second, at the drift and sigma of `measure`,
    counts how often the price gets there.  Both start from the exact formula one
    step before expiry, which keeps the strike's place among the last nodes out of
    the result.  `day` is when a quarter's dividend
    is due, None for a put that meets none.

    `early` is the chance of exercise more than a day before expiry, `more` what
    early exercise adds to the chance of assignment, `worth` the American price
    less the European, as a fraction of the share price at sale, and `thresholds`
    the pairs (time, price), the price less the dividend's present value, at the
    steps where exercising can pay.
    """
    tau, K, D = C.tau_p, strike(C, measure), C.delta / 4.0
    m, s = C.world(measure)
    dt = tau / steps
    owed = [D * exp(-C.r * (day - i * dt)) if day is not None and i * dt <= day else 0.0
            for i in range(steps)]
    start = 1.0 - (D * exp(-C.r * day) if day is not None else 0.0)

    up = exp(C.sigma_iv * sqrt(dt))
    q = (exp(C.r * dt) - 1.0 / up) / (up - 1.0 / up)
    down, rise = exp(-C.r * dt) * (1.0 - q), exp(-C.r * dt) * q
    last_step = [start * up ** (2 * j - steps + 1) for j in range(steps)]
    eu = am = [ex * bs_put(K / ex, dt, C.sigma_iv, C.r) for ex in last_step]
    limit = [0.0] * steps
    for i in range(steps - 1, -1, -1):
        if i < steps - 1:
            eu = [down * a + rise * b for a, b in zip(eu, eu[1:])]
            am = [down * a + rise * b for a, b in zip(am, am[1:])]
        am = list(am)
        last = None
        for j in range(i + 1):               # the price rises with j, the gain falls
            ex = start * up ** (2 * j - i)
            gain = K - ex - owed[i] - am[j]
            if gain <= 0.0 or ex + owed[i] >= K:
                if last is not None:         # exercising stops paying between the two
                    limit[i] = last[0] + (ex - last[0]) * last[1] / (last[1] - gain)
                break
            am[j] += gain
            last = ex, gain

    up = exp(s * sqrt(dt))
    q = (exp((m + C.delta) * dt) - 1.0 / up) / (up - 1.0 / up)
    end = [N((log(K / (start * up ** (2 * j - steps + 1))) - (m + C.delta - s * s / 2) * dt)
             / (s * sqrt(dt))) for j in range(steps)]
    held, early = list(end), [0.0] * steps
    for i in range(steps - 1, -1, -1):
        if i < steps - 1:
            end = [(1.0 - q) * a + q * b for a, b in zip(end, end[1:])]
            held = [(1.0 - q) * a + q * b for a, b in zip(held, held[1:])]
            early = [(1.0 - q) * a + q * b for a, b in zip(early, early[1:])]
        for j in range(i + 1):
            if start * up ** (2 * j - i) > limit[i]:
                break
            held[j] = 1.0
            early[j] = 1.0 if i * dt <= tau - 1.0 / 365.0 else 0.0
    return (early[0], held[0] - end[0], am[0] - eu[0],
            [(i * dt, b) for i, b in enumerate(limit) if b > 0.0])


def put_early_exercise(C, measure, dates=5, steps=800):
    """(early, more, worth) of put_exercise_tree, averaged over the puts sold.

    A dividend of delta/4 is paid every quarter, so one falls inside the put
    with probability tau_p/(1/4), on a day uniform over its life.  As with
    call_early_exercise, one dividend at most, so tau_p may not pass a quarter.
    `examples/entry_early_exercise.py` checks the worth against an integral.
    """
    if C.vol != "constant":
        raise NotImplementedError("early exercise is worked out at one sigma")
    if C.tau_p > 0.25:
        raise ValueError("a put longer than a quarter can meet two dividends")
    inside = C.tau_p / 0.25
    out = [(1.0 - inside) * v for v in put_exercise_tree(C, measure, None, steps)[:3]]
    for i in range(dates):
        tree = put_exercise_tree(C, measure, C.tau_p * (i + 0.5) / dates, steps)
        out = [a + inside * v / dates for a, v in zip(out, tree[:3])]
    return tuple(out)


def put_premium(C, measure):
    """Put premium as a fraction of spot.  A price, quoted at implied vol."""
    return bs_put(strike(C, measure), C.tau_p, C.sigma_iv, C.r, C.delta)


# ----------------------------------------------------------------------
# The depth walk: forward occupation measure
# ----------------------------------------------------------------------

class DepthWalk:
    """Gaussian walk in depth on (0, x_max], absorbed at x <= 0 (exit).

    Mass escaping above x_max is *dropped*, not parked: for the survival
    sequence that is conservative, and for the capital functional (which
    weights depth by e^x) it makes the x_max sensitivity an honest
    divergence diagnostic rather than a boundary artifact.
    """

    def __init__(self, nu, sigma, tau_c, h=0.02, x_max=4.0, band=6.0):
        self.h, self.x_max = h, x_max
        self.n = int(round(x_max / h))
        self.xs = [(i + 0.5) * h for i in range(self.n)]
        c = -nu * tau_c                       # drift of the step, in x units
        sc = sigma * sqrt(tau_c)
        self.sc = sc
        D = int(ceil((band * sc + abs(c)) / h))
        kern = []
        for d in range(-D, D + 1):
            lo = (d * h - h / 2 - c) / sc
            hi = (d * h + h / 2 - c) / sc
            w = N(hi) - N(lo)
            if w > 1e-13:
                kern.append((d, w))
        self.kern = kern
        self.D = D
        # Dense form of the same kernel, for the numpy path.  The entries the
        # sparse list drops are below 1e-13 and enter as the zeros they are.
        if _np is not None:
            dense = [0.0] * (2 * D + 1)
            for d, w in kern:
                dense[d + D] = w
            self.kern_np = _np.array(dense)
        # Per-cell probability of escaping above x_max in one step, so the
        # truncation error can be reported rather than silently absorbed.
        self.up = [sum(w for d, w in kern if i + d >= self.n)
                   for i in range(self.n)]
        # Per-cell expected cost of being called away this period, in dollars
        # per period: the shares are delivered at K_c while the market sits at
        # S_T >= K_c, and the giveaway S_T - K_c is measured against the price
        # S_w the call was sold at -- the capital the period started with, as
        # every flow in the economic ledger is (TODO II-34).  With x the depth
        # at the sale and X = x - ln(S_T/S_w) the depth at expiry, that is
        # e^x (e^-X - 1) on X <= 0, and with X ~ Normal(x - nu*tau_c, sc^2)
        #   E[e^x (e^-X - 1) 1{X<=0}]
        #     = e^x [ e^(-mu_x + sc^2/2) N((sc^2 - mu_x)/sc) - N(-mu_x/sc) ],
        # which is E[(R - e^x)^+] for the price relative R over one call: an
        # undiscounted Black-Scholes call at the walk's own drift.
        self.exit_cost = []
        self.exit_prob = []
        self.exit_depth = []
        for x in self.xs:
            mu_x = x - nu * tau_c
            p_exit = N(-mu_x / sc)
            e_part = exp(-mu_x + sc * sc / 2) * N((sc * sc - mu_x) / sc)
            self.exit_cost.append(exp(x) * (e_part - p_exit))
            self.exit_prob.append(p_exit)
            # E[X 1{X<=0}], the signed depth a lot lands at when it does leave.
            # Measuring this is what makes the overshoot an observation rather
            # than something inferred from Wald and E[W]; see eq:wald.
            self.exit_depth.append(mu_x * p_exit - sc * phi(mu_x / sc))
        if _np is not None:
            self.up_np = _np.array(self.up)
            self.exit_cost_np = _np.array(self.exit_cost)
            self.exit_prob_np = _np.array(self.exit_prob)
            self.exit_depth_np = _np.array(self.exit_depth)
            self.xs_np = _np.array(self.xs)

    def escaped(self, u):
        if _np is not None and not isinstance(u, list):
            return float(u @ self.up_np)
        return sum(ui * pi for ui, pi in zip(u, self.up))

    def step(self, u):
        """One period: convolve, absorb below 0, drop above x_max."""
        if _np is not None and not isinstance(u, list):
            # full[t] = sum_i u[i]*w(t-i-D), i.e. mass landing at cell t-D;
            # the slice drops what fell below 0 (absorbed) or past x_max.
            return _np.convolve(u, self.kern_np)[self.D:self.D + self.n]
        n = self.n
        v = [0.0] * n
        for off, w in self.kern:
            if off >= 0:
                for i in range(n - off):
                    ui = u[i]
                    if ui:
                        v[i + off] += w * ui
            else:
                for i in range(-off, n):
                    ui = u[i]
                    if ui:
                        v[i + off] += w * ui
        return v

    def entry_vector(self, dens):
        w = [dens(x) * self.h for x in self.xs]
        tot = sum(w)
        w = [wi / tot for wi in w]
        return _np.array(w) if _np is not None else w


NEAR_H = 0.01                           # the near grid's coarse step; its fine one is half


def _rich(a, b):
    """Richardson's (4b - a)/3, b on the grid of half a's step, through the shapes
    the near grid's results come in: numbers, sequences element by element (to the
    shorter), dicts key by key; anything else is the fine grid's."""
    if isinstance(a, bool) or isinstance(b, bool):
        return b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return (4 * b - a) / 3
    if isinstance(a, dict) and isinstance(b, dict):
        return {k: (_rich(a[k], v) if k in a else v) for k, v in b.items()}
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        out = [_rich(x, y) for x, y in zip(a, b)]
        return tuple(out) if isinstance(b, tuple) else out
    if (_np is not None and isinstance(a, _np.ndarray) and isinstance(b, _np.ndarray)
            and a.shape == b.shape):
        return (4 * b - a) / 3
    return b


def _near_pair(fn, C, args, kw, key="h"):
    """fn at the near grid, Richardson-extrapolated from NEAR_H and NEAR_H/2 when no
    step is asked for (TODO II-32); at the step asked for when one is.  Under the
    moving volatility the lattice's own grid, unextrapolated, as before."""
    if kw.get(key) is not None:
        return fn(C, *args, **kw)
    if C.vol != "constant":
        return fn(C, *args, **dict(kw, **{key: NEAR_H}))
    coarse = fn(C, *args, **dict(kw, **{key: NEAR_H}))
    fine = fn(C, *args, **dict(kw, **{key: NEAR_H / 2}))
    return _rich(coarse, fine)


def near(f):
    """f(h), a figure read off the raw census at grid step h, on the near grid:
    Richardson-extrapolated from NEAR_H and NEAR_H/2 (TODO II-32), the two grids'
    cells not being the same cells.  For the example scripts that integrate
    census_weights themselves; a location on the grid is not extrapolated."""
    return _rich(f(NEAR_H), f(NEAR_H / 2))


def occupation(C, measure, h=None, x_max=None, j_max=None, eps=1e-9,
               min_steps=40):
    """Per-arrival functionals of the killed walk, summed over its life.

    Returns a dict with the per-period sequences (S_j, call premium, and
    basis e^x) and their geometric-tail-closed totals.  Each sequence is
    indexed by j = 0, 1, ... where period j+1 of the lot's life is spent at
    depth x_j; S_0 = 1 and sum_j S_j = E[J].

    With h unset, the near grid: the walk at h = 0.01 and at 0.005, every
    sequence and total Richardson-extrapolated (TODO II-32), as stationary()
    does for its pair; with h set, that one grid.

    The defaults are x_max = 4 and 8,000 periods.  Under the moving volatility
    (C.vol) the walk is the lattice's, on the grid the lattice holds for h, to its
    own depth, and VOL_NEAR_PERIODS long -- past every finite horizon the article
    quotes -- unless j_max says otherwise; stationary() runs it long.
    """
    if h is None:
        if C.vol != "constant":
            h = NEAR_H
        else:
            kw = dict(x_max=x_max, j_max=j_max, eps=eps, min_steps=min_steps)
            coarse = occupation(C, measure, h=NEAR_H, **kw)
            fine = occupation(C, measure, h=NEAR_H / 2, **kw)
            out = _rich(coarse, fine)
            j = min(len(coarse["surv"]), len(fine["surv"]))
            out["steps"] = j
            out["ratio"] = fine["ratio"]
            out["q(x0)"] = 1 - out["surv"][1] if j > 1 else float("nan")
            out["h"] = NEAR_H
            out["method"] = f"richardson({NEAR_H:g}, {NEAR_H / 2:g})"
            return out
    if C.vol != "constant":
        return _vol_walk(C, measure, h, x_max if x_max is not None else
                         _vol_grid_depth(h), j_max or VOL_NEAR_PERIODS, eps, min_steps)
    x_max = 4.0 if x_max is None else x_max
    j_max = 8000 if j_max is None else j_max
    if _temp_on(C, measure):
        return _temp_walk_cached(C, h, x_max, j_max, eps, min_steps)
    m, s = C.world(measure)
    nu = m - s**2 / 2
    _, _, _, dens = entry_law(C, measure)
    walk = DepthWalk(nu, s, C.tau_c, h=h, x_max=x_max)
    u = walk.entry_vector(dens)
    cc = [call_premium(C, x) for x in walk.xs]
    ex = [exp(x) for x in walk.xs]
    xv = list(walk.xs)
    if _np is not None:
        cc, ex = _np.array(cc), _np.array(ex)
        xv = _np.array(xv)
        cost_v, exit_v = walk.exit_cost_np, walk.exit_prob_np
        depth_v = walk.exit_depth_np
    else:
        cost_v, exit_v = walk.exit_cost, walk.exit_prob
        depth_v = walk.exit_depth

    surv, prem, basis, exitcost, exits, depth = [], [], [], [], [], []
    exitdepth = []
    escaped = 0.0
    for j in range(j_max):
        if _np is not None:
            S = float(u.sum())
            surv.append(S)
            prem.append(float(u @ cc))
            basis.append(float(u @ ex))
            exitcost.append(float(u @ cost_v))
            exits.append(float(u @ exit_v))
            depth.append(float(u @ xv) / S if S > 0 else float("nan"))
            exitdepth.append(float(u @ depth_v))
        else:
            S = sum(u)
            surv.append(S)
            prem.append(sum(ui * ci for ui, ci in zip(u, cc)))
            basis.append(sum(ui * ei for ui, ei in zip(u, ex)))
            exitcost.append(sum(ui * ci for ui, ci in zip(u, cost_v)))
            exits.append(sum(ui * pi for ui, pi in zip(u, exit_v)))
            depth.append(sum(ui * xi for ui, xi in zip(u, xv)) / S
                         if S > 0 else float("nan"))
            exitdepth.append(sum(ui * di for ui, di in zip(u, depth_v)))
        if S < eps and j >= min_steps:
            break
        escaped += walk.escaped(u)
        u = walk.step(u)

    def close(seq, win=10):
        """Sum with geometric closure, ratio smoothed over a window."""
        total = sum(seq)
        if len(seq) < win + 2 or seq[-1 - win] <= 0:
            return total, None
        ratio = (seq[-1] / seq[-1 - win]) ** (1.0 / win)
        if ratio < 1.0:
            total += seq[-1] * ratio / (1 - ratio)
        return total, ratio

    EJ, r_s = close(surv)
    Eprem, r_p = close(prem)
    Ebasis, r_b = close(basis)
    Ecost, _ = close(exitcost)
    Eexits, _ = close(exits)
    Edepth, _ = close(exitdepth)
    # Mean signed depth a lot stands at when it is finally called away.  It is
    # <= 0, and its magnitude is the overshoot -- measured off the absorbed
    # mass, so it does not go through Wald and can be used to test it.
    Eover = -Edepth / Eexits if Eexits > 0 else float("nan")
    return {
        "nu": nu, "m": m, "sigma": s, "steps": len(surv),
        "surv": surv, "prem": prem, "basis": basis, "exitcost": exitcost,
        "exitdepth": exitdepth, "depth": depth, "E[overshoot]": Eover,
        "E[J]": EJ, "E[prem]": Eprem, "E[basis]": Ebasis,
        "E[exitcost]": Ecost, "P[exit]": Eexits,
        "ratio": (r_s, r_p, r_b), "escaped": escaped,
        "h": h, "x_max": x_max,
        "q(x0)": 1 - surv[1] if len(surv) > 1 else float("nan"),
    }


def near_strike_shares(C, measure, j, edge=0.10):
    """Of the lots still held after j calls, the share less than `edge` deep, and the share
    of the group's next call premium which those bring.  One sigma only: the lattice's walk
    keeps no depths by age."""
    if C.vol != "constant" or _temp_on(C, measure):
        raise NotImplementedError("near_strike_shares is the constant-sigma walk's")
    m, s = C.world(measure)

    def at(h):
        walk = DepthWalk(m - s**2 / 2, s, C.tau_c, h=h)
        u = walk.entry_vector(entry_law(C, measure)[3])
        for _ in range(j):
            u = walk.step(u)
        k = int(round(edge / h))
        paid = [ui * call_premium(C, x) for ui, x in zip(u, walk.xs)]
        return (float(sum(u[:k]) / sum(u)), float(sum(paid[:k]) / sum(paid)))

    return near(at)


# ----------------------------------------------------------------------
# Economics: Little's law applied to inventory, income and capital
# ----------------------------------------------------------------------

def stationary(C, measure, h=None, x_max=20.0, eps=1e-7, **kw):
    """Stationary functionals, Richardson-extrapolated in the grid step.

    occupation()'s absorbing boundary sits on cell centres, so the first
    live cell is at h/2 rather than 0+ and a lot is held marginally too
    long; the resulting bias is O(h^2) and positive.  It matters here and
    not for the finite-horizon numbers because the stationary sums run over
    the whole heavy tail.  Combining a run at h with one at h/2,

        F  =  ( 4*F_{h/2} - F_h ) / 3,

    cancels the leading term.  Successive halvings of h shrink the error by
    4x at both cadences, confirming the order; the extrapolated value agrees
    with a grid-free Monte Carlo of the same walk to within its sampling
    error (`code/mc_holding.py`).  A single run at h = 0.05 -- what the
    article quoted before 2026-07-26 -- overstates E[T] by 5% at the old
    monthly cadence and by 23% at the weekly one.

    The default x_max is sized for the COUNT functionals the article quotes
    (E[J], E[T], E[I], the survival curve): they are converged by x_max = 20
    in both worlds, and going to 50 changes E[T] in the fifth decimal.  Where the
    drift is small the PERIOD cap bites first: at the market's 0.5% a year 8,000 periods
    read E[T] = 9.01 years, which the article quoted until 2027-01-01, against 10.4.
    E[J] is then taken from Wald's identity instead of the sum.  The capital integral E[basis] is a different matter -- it needs the far
    sweep in convergence_check(), which is where its divergence is the
    finding rather than an error.
    """
    if h is None:
        # Under the temporary components the pair is the near grid's: at h = 0.025 the
        # fast part's nodes would stand 3.3 of its sds apart.  About forty minutes a regime.
        h = NEAR_H if _temp_on(C, measure) else 0.025
    if C.vol != "constant":             # decision 6: run long, on the lattice's pair
        kw.setdefault("j_max", VOL_STATIONARY_PERIODS)
    coarse = occupation(C, measure, h=h, x_max=x_max, eps=eps, **kw)
    fine = occupation(C, measure, h=h / 2, x_max=x_max, eps=eps, **kw)

    def rich(a, b):
        return (4 * b - a) / 3

    out = dict(fine)
    for key in ("E[J]", "E[prem]", "E[basis]", "E[exitcost]", "P[exit]"):
        out[key] = rich(coarse[key], fine[key])
    j = min(len(coarse["surv"]), len(fine["surv"]))
    for key in ("surv", "prem", "basis", "exitcost"):
        out[key] = [rich(a, b) for a, b in zip(coarse[key][:j], fine[key][:j])]
    out["q(x0)"] = 1 - out["surv"][1] if len(out["surv"]) > 1 else float("nan")
    out["method"] = f"richardson({h:g}, {h / 2:g})"
    out["steps"] = j
    if C.vol != "constant":
        out["stationary"] = True
    elif not _temp_on(C, measure) and out["nu"] > 0 and j >= (kw.get("j_max") or 8000):
        # The walk met its period cap with lots still held, and the geometric tail read
        # off its last periods is short.  Wald's identity, eq:wald-holding, needs no tail:
        # the overshoot is an average over exits and has long settled.
        out["E[overshoot]"] = rich(coarse["E[overshoot]"], fine["E[overshoot]"])
        out["E[J]"] = ((entry_mean(C, measure) + out["E[overshoot]"])
                       / (out["nu"] * C.tau_c))
        out["method"] += ", E[J] by Wald"
    return out


def stationary_converged(C, measure, tol=1e-2, j_max=8000, j_cap=32000, **kw):
    """stationary(), with the period cap raised until the tail stops moving.

    occupation() closes its survival sum with a geometric tail read off the
    last ten periods.  That closure is exact once the killed walk has settled
    into its slowest mode and an UNDERSTATEMENT before it has, and how long
    settling takes is set by nu: the walk is diffusive until it has drifted
    past its own noise, which takes of order sigma^2/nu^2 years.  At the
    running example that is 64 years and the default cap of 8000 periods --
    615 of them -- is comfortable, so doubling the cap moves E[J] by 5e-6.
    Near the stability boundary it is not: at sigma = 28% the crossover is
    2,300 years, and the default reads E[I] = 106 against 118 at twice the
    cap and 129 at eight times it.

    So: double the cap until either the walk dies of its own accord or a
    doubling moves E[J] by less than `tol`, and report both the cap reached
    and the last doubling's move, so a caller can say "at least" instead of
    quoting a truncation.  The cap is deliberately low enough that the worst
    cell costs seconds rather than minutes, because the cells it stops short
    on cannot be converged at any affordable cost -- E[I] there is carried by
    a tail millennia long, which is the same pathology the article already
    warns about in depth, seen in time.

    The independent read on those cells is Siegmund's E[T] ~ (E[x0] +
    beta*sigma*sqrt(tau_c))/nu, which economics() reports beside the summed
    one: a converged cell sits 5-12% ABOVE it across the whole sweep, and a
    truncated cell reads below it.

    Nothing the article quotes needs any of this -- stationary() is left
    exactly as it was, and the running example's figures do not move -- it
    exists for the sensitivity sweep, which walks parameters into regions the
    defaults were never sized for.
    """
    # Converged means the walk died inside the cap, or a doubling barely moved
    # the answer.  Anything else is a truncation, and the caller must present
    # it as a lower bound rather than as a figure -- including the case where
    # the caller starts at the cap, which measures no gap at all.
    far = stationary(C, measure, j_max=j_max, **kw)
    gap, ok = None, far["steps"] < j_max
    while not ok and j_max < j_cap:
        j_max *= 2
        nxt = stationary(C, measure, j_max=j_max, **kw)
        gap = abs(nxt["E[J]"] / far["E[J]"] - 1.0)
        far = nxt
        ok = gap < tol or far["steps"] < j_max
    far["j_max"], far["tail_gap"], far["tail_ok"] = j_max, gap, ok
    return far


def _time_avg_weights(seq, tau_c, horizon):
    """Weights turning per-period functionals into a [0,H] time average.

    E[F(t)] = lambda * sum_j F_j * |[j*tau_c,(j+1)*tau_c) cap [0,t]|, so the
    average of E[F(t)] over [0,H] weights F_j by tau_c*(H-(j+0.5)*tau_c)/H,
    clamped for the period straddling H.
    """
    out = []
    for j in range(len(seq)):
        a, b = j * tau_c, (j + 1) * tau_c
        if a >= horizon:
            out.append(0.0)
            continue
        if b <= horizon:
            out.append(tau_c * (horizon - (j + 0.5) * tau_c) / horizon)
        else:                                  # partial period
            d = horizon - a
            out.append((d * d / 2) / horizon)
    return out


def economics(C, measure, occ, horizon=None):
    """Inventory, income and capital, stationary (horizon=None) or over [0,H].

    Pure post-processing of a precomputed occupation measure.  All quantities
    are per unit of the *current* spot price, matching the simulator's
    normalization.  Capital = put margin + the basis of every standing lot,
    and a lot's basis relative to current spot is e^x * (1 - c_p/k).

    The economic ledger is in dollars per period: every flow is measured
    against the capital the period it belongs to started with.  For
    premiums, dividends and the appreciation of held shares that is the price
    ruling when they accrue; for the two exit flows it is the price the option
    was sold at -- the mark loss against the put's sale (`entry_mark_loss`),
    the upside surrendered against the call's (`DepthWalk.exit_cost`).  Before
    2026-11-06 both were measured at the exit price, which read the true excess
    about 0.2 points high (TODO II-34).

    Every flow is booked on the day it happens, and the account's cash earns r
    from the day it arrives (TODO II-35): the put's collateral throughout, and
    each premium from its sale until its option expires, where the period's
    books close -- after that it is income, and kept in the account it would
    earn r and be charged r, adding nothing.  Both ledgers credit it alike,
    since a statement shows the interest whichever ledger reads it.  Over a
    finite horizon a call's upside surrendered takes its premium's weights,
    both belonging to one call period; booking it as a point at expiry, as
    until 2026-11-13, let the calls open at the horizon count premium and no
    cost, +43bp at one year and +5bp at five.  With both, the pricing-drift
    excess is exactly minus the withholding leak at every horizon.
    """
    if occ.get("vol"):
        # The moving volatility: the put's figures summed over its sale (_vol_entry).  The
        # walk is VOL_NEAR_PERIODS long unless stationary() ran it, so a stationary read
        # of a near walk, or a horizon past its end, is refused rather than closed.
        ent = occ["entry"]
        k, p_real, mean_x0, c_p = ent["k"], ent["p"], ent["x0"], ent["c_p"]
        lam = p_real / C.cadence
        mark_loss, drop, tax = ent["mark"], ent["d"], float("nan")
        if horizon is None and not occ.get("stationary"):
            raise ValueError("stationary figures under the moving volatility go through "
                             "stationary(), which runs the walk long")
        if horizon is not None and horizon > len(occ["surv"]) * C.tau_c:
            raise ValueError(f"horizon {horizon} is past the walk's {len(occ['surv'])} periods")
    elif occ.get("temp"):
        # The temporary components: the put's figures from the week's unconditional law.
        ent = occ["entry"]
        k, p_real, mean_x0, c_p = ent["k"], ent["p"], ent["x0"], ent["c_p"]
        lam = p_real / C.cadence
        mark_loss, drop, tax = ent["mark"], ent["d"], float("nan")
    else:
        k, p_real, mean_x0, _ = entry_law(C, measure)
        c_p = put_premium(C, measure)
        lam = arrival_rate(C, measure)         # arrivals per year
        mark_loss, drop = entry_mark_loss(C, measure), expected_drop(C, measure)
        tax = grid_tax(C, measure)
    basis_factor = 1 - c_p / k                 # basis / strike

    if horizon is None:
        sum_S, sum_prem, sum_basis = occ["E[J]"], occ["E[prem]"], occ["E[basis]"]
        sum_cost = occ["E[exitcost]"]
    else:
        w = _time_avg_weights(occ["surv"], C.tau_c, horizon)
        sum_S = sum(f * wi for f, wi in zip(occ["surv"], w)) / C.tau_c
        sum_prem = sum(f * wi for f, wi in zip(occ["prem"], w)) / C.tau_c
        sum_basis = sum(f * wi for f, wi in zip(occ["basis"], w)) / C.tau_c
        # The upside surrendered at the end of period j is that period's, as
        # its premium is, so it carries the premium's weights.  As a point at
        # expiry it would leave out the cost of the calls still open at H.
        sum_cost = sum(f * wi for f, wi in zip(occ["exitcost"], w)) / C.tau_c
    # The held shares' expected appreciation: m on every lot, unless the walk books each
    # lot's own (the temporary components, whose drift depends on the lot's state).
    if "appr" in occ:
        sum_appr = (occ["E[appr]"] if horizon is None else
                    sum(f * wi for f, wi in zip(occ["appr"], w)) / C.tau_c)

    inventory = lam * C.tau_c * sum_S
    capital = C.gamma_p * k + lam * C.tau_c * sum_basis * basis_factor
    # The two premium legs are reported separately as well as summed: the
    # article's income decomposition quotes them individually, and the fact
    # that the calls out-earn the puts more than two to one is one of its
    # points about a strategy named after selling puts.
    prem_put = c_p / C.cadence
    prem_call = lam * sum_prem
    prem_income = prem_put + prem_call
    div_income = inventory * C.delta_net
    # The account's cash at r: the collateral behind the live put, and each
    # premium until its option expires.  The withholding is taken at the
    # dividend, at source, and has no float.
    collateral_interest = C.r * C.gamma_p * k
    premium_float = (prem_put * (exp(C.r * C.tau_p) - 1)
                     + prem_call * (exp(C.r * C.tau_c) - 1))
    cash_interest = collateral_interest + premium_float
    # ...and the premium cash that float is earned on: the average balance of
    # premiums waiting for their options to expire.  It offsets a debit when
    # the account borrows, so in a levered account it earns r_b, not r.
    premium_held = prem_put * C.tau_p + prem_call * C.tau_c
    income = prem_income + div_income + cash_interest

    # Economic ledger: inventory carried at market value (a share is worth the
    # current spot, whatever was paid for it), the acquisition mark loss booked
    # when it happens, and the unrealized appreciation of held shares counted.
    m_price = occ["m"]
    appreciation = (lam * C.tau_c * sum_appr if "appr" in occ else inventory * m_price)
    mv_capital = C.gamma_p * k + inventory
    acq_loss = lam * mark_loss
    call_away_loss = lam * sum_cost
    econ_pnl = (prem_income + div_income + cash_interest + appreciation
                - acq_loss - call_away_loss)
    return {
        "mv_capital": mv_capital, "acq_loss": acq_loss, "econ_pnl": econ_pnl,
        "call_away_loss": call_away_loss,
        "econ_excess": (econ_pnl - C.r * mv_capital) / mv_capital,
        # The one thing that separates the excess from zero at the pricing
        # drift, where no strategy beats the risk-free rate.
        "leak": inventory * C.delta * C.withhold,
        "cash_interest": cash_interest,
        "collateral_interest": collateral_interest,
        "premium_float": premium_float,
        "premium_held": premium_held,
        "k": k, "p_real": p_real, "E[x0]": mean_x0, "E[d]": drop,
        "c_p": c_p, "lambda": lam, "nu": occ["nu"], "m": occ["m"],
        "q(x0)": occ["q(x0)"], "E[J]": occ["E[J]"], "E[T]": occ["E[J]"] * C.tau_c,
        "E[T]_siegmund": (mean_x0 + tax) / occ["nu"]
                         if occ["nu"] > 0 else float("inf"),
        "I": inventory, "capital": capital,
        "income": income, "premiums": prem_income, "dividends": div_income,
        "premiums_put": prem_put, "premiums_call": prem_call,
        "appreciation": appreciation,
        "excess": (income - C.r * capital) / capital,
    }


def hidden_terms_balance(C, measure, occ, lo=1.0, hi=200.0, tol=1e-6):
    """The horizon at which the three hidden terms net to zero.

    Equivalently, where Track A's cash measured against market value meets the
    economic return, since the two differ by exactly the net over the capital.
    The net is negative over a short window, where the costs arrive at once
    and the book is small, and positive over a long one; bisection on
    economics() between `lo` and `hi`, which must bracket the sign change.
    """
    def net(H):
        e = economics(C, measure, occ, horizon=H)
        return e["appreciation"] - e["acq_loss"] - e["call_away_loss"]

    if net(lo) >= 0 or net(hi) <= 0:
        raise ValueError("the hidden terms do not change sign on [lo, hi]")
    while hi - lo > tol:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if net(mid) < 0 else (lo, mid)
    return (lo + hi) / 2


def inventory_at(C, measure, occ, t):
    """E[I(t)] = lambda * integral_0^t S(u) du -- inventory *at* time t.

    Deliberately distinct from economics(horizon=t)["I"], which is the time
    *average* of E[I(u)] over [0,t].  Both are wanted and they are far apart
    while the system is still filling: at the running example they read 9.61
    and 8.04 at thirty years.  The average is the one a return is measured
    against, since capital committed across a window is what the window's
    return has to be divided by; this one is what the operator is holding
    when the horizon arrives.
    """
    total = 0.0
    for j, S in enumerate(occ["surv"]):
        a, b = j * C.tau_c, (j + 1) * C.tau_c
        if a >= t:
            break
        total += S * (min(b, t) - a)
    return arrival_rate(C, measure) * total


def departure_rate(C, measure, occ, t):
    """lambda * (1 - S(t)): the rate lots leave at year t of a cold start.

    The derivative of inventory_at() is lambda*S(t), arrivals less this, so
    the two flows balance only as S(t) dies away: by year t only a lot whose
    stay is shorter than t can have left.  S is read on inventory_at()'s
    convention, S_j for j*tau_c <= t < (j+1)*tau_c, so a t on a call date
    takes the period that call opens.  Past the walk's last period S is
    unknown rather than zero, so that is refused.
    """
    j = int(t / C.tau_c + 1e-9)          # 31 call dates in reads 30.999999...
    if j >= len(occ["surv"]):
        raise ValueError(f"t = {t} is past the walk's {len(occ['surv'])} periods")
    return arrival_rate(C, measure) * (1.0 - occ["surv"][j])


def inventory_counted(C, measure, occ, t):
    """E[I(t)] counted put by put, as the independent check on inventory_at().

    inventory_at() spreads the assignments into a steady flow at rate lambda.
    Here each put instead lands in one lump at its own expiry, (k-1)*T + tau_p,
    with probability p*, and is still held at t with probability S at its age.
    Section 08 says the two agree exactly at every call date, because S(u) is
    flat within each call period and the running example's puts tile it: that
    needs T = tau_p, and at any other cadence the two differ by the smoothing.
    """
    _, p_real, _, _ = entry_law(C, measure)
    surv = occ["surv"]
    total, k = 0.0, 1
    while True:
        age = t - ((k - 1) * C.cadence + C.tau_p)
        if age < -1e-9:
            break
        j = floor(max(age, 0.0) / C.tau_c + 1e-9)
        total += surv[j] if j < len(surv) else 0.0
        k += 1
    return p_real * total


def sticky_dividend_yield(C, measure, horizon, iters=40, tol=1e-10):
    """The yield to run the model at when the payout never falls with the price.

    A constant delta assumes the dividend tracks the price's *trend*: a company
    raising its payout at the price's log drift nu has, by construction, a
    constant median yield.  What a constant does not carry is the fluctuation.
    With the payout fixed in dollars between raises, the yield the operator
    actually collects is delta*e^y, where y is the market's log deviation from
    the level at which it yielded delta.  When dividend growth equals nu, y is
    driftless with volatility sigma, so over a position of a given age
    E[e^y] = exp(sigma^2 * age / 2).

    Averaging that over HELD lot-time and solving the fixed point -- a larger
    delta lowers nu, which ages the book, which raises the factor again --
    collapses the whole correction to one scalar, delta_eff: a single row of
    the dividend sweep.  This is a uniform recalibration, NOT a per-lot income.
    Every lot is credited the same yield, as it must be, since all shares of
    one company pay the same cash on the same day; weighting a lot's income by
    its own realized depth (E[e^x], the cost-basis capital) would credit
    different dividends to identical shares and breaks no-arbitrage.

    The held-time average has no limit as the horizon grows: the age density
    decays like the holding-time tail, exp(-nu^2*t/(2*sigma^2)), while the
    integrand grows like exp(sigma^2*t/2), and at the running parameters
    0.0078 < 0.02.  That divergence is the finding rather than a nuisance -- a
    payout cannot be assumed fixed forever, which is the permanent-impairment
    question (TODO #13) -- so the correction is only ever quoted at a finite
    horizon.

    Returns (delta_eff, factor).

    Cost note: only periods inside the horizon carry weight, so occupation()
    is truncated there rather than run out to its own convergence -- exact for
    this average (the dropped weights are identically zero) and ~20x cheaper
    at H = 30, which matters because this is a fixed point over full solves.
    """
    d = C.delta
    for _ in range(iters):
        Cd = replace(C, delta=d)
        occ = occupation(Cd, measure,
                         j_max=int(horizon / Cd.tau_c) + 2, min_steps=0)
        s = occ["sigma"]
        w = _time_avg_weights(occ["surv"], Cd.tau_c, horizon)
        num = den = 0.0
        for j, (S, wj) in enumerate(zip(occ["surv"], w)):
            if wj <= 0:
                continue
            num += S * wj * exp(s * s * (j + 0.5) * Cd.tau_c / 2)
            den += S * wj
        d_new = C.delta * num / den
        if abs(d_new - d) < tol:
            d = d_new
            break
        d = d_new
    return d, d / C.delta


def sticky_dividend_trap(C, measure):
    """Depth beyond which a payout fixed in dollars outruns the drift.

    Hold the total return fixed and freeze the dividend in dollars: a lot at
    depth x sees a yield of delta*e^x on the market value of its shares, so the
    price drag rises with depth and the depth drift becomes

        nu(x) = nu - delta*(e^x - 1),

    which changes sign at x* = ln(1 + nu/delta) and grows more negative beyond
    it -- a runaway region, not merely a slow one.  It is the Gordon-model
    price at which a fixed payout stops being sustainable, and it is why the
    fixed-dividend correction cannot be extrapolated: see TODO #13.
    """
    m, s = C.world(measure)
    nu = m - s**2 / 2
    if nu <= 0:
        return 0.0
    return log(1 + nu / C.delta)


def criteria(C, measure, g=0.0):
    """The three stability criteria and their margins.

    Two are properties of the stock and the third is a property of the
    operator:

        nu = m - sigma^2/2 > 0   lots come back            [eq:count-criterion]
        m > sigma^2              their capital comes back  [eq:capital-criterion]
        nu > g                   the account survives      [eq:account-criterion]

    The first two do not move when the shares are bought on margin.  One is a
    statement about the drift of a walk and the other about E[1/S], and
    neither knows who paid for the stock.  The third exists only for a
    borrower: g is the growth rate of the debit under the operator's cash
    policy (`debit_growth`), the debit-to-value ratio drifts at g - nu
    (`_drift`), and once the debt outgrows the price's median the barrier is
    reached with certainty at any leverage whatever.

    The default g = 0 -- service the interest, withdraw the rest -- is the
    policy every static-barrier figure in this file assumes, and there the
    third criterion collapses onto the first and adds nothing.  It bites at
    g > 0, and it does not bind an unlevered account at all: with no debit
    there is no barrier to reach.
    """
    m, s = C.world(measure)
    nu_eff, _ = _drift(C, measure, g)
    return {"nu": m - s**2 / 2, "count_ok": m - s**2 / 2 > 0,
            "m": m, "sigma2": s**2, "capital_ok": m > s**2,
            "tail_exponent": 2 * (m - s**2 / 2) / s**2,
            "g": g, "nu_minus_g": nu_eff, "account_ok": nu_eff > 0}


def arrival_rate(C, measure):
    """lambda = p*/T, lots per year.

    One put per cadence period, assigned with probability p*, so the arrival
    rate is exactly the dial divided by the cadence -- no walk required, and
    exact whatever the grid does.  economics() reports the same number.
    Under the moving volatility the dial is each sale's real-world quantile, so the
    rate is p*/T again, to the lattice's sampling of that quantile.
    """
    if C.vol != "constant":
        return _vol_entry(C, _vol_lattice(C)[0])["p"] / C.cadence
    _, p_real, _, _ = entry_law(C, measure)
    return p_real / C.cadence


def period_step(C, measure):
    """sigma*sqrt(tau_c): one call period's random jostle in depth.

    The scale on which depth matters.  Shortening the call period does not
    merely change the units -- it moves the cliff edge in q(x) closer.
    """
    _, s = C.world(measure)
    return s * sqrt(C.tau_c)


def period_drift(C, measure):
    """nu*tau_c: one call period's deterministic pull toward exit.

    Quoted beside period_step because the comparison is the point: at the
    running example the jostle is nearly thirty times the drift, so a lot
    escapes by luck in the short run and by drift only in the long one.
    """
    return criteria(C, measure)["nu"] * C.tau_c


def basis_multiplier(C, measure):
    """E[e^(-nu*tau_c + sigma*sqrt(tau_c)*Z)] = e^((sigma^2 - m)*tau_c).

    What one call period does to a surviving lot's basis-to-price ratio, in
    expectation.  It shrinks only if sigma^2 < m, which is the capital
    criterion -- the multiplier is that criterion written as a number.
    """
    m, s = C.world(measure)
    return exp((s**2 - m) * C.tau_c)


def stability_bounds(C, measure):
    """Each criterion solved for the parameter that crosses it.

    Both criteria compare m = (total return) - delta against sigma, so each
    reads either as a ceiling on volatility at the current yield or as a
    ceiling on yield at the current volatility.  These are the four figures
    the stability section tabulates.
    """
    m, s = C.world(measure)
    total = m + C.delta                        # mu under P, r under Q
    return {
        "sigma_count": sqrt(2 * m) if m > 0 else 0.0,
        "sigma_capital": sqrt(m) if m > 0 else 0.0,
        "delta_count": total - s**2 / 2,
        "delta_capital": total - s**2,
    }


def buy_hold_excess(C, measure):
    """mu - r - w*delta: owning the stock outright, over the risk-free rate.

    The benchmark the article actually cares about.  The withholding leak is
    the only friction a buy-and-hold position carries here, and the wheel
    pays exactly the same one, so it does not tilt the comparison.
    """
    m, _ = C.world(measure)
    return m + C.delta_net - C.r


def equity_required(C, econ):
    """The operator's own money needed to hold the book, gamma_p*k + gamma_s*E[I].

    Not a return denominator -- Track B is, and section 04 makes that case as a
    statement about financing rather than as an arithmetic error.  This is the
    second ledger line beside the three tracks: what must be IN the account,
    which is smaller than what is committed by whatever the broker lends.  The
    broker lends against held shares only, so the put collateral is posted in
    full here; section 11 drops it from capacity instead, one exclusion applied
    uniformly there and named in section 00.
    """
    return C.gamma_p * econ["k"] + C.gamma_s * econ["I"]


def levered_excess(excess, L, spread, cash=0.0):
    """Excess return on equity for a book of leverage L financed at r + spread.

        net excess on equity  =  excess*L - spread*(L - 1 - cash*L)   [eq:levered-excess]

    with `cash` the account's own cash per unit of the capital (c in the
    section), which an account that borrows does not hold beside its debit but
    against it: one balance, so the cash reduces what is borrowed and earns r_b
    rather than the r that `excess` credited it (TODO II-35).

    The whole ledger collapses to this: equity earns the excess on everything
    it carries and pays the spread on the borrowed part, since the risk-free
    leg of the carry is already what "excess" is measured against.  Two
    consequences the returns section reports.  With no cash it is **exactly
    neutral at every L when spread = excess** -- the broker's charge and the
    strategy's own edge are the same quantity -- and the cash lifts that
    neutral spread to excess*(L - 1)/(L - 1 - cash*L), by most where the debit
    is small; above it leverage SUBTRACTS.  And it applies identically to the
    wheel and to a levered buy-and-hold holding the same share in cash, so the
    difference between them scales by L, up to spread times the premiums only
    the wheel holds, and the article's verdict is invariant to financing.

    The clamp is the one thing here the displayed form leaves out, because the
    section only ever reads it at L >= 1: a net creditor pays no spread, and the
    idle cash it holds instead earns r rather than r_b, so the borrowing term
    does not run backwards below L = 1.
    """
    return excess * L - spread * max(0.0, L - 1.0 - cash * L)


def census_weights(C, measure, horizon=None, h=0.01, x_max=8.0,
                   j_max=8000, eps=1e-9, split=False):
    """(depths, held-time weights) of standing inventory -- the raw census.

    `depth_census` bins this; the risk statistics below integrate against it
    directly, because a beta and a book delta are averages over depth rather
    than histograms of it.  Weights are unnormalised held time.

    With `split`, returns (depths, first-period weights, later weights) instead
    -- the j = 0 term of [eq:census] apart from the rest.  They are two shapes:
    every lot spends its first call period at its entry depth, a few points
    under its strike, which is the census's spike; a lot that has faced a call
    is thinned near the strike, where each call takes a share, so the later
    part rises away from the strike to a shoulder about one call's move deep
    before it thins.  Their sum is the census, which reads as a spike, a
    shoulder and a slope only once the two are seen apart.

    h = 0.01, the near grid's, and not coarser.  depth_census assigns each cell
    to a bin by its centre, and at h = 0.02 the centres sit at 1%, 3%, 5%, ...
    so a cut at 5% or 15% lands ON a centre and hands whole cells to one side:
    section 08's census once printed 5% / 11% / 7% / 9% for bins whose
    converged shares are 7.2 / 9.4 / 8.7 / 7.7, a zig-zag the density does not
    have.  At h = 0.01 every whole-percent cut is a cell boundary, and the
    shares agree with h = 0.0025 to a tenth of a point.  Its figures --
    depth_census, split_beta, book_delta, book_delta_life -- extrapolate it
    from 0.01 and 0.005 by default (TODO II-32), the cuts boundaries on both;
    the raw census is one grid, at the step asked for.

    Under the moving volatility the census is the lattice walk's, summed over
    the volatility nodes and the earnings calendar, at a horizon it keeps
    (VOL_CENSUS) or stationary; `split` is not kept there.
    """
    if C.vol != "constant":
        if split:
            raise NotImplementedError("the moving volatility keeps the census whole")
        xs, cen, g = _vol_census(C, horizon)
        L, _ = _vol_lattice(C)
        first = L[f"first cells {g}"][0] / float(L["first"][0])   # the exact first period
        return list(xs), cen.sum(axis=(0, 1)) + _w0(C, horizon) * first
    m, s = C.world(measure)
    _, _, _, dens = entry_law(C, measure)
    walk = DepthWalk(m - s**2 / 2, s, C.tau_c, h=h, x_max=x_max)
    u = walk.entry_vector(dens)
    U = _np.zeros(walk.n) if _np is not None else [0.0] * walk.n
    first = None
    for j in range(j_max):
        wt = 1.0 if horizon is None else \
            max(0.0, horizon - (j + 0.5) * C.tau_c) / horizon
        if wt:
            if _np is not None:
                U += u * wt
            else:
                for i, ui in enumerate(u):
                    U[i] += ui * wt
        if j == 0:
            first = list(U)
        if sum(u) < eps and j >= 40:
            break
        u = walk.step(u)
    if split:
        return walk.xs, first, [a - b for a, b in zip(U, first)]
    return walk.xs, U


def depth_census(C, measure, edges, horizon=None, h=None, x_max=8.0,
                 j_max=8000, eps=1e-9):
    """How standing inventory is distributed over depth ([eq:census]).

    Returns (share of held time per bin, mean depth, inventory-weighted exit
    probability).  With `horizon` set, the census is the one an operator
    starting from an empty book sees averaged over [0, horizon]; without it,
    the stationary census.
    """
    if h is None:                       # the near grid's pair, as figures (TODO II-32)
        return _near_pair(depth_census, C, (measure, edges, horizon),
                          dict(x_max=x_max, j_max=j_max, eps=eps))
    xs, U = census_weights(C, measure, horizon, h, x_max, j_max, eps)
    total = sum(U)
    bins = [0.0] * (len(edges) - 1)
    mean_x = mean_q = 0.0
    if C.vol != "constant":             # each cell's exit at its own volatility
        L, _ = _vol_lattice(C)
        xs_v, cen, g = _vol_census(C, horizon)
        fx = _w0(C, horizon) * L[f"first cells {g}"][1] / float(L["first"][0])
        q_cells = [(float((cen[:, :, i] * L[f"call {g}"][:, :, 0, i].T).sum()) + fx[i]) / ui
                   if ui > 0 else 0.0 for i, ui in enumerate(U)]
    for i, (x, ui) in enumerate(zip(xs, U)):
        b = min(len(bins) - 1, max(0, sum(1 for e in edges[1:] if x >= e)))
        bins[b] += ui
        mean_x += ui * x
        mean_q += ui * (q_exit(C, measure, x) if C.vol == "constant" else q_cells[i])
    return [b / total for b in bins], mean_x / total, mean_q / total


def daily_census(C, measure, edges, horizon=None, days=None, h=None, x_max=8.0,
                 j_max=8000, eps=1e-9):
    """The census read every day, as a live book is read (TODO IV-10).

    Returns (share of lot-days above the strike, share of the rest per bin,
    their mean depth).

    `depth_census` holds every lot at the depth its call was written at, for
    the whole period: the census the economics needs, since a period's premium
    and capital are set when its call is sold.  A book observed daily sees its
    lots move between calls, and some cross their strike and wait above it for
    the call to expire -- the call grid's tax, visible -- which the
    period-start census cannot hold, since a lot above its strike at a grid
    point has already left.  At the live account's parameters the two
    disagree by a third of a period's step in mean depth, so a census read
    daily is compared with this one, never with `depth_census`.

    Nothing is called between grid days, so day k of a period carries the
    period's starting census moved by k/D of a period's step and absorbed
    nowhere: the cell-integrated kernel `DepthWalk` steps with, over a fraction
    of the period, and at k = D exactly its step before the exits are taken
    out.  Lot-days are counted as `model_vs_live` counts a live lot's: the
    delivery day at x0, then days 1..D of every period, the grid day included
    with the lots it calls away.  The model's clock is calendar time, so its
    price moves every day, D = round(tau_c * 365) of them a period unless
    `days` says otherwise.  (A live price moves only in sessions; letting the
    model's move on weekdays alone, the period's variance kept, lowers the
    share above the strike by half a point to a point at the live account's
    parameters.)

    With `horizon`, a lot-day at age t weighs (H - t)/H: the window average of
    a book started empty, as `depth_census`'s is.  Constant volatility only,
    without the temporary components.  `mc_holding.py --daily` is the check.
    """
    if h is None:                       # the near grid's pair, as figures (TODO II-32)
        return _near_pair(daily_census, C, (measure, edges, horizon),
                          dict(days=days, x_max=x_max, j_max=j_max, eps=eps))
    if C.vol != "constant" or _temp_on(C, measure):
        raise NotImplementedError("the daily census is built for the constant model")
    m, s = C.world(measure)
    nu = m - s * s / 2
    D = days or max(1, int(round(C.tau_c * 365)))
    _, _, _, dens = entry_law(C, measure)
    walk = DepthWalk(nu, s, C.tau_c, h=h, x_max=x_max)

    def zeros(k):
        return _np.zeros(k) if _np is not None else [0.0] * k

    def add(y, a, x, at=0):             # y[at + i] += a * x[i]
        if _np is not None and not isinstance(x, list):
            y[at:at + len(x)] += a * x
        else:
            for i, xi in enumerate(x):
                y[at + i] += a * xi

    def spread(u, wk):                  # entry t is cell t - wk.D; nothing absorbed
        if _np is not None and not isinstance(u, list):
            return _np.convolve(u, wk.kern_np)
        out = [0.0] * (len(u) + 2 * wk.D)
        for d, w in wk.kern:
            for i, ui in enumerate(u):
                if ui:
                    out[i + d + wk.D] += w * ui
        return out

    # Periods wholly inside the window weigh their day k by a_j - dt_k/H, a_j =
    # (H - j*tau_c)/H, so each day's kernel is applied to two sums over periods
    # rather than to every period; the one period straddling H is weighed apart.
    entry = walk.entry_vector(dens)
    a_sum, b_sum, partial = zeros(walk.n), zeros(walk.n), None
    u = entry
    for j in range(j_max):
        t0 = j * C.tau_c
        if horizon is not None:
            if t0 >= horizon:
                break
            if t0 + C.tau_c > horizon:
                partial = (t0, u)
                break
        add(a_sum, 1.0 if horizon is None else (horizon - t0) / horizon, u)
        add(b_sum, 1.0, u)
        if sum(u) < eps and j >= 40:
            break
        u = walk.step(u)
    moves = [DepthWalk(nu, s, C.tau_c * k / D, h=h, x_max=x_max) for k in range(1, D + 1)]
    P = max(wk.D for wk in moves)
    acc = zeros(walk.n + 2 * P)         # cell i - P, centre (i - P + 0.5) h
    add(acc, 1.0, entry, P)             # the delivery day
    for k, wk in enumerate(moves, 1):
        dt, at = C.tau_c * k / D, P - wk.D
        add(acc, 1.0, spread(a_sum, wk), at)
        if horizon is not None:
            add(acc, -dt / horizon, spread(b_sum, wk), at)
            if partial is not None and horizon - partial[0] - dt > 0:
                add(acc, (horizon - partial[0] - dt) / horizon, spread(partial[1], wk), at)
    acc = [float(a) for a in acc]
    above = sum(acc[:P])
    bins = [0.0] * (len(edges) - 1)
    below = mean_x = 0.0
    for i in range(P, len(acc)):
        x = (i - P + 0.5) * h
        b = min(len(bins) - 1, max(0, sum(1 for e in edges[1:] if x >= e)))
        bins[b] += acc[i]
        below += acc[i]
        mean_x += acc[i] * x
    return above / (above + below), [b / below for b in bins], mean_x / below


def split_beta(C, measure, horizon=None, nz=2001, zmax=8.0, **census_kw):
    """(up-beta, down-beta) of standing inventory against the underlying.

    The one risk statistic the article reports, and it answers the question a
    reader arriving from the covered-call literature asks first.  Over one call
    period a lot at depth x holds a share and owes a call struck at e^x times
    today's price, so per unit of the lot's own market value

        underlying simple return   u = e^R - 1
        the lot's payoff change    p = min(e^R, e^x) - 1

    with R the period's log return.  Each side is an ordinary least-squares
    slope of p on u over that side's returns, census-weighted over depth --
    a regression WITH an intercept, the estimator that reproduces BXM's
    published 0.46 / 0.85 from the index's own history, and the one
    `bxm_beta.py` applies to the model's buy-write.  Taking the ratio of
    conditional means instead (an up/down *capture* ratio) reads about seven
    points higher on the up side and is a different statistic.

    The lot's return includes its premium, as a published beta's does: p
    above plus c_c(x).  At one volatility that changes nothing -- the premium
    depends on x alone, and x is independent of R, so the intercept absorbs
    it -- which is why it is left out of the integral.  Once volatility moves
    it no longer does: the premium is larger in turbulent months, which carry
    the large moves, and `wheel_sim.py --scenario stochvol` measures what that
    does to both slopes.

    **Down-beta is exactly 1.** Below its strike a lot is pure stock: p = u for
    every u < 0, so both the slope and the intercept are exact, at 1 and 0, in
    every configuration and under either estimator -- at one volatility, and
    with the premium left out at any.  That is the covered-call "downside
    protection" claim refuted inside the model -- the premium is the only
    cushion, and it is one period's premium against the whole decline.
    Inventory is not the whole book, though: see `book_delta`, where the short
    put carries the total past 1.

    Under the moving volatility (C.vol) the premium is included, as a published
    beta's is and as `wheel_sim.py` reports it, since it then pairs with the size
    of the move (`_vol_split_beta`).
    """
    if C.vol != "constant":
        return _vol_split_beta(C, horizon)
    if census_kw.get("h") is None:     # the near grid's pair, as figures (TODO II-32)
        return _near_pair(split_beta, C, (measure, horizon, nz, zmax), census_kw)
    m, s = C.world(measure)
    mu_r, sd_r = (m - s**2 / 2) * C.tau_c, s * sqrt(C.tau_c)
    xs, wts = census_weights(C, measure, horizon, **census_kw)
    total = sum(wts)
    dz = 2 * zmax / nz
    zs = [-zmax + (i + 0.5) * dz for i in range(nz)]
    pdf = [phi(z) * dz for z in zs]
    # Per side: weight, and the four sums an OLS slope needs.
    acc = {side: [0.0] * 5 for side in ("up", "dn")}
    for x, wx in zip(xs, wts):
        if wx <= 0.0:
            continue
        wx /= total
        ex = exp(x)
        for z, pz in zip(zs, pdf):
            er = exp(mu_r + sd_r * z)
            u = er - 1.0
            if u == 0.0:
                continue
            p = min(er, ex) - 1.0
            a = acc["up" if u > 0 else "dn"]
            w = wx * pz
            a[0] += w
            a[1] += w * p
            a[2] += w * u
            a[3] += w * p * u
            a[4] += w * u * u
    out = []
    for side in ("up", "dn"):
        w, sp, su, spu, suu = acc[side]
        mp, mu_ = sp / w, su / w
        out.append((spu / w - mp * mu_) / (suu / w - mu_ * mu_))
    return out[0], out[1]


def book_delta(C, measure, shock, horizon=None, **census_kw):
    """(inventory delta, short-put delta) of the standing book after a shock.

    The betas above are inventory-only and terminal; this is the whole book,
    marked, and it is where the reversal is visible directly rather than as a
    regression coefficient.  Strikes are frozen at the pre-shock price, so a
    fall pushes every call further out of the money and each lot's delta back
    toward a full share, while a rise does the opposite.  Deltas are in share
    units: divide by `economics()['mv_capital']` for a figure per unit of
    capital.

    The short put is the leg that matters on the downside.  Its delta runs to
    +1 as it goes into the money -- the operator holds the shares *and* owes on
    a put that is losing -- which is what takes the book past fully exposed.

    Both option legs carry the e^(-delta*tau) discount on their stock leg, for
    the reason given at `put_delta`; the share the lot actually holds does not,
    because its holder does collect the dividends.  The call leg's discount
    runs over tau_c rather than tau_p, so it is the larger of the two.
    """
    if C.vol == "constant" and census_kw.get("h") is None:   # the pair (TODO II-32)
        return _near_pair(book_delta, C, (measure, shock, horizon), census_kw)
    m, s = C.world(measure)
    xs, wts = census_weights(C, measure, horizon, **census_kw)
    total = sum(wts)
    spot = 1.0 + shock
    disc_c, disc_p = exp(-C.delta * C.tau_c), exp(-C.delta * C.tau_p)
    inv = 0.0
    for x, wx in zip(xs, wts):
        if wx <= 0.0:
            continue
        d1 = ((log(spot) - x + (C.r - C.delta + C.sigma_iv**2 / 2) * C.tau_c)
              / (C.sigma_iv * sqrt(C.tau_c)))
        inv += (wx / total) * (1.0 - disc_c * N(d1))
    k = strike(C, measure)
    d1p = ((log(spot / k) + (C.r - C.delta + C.sigma_iv**2 / 2) * C.tau_p)
           / (C.sigma_iv * sqrt(C.tau_p)))
    return inv, disc_p * N(-d1p)


def _gauss_legendre(n):
    """Nodes and weights of n-point Gauss-Legendre on [-1, 1], by Newton."""
    nodes, weights = [], []
    for i in range(1, n + 1):
        x = cos(pi * (i - 0.25) / (n + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-15:
                break
        nodes.append(x)
        weights.append(2 / ((1 - x * x) * dp * dp))
    return nodes, weights


_GL = _gauss_legendre(48)


def life_delta(C, measure, x, tau, put=False):
    """An option's dollar delta averaged over its life, per unit of the price at sale.

        D  =  e^(r*tau) * E[ integral_0^tau e^(-r*t) * Delta_t * S_t dt ] / tau,

    the expectation at the world's drift and Delta_t the option's Black-Scholes
    delta at the time left, so that by Black-Scholes's own dynamics

        E[payoff] - E_Q[payoff]  =  D * (mu - r) * tau          exactly,

    the identity book_delta()'s delta at sale holds only to first order.  A
    call struck at e^x of the price at sale, or with `put` the short put's
    exposure, N(-d1) in place of N(d1).  Inside, E[S_t * N(alpha + beta*ln S_t)]
    is closed form for a lognormal S_t; across the life, Gauss-Legendre, the
    integrand being smooth because the expectation smooths delta's step at
    expiry.
    """
    m, s = C.world(measure)
    siv, carry = C.sigma_iv, C.r - C.delta + C.sigma_iv**2 / 2
    nodes, weights = _GL
    acc = 0.0
    for z, wz in zip(nodes, weights):
        t = (z + 1) * tau / 2
        u = tau - t
        a, b2 = (m - s * s / 2) * t, s * s * t
        alpha = (-x + carry * u) / (siv * sqrt(u))
        beta = 1 / (siv * sqrt(u))
        e_s = exp(a + b2 / 2)                                    # E[S_t]
        e_sn = e_s * N((alpha + beta * (a + b2)) / sqrt(1 + beta * beta * b2))
        dollar_delta = exp(-C.delta * u) * ((e_s - e_sn) if put else e_sn)
        acc += wz * exp(-C.r * t) * dollar_delta
    return exp(C.r * tau) * acc / 2


def book_delta_life(C, measure, horizon=None, **census_kw):
    """(inventory delta, short-put delta) of the book, each option's averaged over its life.

    book_delta() takes every option's delta at the moment it is sold, which is
    what a broker's screen shows and what the article calls the shortcut.  An
    option's delta drifts over its life, and Black-Scholes's result -- an
    instrument's expected excess return is its delta times the stock's -- holds
    with the delta it has at each moment.  Averaged that way (`life_delta`), the
    book's delta makes the true excess exactly delta*(mu - r) less the
    withholding leak, which verify_examples.py checks at every horizon.

    In share units, as book_delta(); the put's is scaled by tau_p/T, the share
    of the time a put is live.  No shock: this is the book as it stands.

    Under the moving volatility (C.vol) the delta runs through the price and
    through the volatility the price moves (`_vol_book_delta_life`, its `channel`
    in census_kw).
    """
    if C.vol != "constant":
        return _vol_book_delta_life(C, horizon, **census_kw)
    if census_kw.get("h") is None:     # the near grid's pair, as figures (TODO II-32)
        return _near_pair(book_delta_life, C, (measure, horizon), census_kw)
    xs, wts = census_weights(C, measure, horizon, **census_kw)
    total = sum(wts)
    inv = sum((wx / total) * (1.0 - life_delta(C, measure, x, C.tau_c))
              for x, wx in zip(xs, wts) if wx > 0.0)
    put = life_delta(C, measure, log(strike(C, measure)), C.tau_p, put=True)
    return inv, put * C.tau_p / C.cadence


def trapped_fraction(C, measure, zero_depth=False):
    """P(J = infinity): the share of lots that never come back, when nu <= 0.

    Continuous escape probability with Siegmund's boundary shift, averaged
    over the entry law in closed form:
        1 - E[exp(-theta*(x0 + beta*sigma*sqrt(tau_c)))],  theta = 2|nu|/sigma^2.

    This is eq:trapped as the article displays it, and it is an approximation
    twice over -- BETA is a far-barrier constant used at b = 0.28 of a step,
    and e^(-theta*E[R]) is not E[e^(-theta*R)].  Both err the same way, so it
    reads low: 7.8% at the entry law, 17.6% with `zero_depth`, where the entry
    depth goes and the grid tax is all that is left of the exponent.  See
    trapped_fraction_walk() for the figure the article quotes and
    trapped_zero_depth() for the published value of the second.
    """
    m, s = C.world(measure)
    nu = m - s**2 / 2
    if nu > 0:
        return 0.0
    theta = 2 * abs(nu) / s**2
    if zero_depth:
        return 1 - exp(-theta * BETA * s * sqrt(C.tau_c))
    k = strike(C, measure)
    mean_z = (m - s**2 / 2) * C.tau_p
    sd_z = s * sqrt(C.tau_p)
    alpha = (log(k) - mean_z) / sd_z
    sc = s * sqrt(C.tau_c)
    # E[e^{-theta*x0}] with x0 = ln k - z, z truncated normal below ln k.
    e_x0 = (k ** -theta) * exp(theta * mean_z + theta**2 * sd_z**2 / 2) \
        * N(alpha - theta * sd_z) / N(alpha)
    return 1 - exp(-theta * BETA * sc) * e_x0


def trapped_zero_depth(C, measure):
    """P(M = 0): the trapped fraction in the limit of zero entry depth.

    Janssen & van Leeuwaarden (2007) theorem 1, in closed form:

        P(M = 0) = sqrt(2)*theta * exp{ (theta/sqrt(2*pi)) *
                     sum_r zeta(1/2 - r) (-theta^2/2)^r / (r! (2r+1)) }

    where M is the all-time maximum of the Gaussian random walk with drift
    -theta per step.  Write a lot's *recovery* from its entry depth in units of
    one period's step and that walk is exactly what it follows, with
    theta = |nu|*sqrt(tau_c)/sigma; a lot escapes if and only if the recovery
    ever reaches b = x0/(sigma*sqrt(tau_c)).  So trapped = P(M < b), and this
    is its b -> 0 end -- the strike set so far out that assignment lands at no
    depth at all.

    It is the one point where the exact answer is published rather than
    measured, which is why it is the second frozen case: a route that
    reproduces the entry-law figure but misses this endpoint has the shape
    wrong rather than the constant.  eq:trapped is 17.6% low here, and the
    shortfall factor sqrt(2)*BETA has no parameters left in it -- the closed
    form is worst exactly where an operator would go to escape the problem.

    Zero when nu > 0, matching trapped_fraction: nothing is trapped when lots
    return.  The formula is continuous into that: theta -> 0 sends it to 0 too,
    which is right, since a driftless walk reaches every level eventually.
    """
    m, s = C.world(measure)
    nu = m - s**2 / 2
    if nu > 0:
        return 0.0
    theta = abs(nu) * sqrt(C.tau_c) / s
    ser, power, fact = 0.0, 1.0, 1.0
    for r, z in enumerate(ZETA_HALF):
        if r:
            power *= -theta**2 / 2
            fact *= r
        ser += z * power / (fact * (2 * r + 1))
    return sqrt(2) * theta * exp(theta / sqrt(2 * pi) * ser)


def _trapped_run(C, measure, h, x_max, tol, j_max, zero_depth):
    """One grid's reading of the trapped fraction, as a bracket.

    Run the killed walk with no barrier shift anywhere.  Lots that never come
    back drift deeper forever, so they leave through x_max rather than through
    the exit -- which makes the mass DepthWalk drops the very quantity wanted,
    not an error term.  Mass still live at depth x is trapped with probability
    at least 1 - e^(-gamma*x), the continuously-monitored escape probability,
    which overstates escape because a grid misses crossings; and at most 1.
    That is the bracket, and it closes long before the mass does.
    """
    m, s = C.world(measure)
    nu = m - s**2 / 2
    gamma = 2 * abs(nu) / s**2
    walk = DepthWalk(nu, s, C.tau_c, h=h, x_max=x_max)
    if zero_depth:
        u = [0.0] * walk.n
        u[0] = 1.0                      # a point mass in the lowest cell, x = h/2
        if _np is not None:
            u = _np.array(u)
    else:
        _, _, _, dens = entry_law(C, measure)
        u = walk.entry_vector(dens)
    esc = [exp(-gamma * x) for x in walk.xs]
    if _np is not None:
        esc = _np.array(esc)
    above = gap = 0.0
    for j in range(j_max):
        above += walk.escaped(u)
        u = walk.step(u)
        gap = float(u @ esc) if _np is not None else \
            sum(ui * ei for ui, ei in zip(u, esc))
        if gap < tol:
            break
    live = float(u.sum()) if _np is not None else sum(u)
    return above + live - gap, above + live, j + 1


def trapped_fraction_walk(C, measure, h=0.02, x_max=20.0, tol=1e-6,
                          j_max=200000, zero_depth=False):
    """P(J = infinity) read off the walk itself, with no barrier shift.

    trapped_fraction() is eq:trapped: the continuous escape probability with
    Siegmund's shift standing in for the overshoot, averaged over the entry
    law.  Both of those steps are approximations at the barrier distance the
    article works at -- BETA is a b -> infinity constant applied at b = 0.28,
    and e^(-gamma*E[R]) is not E[e^(-gamma*R)] -- and together they run 7.8%
    low.  This runs the walk instead and is the figure section 07 quotes.

    x_max = 20 is not a convergence knob but an accuracy one: mass leaving
    through it is credited as trapped, and its true escape probability is
    e^(-gamma*x_max) = 1.6e-4 at the section's case, so the credit costs 7e-6
    of a 0.044 answer.  Halving it to 10 would cost 5e-4 and is not enough.

    Richardson-extrapolated in h for the same reason stationary() is: the
    absorbing boundary sits on cell centres, so a lot is held marginally too
    long and the bias is O(h^2) and positive -- 0.0453 / 0.0446 / 0.0444 at
    h = 0.04 / 0.02 / 0.01, a clean factor of four per halving.  With
    `zero_depth` the entry point is itself the lowest cell, at h/2 rather than
    at 0, so the error is O(h) and the extrapolation is linear; that case is a
    check against trapped_zero_depth()'s published closed form rather than a
    figure, and it is the slower way to a number already known exactly.
    """
    m, s = C.world(measure)
    if m - s**2 / 2 > 0:
        return {"trapped": 0.0, "bracket": 0.0, "steps": 0, "h": h,
                "method": "nu > 0: lots return, nothing is trapped"}
    lo_c, hi_c, n_c = _trapped_run(C, measure, h, x_max, tol, j_max, zero_depth)
    lo_f, hi_f, n_f = _trapped_run(C, measure, h / 2, x_max, tol, j_max,
                                   zero_depth)
    val = 2 * lo_f - lo_c if zero_depth else (4 * lo_f - lo_c) / 3
    return {
        "trapped": val, "bracket": max(hi_c - lo_c, hi_f - lo_f),
        "steps": max(n_c, n_f), "h": h,
        "method": f"{'linear' if zero_depth else 'richardson'}"
                  f"({h:g}, {h / 2:g})",
    }


def _time_to_survival_sum(surv, tau_c, need):
    """First t with sum_{j: j*tau_c < t} S_j = `need`, interpolated in-period.

    E[I(t)] = lambda * integral_0^t P(W > s) ds, and the walk holds a lot at
    one depth for a whole call period, so P(W > s) is the step function S_j on
    [j*tau_c, (j+1)*tau_c) and E[I(t)] is piecewise LINEAR between grid points.
    Interpolating inside the period is therefore the model's own continuum
    rather than a smoothing of it, and it is what makes the inverse -- the time
    at which the account reaches a given size -- continuous in that size
    instead of a staircase with one call period of tread.
    """
    acc = 0.0
    for j, S in enumerate(surv):
        if acc + S >= need:
            return (j + (need - acc) / S if S > 0 else j) * tau_c
        acc += S
    return float("inf")


def time_to_fraction(C, occ, frac=0.9):
    """Years for E[I(t)] to reach `frac` of its stationary value."""
    return _time_to_survival_sum(occ["surv"], C.tau_c, frac * occ["E[J]"])


def time_to_inventory(C, occ, lam, target):
    """Years for E[I(t)] to reach `target` LOTS, at arrival rate lam.

    The inverse of the transient inventory curve.  E[I(j*tau_c)] is
    lam*tau_c*sum_{i<j} S_i, so a target in lots is a target in survival-sum
    units after dividing by lam*tau_c; `inf` means the target is above the
    stationary inventory and is never reached.
    """
    if target <= 0:
        return 0.0
    return _time_to_survival_sum(occ["surv"], C.tau_c, target / (lam * C.tau_c))


# ----------------------------------------------------------------------
# A price that partly comes back: the temporary components
#
# drafts/2026-12-08-model-temporary-components-plan.md.  With Config.temp set, the
# log price is a permanent walk plus two temporary components that decay back,
# Ornstein-Uhlenbeck in continuous time, every shock independent of the others:
#
#     X = Q + Z1 + Z2,   dQ = (m - sP^2/2) dt + sP dW,   dZi = -kappa_i Zi dt + s_i dB_i
#
# so E[S] grows at m in the long run, and the instantaneous variance
# sigma^2 = sP^2 + s_1^2 + s_2^2 is the diffusion coefficient options are priced at
# (Lo & Wang 1995: Black-Scholes holds whatever the drift).  The components carry
# shares of the name-specific part of sigma^2 only (decision A).  Under the pricing
# measure the drift goes, and the mean reversion with it, so the walk there is the
# constant one: the variant is the real world's.
#
# Depth measured against the permanent price separates the walk.  With y = x + Z1 + Z2,
# a call period moves y by an ordinary Gaussian step and each component by its own
# AR(1), independently; they meet only at the exit, x' = y' - Z1' - Z2' <= 0.  So the
# lattice is the depth walk run once per node pair, mixed by the components'
# transitions, with the nodes on multiples of the depth step so that the exit falls on
# cell edges.  Both components are carried exactly.  Decision B folded the fast one
# into each period's noise from the second period on, and wheel_sim.py --scenario
# temporary rejected it: the folded increments' variance piles up where the true ones
# telescope, and a lot still held at a call date is one whose fast component sat low,
# which comes back in the next period -- 15bp of excess at 30 years (TODO III-1).  The
# strike is set from the put week's unconditional law (decision C), so p* is exactly
# the long-run assignment rate.
# ----------------------------------------------------------------------

TEMP_SESSIONS = 252.0          # sessions a year: the half-lives are measured in sessions
TEMP_NODE_SDS = 4.5            # each component's nodes reach this many stationary sds
_ERFC_V = None


def _ncdf_v(x):
    """N(x) elementwise, to math.erfc's precision (numpy has no erf of its own)."""
    global _ERFC_V
    if _ERFC_V is None:
        from math import erfc
        _ERFC_V = _np.vectorize(erfc, otypes=[float])
    return 0.5 * _ERFC_V(-_np.asarray(x, float) / sqrt(2.0))


def _temp_on(C, measure):
    """True where the temporary components act: Config.temp set, in the real world."""
    if C.temp == "none" or measure != "P":
        return False
    if C.temp != "fitted":
        raise ValueError(f"unknown temp {C.temp!r}: none, fitted")
    if C.vol != "constant":
        raise ValueError("the temporary components are kept apart from the moving "
                         "volatility (decision D)")
    if _np is None:
        raise ImportError("the temporary components need numpy")
    return True


def _temp_params(C):
    """The components in continuous time: for "fast" and "slow" the rate kappa (/year),
    the instantaneous variance rate s^2 and the stationary variance v = s^2/(2 kappa);
    "sp2" the permanent rate.  A share is measured on DAILY name-specific returns, and a
    component reverting within the day shows less of its variance there than it carries,
    so it is grossed up by kappa*dt / (1 - e^-kappa*dt): x1.07 at a five-session
    half-life, x1.005 at 63."""
    dt = 1.0 / TEMP_SESSIONS
    idio = C.temp_idio * C.sigma ** 2
    out = {}
    for name, (share, half_life) in (("fast", C.temp_fast), ("slow", C.temp_slow)):
        kap = log(2.0) / (half_life * dt)
        s2 = share * kap * dt / (1.0 - exp(-kap * dt)) * idio
        out[name] = (kap, s2, s2 / (2.0 * kap))
    out["sp2"] = C.sigma ** 2 - out["fast"][1] - out["slow"][1]
    if out["sp2"] <= 0:
        raise ValueError("the temporary components carry all of sigma^2")
    return out


def _temp_put(C):
    """The put's week under the temporary components.  Over the week, from a sale at a
    stationary state, the log return is exactly Gaussian: mean (m - sP^2/2) tau_p and
    variance sP^2 tau_p + sum 2 v_i (1 - e^-kappa_i tau_p).  Every closed form of the
    constant model's entry holds with that mean and spread, and the strike is set from
    it (decision C)."""
    P = _temp_params(C)
    m, tp = C.mu - C.delta, C.tau_p
    M = (m - P["sp2"] / 2) * tp
    V = P["sp2"] * tp + sum(2 * v * (1 - exp(-kap * tp)) for kap, _, v in (P["fast"], P["slow"]))
    sd = sqrt(V)
    alpha = Ninv(C.p_star)
    k = exp(M + sd * alpha)
    Z = N(alpha)
    mean_x0 = log(k) - M + sd * phi(alpha) / Z

    def dens(x):
        return phi((log(k) - x - M) / sd) / (sd * Z) if x > 0 else 0.0

    growth = exp(M + V / 2)                    # E[S'/S] over the week, unconditionally
    return {
        "M": M, "V": V, "k": k, "law": (k, Z, mean_x0, dens), "x0": mean_x0,
        "x0 median": sd * (alpha - Ninv(C.p_star / 2)),
        "basis ratio": k * exp(-M + V / 2) * N(alpha + sd) / Z,
        "depth factor": growth * N(alpha - sd) / (k * Z),
        "d": 1 - growth * N(alpha - sd) / Z,
    }


def _temp_drift_exposure(C, Pm, x, tau, E1, V1, E2, V2, put=False):
    """E_P - E_Q of a short option's payoff under the temporary components, per unit of
    the price at its sale: an option struck at e^x of it, life tau, the components at
    sale Gaussian, Z_i ~ N(E_i, V_i) (arrays broadcast).  By Black-Scholes's own dynamics,
    which hold whatever the drift so long as sigma is the diffusion coefficient,

        E_P - E_Q  =  e^(r*tau) * integral_0^tau e^(-r*t) E[ Delta_t * S_t * (mu_t - r) ] dt

    with the stock's conditional expected return mu_t = mu + (s1^2 + s2^2)/2 - kappa1 Z1_t
    - kappa2 Z2_t.  Given the state at sale, L = ln(S_t/S_0), Z1_t and Z2_t are jointly
    Gaussian, so E[e^L N(alpha + beta L) Z_i] = E[Z_i,t] G0 + c_i (G0 + beta G1), c_i the
    covariance of Z_i,t with L (Stein's lemma), G0 = E[e^L N(.)] and G1 = E[e^L phi(.)];
    across the life, Gauss-Legendre, as life_delta().  For a call it is minus the short
    call's excess; with `put` it is the short put's excess, its delta N(-d1).  At zero
    share it is life_delta() * (mu - r) * tau.

    Returns (that, the plain exposure): the same integral without the drift, the life
    delta life_delta() would give times tau, from the same state.  Their ratio is the
    drift the option's delta is earned at, which is where the selection shows."""
    kap1, s1, v1 = Pm["fast"]
    kap2, s2, v2 = Pm["slow"]
    sp2 = Pm["sp2"]
    m = C.mu - C.delta
    A = C.mu - C.r + (s1 + s2) / 2
    siv, carry = C.sigma_iv, C.r - C.delta + C.sigma_iv ** 2 / 2
    nodes, weights = _GL
    acc = expo = 0.0
    for z, wz in zip(nodes, weights):
        t = (z + 1) * tau / 2
        u = tau - t
        f1, f2 = exp(-kap1 * t), exp(-kap2 * t)
        a = (m - sp2 / 2) * t + (f1 - 1) * E1 + (f2 - 1) * E2
        b2 = (sp2 * t + (f1 - 1) ** 2 * V1 + v1 * (1 - f1 * f1)
              + (f2 - 1) ** 2 * V2 + v2 * (1 - f2 * f2))
        c1 = f1 * (f1 - 1) * V1 + v1 * (1 - f1 * f1)       # Cov(Z1_t, L)
        c2 = f2 * (f2 - 1) * V2 + v2 * (1 - f2 * f2)
        drift = A - kap1 * f1 * E1 - kap2 * f2 * E2         # E[mu_t - r], less the covariances
        alpha = (-x + carry * u) / (siv * sqrt(u))
        beta = 1 / (siv * sqrt(u))
        es = _np.exp(a + b2 / 2)
        sd = _np.sqrt(1 + beta * beta * b2)
        arg = (alpha + beta * (a + b2)) / sd
        g0 = es * _ncdf_v(arg)
        g1 = es * _np.exp(-arg * arg / 2) / (sqrt(2 * pi) * sd)
        call = drift * g0 - (kap1 * c1 + kap2 * c2) * (g0 + beta * g1)
        val = es * (drift - kap1 * c1 - kap2 * c2) - call if put else call
        w = wz * exp(-C.r * t - C.delta * u)
        acc = acc + w * val
        expo = expo + w * (es - g0 if put else g0)
    return exp(C.r * tau) * acc * tau / 2, exp(C.r * tau) * expo * tau / 2


def _temp_tauchen(zl, v, f):
    """Node-to-node transition of an AR(1) z' = f z + N(0, v (1 - f^2)) on nodes zl, edges
    midway between them (Tauchen)."""
    if zl.size == 1:
        return _np.ones((1, 1))
    sd = sqrt(v * (1 - f * f))
    edges = _np.concatenate(([-_np.inf], (zl[:-1] + zl[1:]) / 2, [_np.inf]))
    return _np.diff(_ncdf_v((edges[None, :] - f * zl[:, None]) / sd), axis=1)


def _temp_walk(C, h, x_max, j_max, eps, min_steps):
    """occupation() under the temporary components, on one grid of step h.

    The state is (Z1, Z2, y), y = x + Z1 + Z2 the depth measured against the permanent
    price, and both components on nodes l*h so that the exit, x' = y' - Z1' - Z2' <= 0,
    falls on cell edges.  Over a call period y takes an ordinary Gaussian step, the
    permanent one, and each component its own AR(1) (Tauchen), all independently: the
    walk is the constant one's convolution, on every node pair, mixed by two small
    transitions.  With every component carried, each period's figures are closed forms
    in the state, and both exact tests hold on it."""
    Pm = _temp_params(C)
    kap1, s1, v1 = Pm["fast"]
    kap2, s2, v2 = Pm["slow"]
    sp2 = Pm["sp2"]
    put = _temp_put(C)
    k, Mp, Vp = put["k"], put["M"], put["V"]
    lnk = log(k)
    m = C.mu - C.delta
    tp, tc = C.tau_p, C.tau_c
    f1p, f2p = exp(-kap1 * tp), exp(-kap2 * tp)
    f1c, f2c = exp(-kap1 * tc), exp(-kap2 * tc)
    Mc = (m - sp2 / 2) * tc
    # The stock's expected return given the components, mu_t = mu + (s1^2 + s2^2)/2 -
    # kappa1 Z1 - kappa2 Z2; over a period from (z1, z2) it accrues the constant part less
    # z1 (1 - f1c) + z2 (1 - f2c).  The ledger books appreciation at the price ruling as it
    # accrues (economics()), so that integral is what a held share appreciates.
    m_bar = m + (s1 + s2) / 2
    n = int(round(x_max / h))
    L1 = int(ceil(TEMP_NODE_SDS * sqrt(v1) / h)) if v1 > 0 else 0
    L2 = int(ceil(TEMP_NODE_SDS * sqrt(v2) / h)) if v2 > 0 else 0
    z1, z2 = _np.arange(-L1, L1 + 1) * h, _np.arange(-L2, L2 + 1) * h
    n1, n2 = z1.size, z2.size
    off = L1 + L2
    ny = n + 2 * off                                  # y cell a holds y in [(a - off) h, ...)
    ix = (_np.arange(ny)[None, None, :] - off - _np.arange(-L1, L1 + 1)[:, None, None]
          - _np.arange(-L2, L2 + 1)[None, :, None])  # x's cell, per (l1, l2, a)
    live = (ix >= 0) & (ix < n)
    above = ix >= n
    cell = _np.clip(ix, 0, n - 1)
    xs = (_np.arange(n) + 0.5) * h
    cc = _np.array([call_premium(C, x) for x in xs])
    T1, T2 = _temp_tauchen(z1, v1, f1c), _temp_tauchen(z2, v2, f2c)

    def exit_stats(x, meanR, varR):
        """(P exit, E[e^x (e^-X - 1); exit], E[X; exit]) with X = x - R, R ~ N(meanR, varR),
        as DepthWalk's per-cell exit figures."""
        sc = sqrt(varR)
        mu_x = x - meanR
        p = _ncdf_v(-mu_x / sc)
        cost = _np.exp(x) * (_np.exp(-mu_x + sc * sc / 2) * _ncdf_v((sc * sc - mu_x) / sc) - p)
        depth = mu_x * p - sc * _np.exp(-(mu_x / sc) ** 2 / 2) / sqrt(2 * pi)
        return p, cost, depth

    # Each period's figures as closed forms in (z1, z2, x), then laid on the walk's cells.
    Z1g, Z2g, Xg = z1[:, None, None], z2[None, :, None], xs[None, None, :]
    meanR = Mc + (f1c - 1) * Z1g + (f2c - 1) * Z2g     # E[R | Z1, Z2] over the period
    VR = sp2 * tc + v1 * (1 - f1c * f1c) + v2 * (1 - f2c * f2c)
    drag = Z1g * (1 - f1c) + Z2g * (1 - f2c)          # the components' pull over it
    shape = (n1, n2, n)
    p_g, cost_g, depth_g = (_np.broadcast_to(a, shape) for a in exit_stats(Xg, meanR, VR))
    # Black-Scholes's side, per lot-period: the shares' (mu_t - r) as accrued, less the
    # short call's E_P - E_Q (_temp_drift_exposure), the components known at the start.
    call_dx, call_expo = _temp_drift_exposure(C, Pm, Xg, tc, Z1g, 0.0, Z2g, 0.0)
    dx_g = (C.mu - C.r + (s1 + s2) / 2) * tc - drag - call_dx
    ex_g = tc - call_expo                             # the lot's delta, shares less call

    def lay(g):
        return _np.where(live, _np.take_along_axis(_np.broadcast_to(g, shape), cell, axis=2), 0.0)

    p_ex, cost_ex, depth_ex, dx, ex = (lay(g) for g in (p_g, cost_g, depth_g, dx_g, ex_g))
    appr = _np.where(live, m_bar - drag / tc, 0.0)
    prem = _np.where(live, cc[cell], 0.0)
    xstate = _np.where(live, (ix + 0.5) * h, 0.0)
    basis = _np.where(live, _np.exp(xstate), 0.0)

    # The permanent step: y' = y - dQ, dQ ~ N(Mc, sp2 tc), DepthWalk's kernel and reach.
    c, sc = -Mc, sqrt(sp2 * tc)
    D = int(ceil((6.0 * sc + abs(c)) / h))
    kern = _np.array([N((d * h + h / 2 - c) / sc) - N((d * h - h / 2 - c) / sc)
                      for d in range(-D, D + 1)])
    kern[kern <= 1e-13] = 0.0                       # DepthWalk's rule, so the limit is exact
    nfft = 1 << int(ceil(log(ny + 2 * D + 1, 2)))
    kern_f = _np.fft.rfft(kern, nfft)

    def step(U):
        if n1 * n2 == 1:                              # the constant walk's own arithmetic
            conv = _np.convolve(U[0, 0], kern)[D:D + ny][None, None, :]
        else:
            conv = _np.fft.irfft(_np.fft.rfft(U, nfft, axis=2) * kern_f, nfft, axis=2)[:, :, D:D + ny]
        U = _np.tensordot(T1, conv, axes=([0], [0]))                       # (l1', l2, a)
        return _np.tensordot(T2, U, axes=([0], [1])).transpose(1, 0, 2)    # (l1', l2', a)

    # The entry: (x0, Z1, Z2) at assignment.  (R_p, Z1, Z2) at the week's end are jointly
    # Gaussian from a stationary sale, R_p = ln k - x0 < ln k; Z2 given R_p, then Z1 given
    # both, each laid on its nodes' cells.
    c1, c2 = v1 * (1 - f1p), v2 * (1 - f2p)          # Cov(R_p, Z_i at expiry)
    r = lnk - xs
    w_r = _np.exp(-(r - Mp) ** 2 / (2 * Vp))         # the density of R_p, up to a constant
    if n2 > 1:
        e2 = _np.concatenate(([-_np.inf], (z2[:-1] + z2[1:]) / 2, [_np.inf]))
        mz = c2 * (r - Mp) / Vp
        pz = _np.diff(_ncdf_v((e2[None, :] - mz[:, None]) / sqrt(v2 - c2 * c2 / Vp)), axis=1)
    else:
        pz = _np.ones((n, 1))
    det = Vp * v2 - c2 * c2 if n2 > 1 else Vp
    b_r = c1 * (v2 if n2 > 1 else 1.0) / det
    b_z = -c1 * c2 / det if n2 > 1 else 0.0
    if n1 > 1:
        E1 = b_r * (r - Mp)[:, None] + b_z * z2[None, :]                   # (n, n2)
        Var1 = v1 - c1 * b_r
        e1 = _np.concatenate(([-_np.inf], (z1[:-1] + z1[1:]) / 2, [_np.inf]))
        p1 = _np.diff(_ncdf_v((e1[None, None, :] - E1[:, :, None]) / sqrt(Var1)), axis=2)
    else:
        p1 = _np.ones((n, n2, 1))
    W = w_r[:, None, None] * pz[:, :, None] * p1      # (x0 cell, l2, l1)
    W = (W / W.sum()).transpose(2, 1, 0)              # (l1, l2, x0 cell), per lot
    U = _np.zeros((n1, n2, ny))
    for i1 in range(n1):
        for i2 in range(n2):
            U[i1, i2, i1 + i2:i1 + i2 + n] = W[i1, i2]

    seq = {key: [] for key in ("surv", "prem", "basis", "exitcost", "exits", "depth",
                               "exitdepth", "appr", "dx", "expo")}
    escaped = 0.0
    for j in range(j_max):
        S = float(U.sum())
        seq["surv"].append(S)
        seq["prem"].append(float((U * prem).sum()))
        seq["basis"].append(float((U * basis).sum()))
        seq["exitcost"].append(float((U * cost_ex).sum()))
        seq["exits"].append(float((U * p_ex).sum()))
        seq["depth"].append(float((U * xstate).sum()) / S if S > 0 else float("nan"))
        seq["exitdepth"].append(float((U * depth_ex).sum()))
        seq["appr"].append(float((U * appr).sum()))
        seq["dx"].append(float((U * dx).sum()))
        seq["expo"].append(float((U * ex).sum()))
        if S < eps and j >= min_steps:
            break
        U = step(U)
        escaped += float(U[above].sum())
        U = _np.where(live, U, 0.0)

    def close(s, win=10):
        total = sum(s)
        if len(s) < win + 2 or s[-1 - win] <= 0:
            return total, None
        ratio = (s[-1] / s[-1 - win]) ** (1.0 / win)
        if ratio < 1.0:
            total += s[-1] * ratio / (1 - ratio)
        return total, ratio

    EJ, r_s = close(seq["surv"])
    Eprem, r_p = close(seq["prem"])
    Ebasis, r_b = close(seq["basis"])
    Ecost, _ = close(seq["exitcost"])
    Eexits, _ = close(seq["exits"])
    Edepth, _ = close(seq["exitdepth"])
    Eappr, _ = close(seq["appr"])
    Edx, _ = close(seq["dx"])
    Eexpo, _ = close(seq["expo"])
    c_p = bs_put(k, tp, C.sigma_iv, C.r, C.delta)
    put_dx, put_expo = _temp_drift_exposure(C, Pm, lnk, tp, 0.0, v1, 0.0, v2, put=True)
    return {
        "nu": m - C.sigma ** 2 / 2, "m": m, "sigma": C.sigma, "steps": len(seq["surv"]),
        "surv": seq["surv"], "prem": seq["prem"], "basis": seq["basis"],
        "exitcost": seq["exitcost"], "exitdepth": seq["exitdepth"], "depth": seq["depth"],
        "appr": seq["appr"], "E[appr]": Eappr, "dx": seq["dx"], "E[dx]": Edx,
        "expo": seq["expo"], "E[expo]": Eexpo,
        "E[overshoot]": -Edepth / Eexits if Eexits > 0 else float("nan"),
        "E[J]": EJ, "E[prem]": Eprem, "E[basis]": Ebasis, "E[exitcost]": Ecost,
        "P[exit]": Eexits, "ratio": (r_s, r_p, r_b), "escaped": escaped,
        "h": h, "x_max": x_max, "q(x0)": 1 - seq["surv"][1] if len(seq["surv"]) > 1 else float("nan"),
        "temp": C.temp, "nodes": (n1, n2),
        "entry": {"k": k, "p": C.p_star, "x0": put["x0"], "c_p": c_p,
                  "mark": k - 1.0 + put["d"], "d": put["d"],
                  # the short put's E_Q - E_P from a sale at a stationary state, and
                  # its plain exposure
                  "dx": float(put_dx), "expo": float(put_expo)},
    }


TEMP_VERSION = 2                # the walk's cache; raise it whenever _temp_walk's output moves
                                # 2: each lot's plain life delta (expo)
TEMP_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "data", "temp")
_TEMP_MEMO = {}


def _temp_key(C, h, x_max, j_max, eps, min_steps):
    """(key text, cache path) of a temporary-components walk."""
    import hashlib
    import json
    from dataclasses import asdict
    key = dict(asdict(C), h=h, x_max=x_max, j_max=j_max, eps=eps, min_steps=min_steps,
               version=TEMP_VERSION)
    key.pop("label", None)
    text = json.dumps(key, sort_keys=True)
    return text, os.path.join(TEMP_CACHE, "walk-" + hashlib.sha1(text.encode()).hexdigest()[:12]
                              + ".json")


def temp_cached(C, h, x_max=4.0, j_max=8000, eps=1e-9, min_steps=40):
    """True if that walk is in the cache (or this process's memo).  stationary()'s pair
    -- x_max 20, eps 1e-7 -- takes about forty minutes a regime at the finer step, so
    verify_examples.py reads it only where cached."""
    text, path = _temp_key(C, h, x_max, j_max, eps, min_steps)
    return text in _TEMP_MEMO or os.path.exists(path)


def _temp_walk_cached(C, h, x_max, j_max, eps, min_steps):
    """_temp_walk from the cache under data/temp/, or run and cached there: keyed by every
    field of the Config and the walk's arguments, and by TEMP_VERSION.  A walk at the near
    grid's finer step takes minutes, and every figure of the variant reads one."""
    import json
    text, path = _temp_key(C, h, x_max, j_max, eps, min_steps)
    if text in _TEMP_MEMO:
        return _TEMP_MEMO[text]
    out = None
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            held = json.load(f)
        if held.get("key") == json.loads(text):
            out = held["occ"]
            out["ratio"] = tuple(out["ratio"])
            out["nodes"] = tuple(out["nodes"])
    if out is None:
        out = _temp_walk(C, h, x_max, j_max, eps, min_steps)
        os.makedirs(TEMP_CACHE, exist_ok=True)
        with open(path + ".tmp", "w", encoding="utf-8", newline="\n") as f:
            json.dump({"key": json.loads(text), "occ": out}, f)
        os.replace(path + ".tmp", path)
    _TEMP_MEMO[text] = out
    return out


def temp_book_delta(C, occ, horizon=None):
    """book_delta_life() under the temporary components: (inventory delta, short-put delta),
    each option's averaged over its life, from the walk's own states -- a lot's per lot of
    the census, the put's scaled by tau_p / T, as there.  What the book is exposed to;
    temp_delta_excess() is what that exposure earns."""
    if not occ.get("temp"):
        raise ValueError("temp_book_delta reads the temporary components' walk")
    if horizon is None:
        expo, held = occ["E[expo]"], occ["E[J]"]
    else:
        w = _time_avg_weights(occ["surv"], C.tau_c, horizon)
        expo = sum(f * wi for f, wi in zip(occ["expo"], w))
        held = sum(f * wi for f, wi in zip(occ["surv"], w))
    return expo / (C.tau_c * held), occ["entry"]["expo"] / C.cadence


def temp_delta_excess(C, occ, horizon=None):
    """Black-Scholes's side of the real-world identity under the temporary components.

    Under a constant drift the wheel's excess is its delta times mu - r (book_delta_life).
    Here the stock's expected return moves with the components, and the identity holds
    with it inside the integral: every position earns E[Delta_t S_t (mu_t - r)].  Returns
    (held, put): the lots' -- shares less their calls -- and the short puts', per year in
    economics()'s units, so that econ_pnl - r * mv_capital = held + put - leak exactly, at
    every horizon and stationary.  The lots' terms take the premiums' weights, as the
    upside surrendered does."""
    if not occ.get("temp"):
        raise ValueError("temp_delta_excess reads the temporary components' walk")
    lam = occ["entry"]["p"] / C.cadence
    if horizon is None:
        total = occ["E[dx]"]
    else:
        w = _time_avg_weights(occ["surv"], C.tau_c, horizon)
        total = sum(f * wi for f, wi in zip(occ["dx"], w)) / C.tau_c
    return lam * total, occ["entry"]["dx"] / C.cadence


def temp_convexity(C):
    """(s1^2 + s2^2)/2: what the stock's instantaneous expected return averages above mu
    over its stationary states, under the temporary components ([eq:conditional-return]).
    A holding kept at a fixed dollar amount earns it; a share bought and held does not, in
    the long run, since E[S] grows at m."""
    P = _temp_params(C)
    return (P["fast"][1] + P["slow"][1]) / 2


def temp_selection(C, occ, horizon=None):
    """Section 09's reading of the excess under the temporary components, per unit of the
    capital: the generalised identity, excess = E[sum Delta_t (mu_t - r)] - leak, split
    into what the book's delta earns at mu - r less the leak, the same delta times the
    convexity (temp_convexity, earned by every holding the ledger keeps, the benchmark's
    alike), and the selection -- the covariance between the book's delta and the stock's
    conditional return, the lots being deep when the temporary parts sit low.  The
    selection is split again into the held shares' part, their appreciation above a share
    held from a random state, and the options' part, the rest.  The benchmark is section
    09's: the same capital held as the book holds it, its shares' fraction in the stock
    (which earns the convexity too) and the rest in cash."""
    x = economics(C, "P", occ, horizon=horizon)
    cap = x["mv_capital"]
    leak = x["leak"] / cap
    inv, put = temp_book_delta(C, occ, horizon=horizon)
    conv = temp_convexity(C)
    delta = (x["I"] * inv + put) / cap
    wheel = x["econ_excess"]
    exposure = delta * (C.mu - C.r) - leak
    convexity = delta * conv
    selection = wheel - exposure - convexity
    shares = (x["appreciation"] - x["I"] * (C.mu - C.delta + conv)) / cap
    stock = (buy_hold_excess(C, "P") + conv) * x["I"] / cap
    return {"delta": delta, "wheel": wheel, "exposure": exposure, "convexity": convexity,
            "selection": selection, "shares": shares, "options": selection - shares,
            "equity": x["I"] / cap, "stock": stock, "lead": wheel - stock}


def temp_boundaries(C):
    """Section 10's two boundaries under the temporary components: lots come back iff
    mu - delta > c1, their capital iff mu - delta > c2, with c1 = sP^2/2 and c2 = sP^2 --
    the constant-sigma criteria with the permanent variance in place of sigma^2.

    Read as vol_boundaries() reads the lattice, as a Markov additive process: the
    components (Z1, Z2) are the environment, ln S the additive part, and over a period
    its increment is dQ + dZ1 + dZ2.  The components' increments telescope, so for any
    tilt t the function e^(-t (z1 + z2)) is an exact eigenfunction of the tilted step:

        E[ e^(t (dQ + Z1' - Z1 + Z2' - Z2)) e^(-t (Z1' + Z2')) | Z ]
            =  E[e^(t dQ)] e^(-t (Z1 + Z2)),

    whose eigenvalue is the permanent part's alone, kappa(t) = t (m - sP^2/2) + t^2 sP^2/2
    a year, with no Jensen term.  So c1 = m - kappa'(0) = sP^2/2, the long-run drag of
    log S; c2 = m + kappa(-1) = sP^2, the long-run growth of E[S0/S_t]; and the long-run
    variance of log S is kappa''(0) = sP^2, below sigma^2 where the moving volatility's
    is above it.  The census's tail exponent is 2(m - sP^2/2)/sP^2.  Holds at any
    measure the real-world walk is run at; under the pricing measure the components
    carry no drift and the constant criteria apply (_temp_on).

    Also each boundary in sigma and in delta, the shares held as fractions of sigma^2
    (as _temp_params holds them), so that sP^2 = (1 - share) sigma^2 at every sigma."""
    P = _temp_params(C)
    sp2 = P["sp2"]
    m = C.mu - C.delta
    keep = sp2 / C.sigma ** 2                  # the permanent share of sigma^2
    return {
        "sp2": sp2, "permanent share": keep, "c1": sp2 / 2, "c2": sp2,
        "long-run variance": sp2, "theta": 2 * (m - sp2 / 2) / sp2,
        "count_ok": m > sp2 / 2, "capital_ok": m > sp2,
        "sigma_count": sqrt(2 * m / keep), "sigma_capital": sqrt(m / keep),
        "delta_count": C.mu - sp2 / 2, "delta_capital": C.mu - sp2,
    }


# ----------------------------------------------------------------------
# The moving volatility: the lattice walk
#
# drafts/2026-11-22-model-moving-volatility-plan.md.  With Config.vol set, a
# lot's state is its depth, the stock's two volatility factors and the week
# of the earnings cycle, and code/lattice.py has simulated the fitted process
# from every volatility node: where a lot's depth and volatility go over a call
# period, and what each depth books.  The walk below steps that state a call
# period at a time and returns what occupation() returns, so economics() and
# everything after it read the moving volatility through the same arithmetic.
# It needs numpy, as the lattice does; constant sigma does not reach it.
#
# The earnings week: a lot's phase p is the number of weeks from the start of
# its call period to the next earnings week.  The period holds earnings when
# p < 4, in its week p, and the next period starts at phase (p - 4) mod 13.  A
# put sold p_put weeks before an earnings week enters its lot at p_put - 1.
# ----------------------------------------------------------------------

VOL_PROCESSES = {"factors": (False, False), "jumps": (True, False), "fitted": (True, True)}
EARN_WEEKS = 13
VOL_GRIDS = {0.01: "near", 0.025: "coarse", 0.0125: "fine"}
VOL_CENSUS = (1.0, 5.0, 10.0, 30.0)     # horizons whose census the near walk keeps
VOL_NEAR_PERIODS = 400                  # the near walk's length: past 30 years
VOL_STATIONARY_PERIODS = 4000           # decision 6: test 8's 0.04% closure
# A week holds earnings once in thirteen, on one of its five sessions: the put kinds'
# weights (lattice.PUT_KINDS: none, then each session).
_PUT_KIND_W = (12 / 13,) + (1 / 65,) * 5
_PHASE_KIND = tuple(1 + p if p < 4 else 0 for p in range(EARN_WEEKS))
_LATTICE = {}


def _vol_run(C):
    """The lattice's parameters for a Config, refusing what it was not built for."""
    if _np is None:
        raise ImportError("the moving volatility needs numpy (code/lattice.py)")
    if abs(C.tau_p - 1 / 52) > 1e-12 or C.n != 4 or abs(C.cadence - C.tau_p) > 1e-12:
        raise ValueError("the moving volatility is built on the running example's rhythm: a "
                         "put a week (tau_p = T = 1/52) and four-week calls (n = 4)")
    run = {"sigma": C.sigma, "mu": C.mu, "r": C.r, "delta": C.delta, "p_star": C.p_star}
    if C.vol == "still":            # the volatility held still: step 2's structural check
        return dict(run, jumps=False, earnings=False, still=True)
    if C.vol not in VOL_PROCESSES:
        raise ValueError(f"unknown vol {C.vol!r}: constant, {', '.join(VOL_PROCESSES)}")
    jumps, earnings = VOL_PROCESSES[C.vol]
    run = dict(run, jumps=jumps, earnings=earnings)
    if abs(C.vol_hs - 0.1) > 1e-12:
        run["hs step"] = C.vol_hs
    if abs(C.vol_hf - 0.1) > 1e-12:
        run["hf step"] = C.vol_hf
    return run


def _vol_grid_depth(h):
    """The depth the lattice's grid of cell width h reaches."""
    import lattice
    g = VOL_GRIDS.get(round(h, 10))
    if g is None:
        raise ValueError(f"the lattice holds cell widths {sorted(VOL_GRIDS)}, not {h}")
    return lattice.GRIDS[g][1]


def _vol_lattice(C):
    """(the lattice's arrays, its cache key) for C, one set held at a time."""
    import lattice
    run = _vol_run(C)
    key = lattice._key(run)[1] + lattice._exact_key(run)[1]   # the tables and the entry
    if _LATTICE.get("key") != key:
        _LATTICE.clear()
        _LATTICE.update(key=key, data=lattice.load(run))
    return _LATTICE["data"], key


_SPREAD = {}


def _vol_spread(C, L):
    """A volatility spread under the moving volatility: every option sold at its fair
    implied volatility plus C.iv_spread, as `wheel_sim.py` sells it.  Kept as increments
    on the fair prices, BS(iv + spread) - BS(iv), so that at no spread nothing moves:
    "call" (nodes, kinds, cells) on the near grid; "first", the first call period's per
    lot, over the exact entry's lots by node, kind and depth; "put", per put sold, over
    the nodes' sales weighted by the stationary law and the calendar (the increment is
    smooth in the state, so the nodes carry it as well as the exact sales would)."""
    import fairprice as FP
    import lattice
    key = (_LATTICE.get("key"), C.iv_spread, C.r, C.delta)
    if _SPREAD.get("key") == key:
        return _SPREAD["value"]
    sp = lattice.spread_tables(_vol_run(C), L)
    h, xmax = lattice.GRIDS["near"]
    x = (_np.arange(int(round(xmax / h))) + 0.5) * h
    iv = sp["call iv near"]
    k = _np.broadcast_to(_np.exp(x), iv.shape)
    dcall = (FP.bs("call", k, C.tau_c, iv + C.iv_spread, C.r, C.delta)
             - FP.bs("call", k, C.tau_c, iv, C.r, C.delta))
    col = {c: i for i, c in enumerate(lattice.PUT_COLS)}
    kp, ivp = _np.exp(L["put"][..., col["log k"]]), L["put"][..., col["iv"]]
    w = L["pi"][:, None] * _np.array(_PUT_KIND_W)[None, :]
    dput = float((w * (FP.bs("put", kp, C.tau_p, ivp + C.iv_spread, C.r, C.delta)
                       - FP.bs("put", kp, C.tau_p, ivp, C.r, C.delta))).sum())
    first = float((sp["first census"] * dcall).sum()) / float(L["first"][0])
    _SPREAD.update(key=key, value={"call": dcall, "put": dput, "first": first})
    return _SPREAD["value"]


def _vol_entry(C, L):
    """The put's figures over its sales, from the exact entry (decision 10): sales from
    exact stationary states across the earnings calendar.  Per put sold unless per lot.
    With a volatility spread the premium carries _vol_spread's increment."""
    import lattice
    p = dict(zip(lattice.EXACT_PUT_COLS, (float(v) for v in L["exact put"])))
    if C.iv_spread:
        p["prem"] += _vol_spread(C, L)["put"] * p["sales"]
    N, A = p["sales"], p["assigned"]
    tp, dmu = C.tau_p, C.mu - C.r
    edge = (exp(C.r * tp) * p["prem"] - p["mark"]) / N     # E_Q - E_P of the payoff, a sale
    return {
        "k": p["k"] / N, "p": A / N, "c_p": p["prem"] / N, "mark": p["mark"] / A,
        "x0": p["x0"] / A, "d": p["drop"] / A,
        # the short put's life delta, as life_delta(put=True): both channels by the
        # trapezoid, the price's alone, and exactly (its real-world edge over mu - r)
        "D": p["D both"] / N, "D price": p["D price"] / N,
        "D exact": edge / (dmu * tp) if dmu else p["D both"] / N,
    }


def _vol_first(L):
    """The lot's first call period, from the exact entry: its figures per lot."""
    import lattice
    f = dict(zip(lattice.FIRST_COLS, (float(v) for v in L["first"])))
    n = f.pop("lots")
    return {k: v / n for k, v in f.items()}


def _w0(C, horizon):
    """The first call period's census weight over [0, horizon], as census_weights' j = 0."""
    return 1.0 if horizon is None else max(0.0, horizon - 0.5 * C.tau_c) / horizon


def vol_gaps(C):
    """The gap at assignment, g = 1 - S'/K, under the moving volatility: (mean, median,
    share beyond 5%, beyond 10%) over the lots assigned -- section 05's tail, from the
    exact entry's eight million sales."""
    import lattice
    L, _ = _vol_lattice(C)
    hist = L["exact gaps"]
    hist = hist / hist.sum()
    edges = lattice.GAP_BINS
    mids = 0.5 * (edges[1:] + edges[:-1])
    cdf = _np.cumsum(hist)
    i = int(_np.searchsorted(cdf, 0.5))
    lo = cdf[i - 1] if i else 0.0
    median = edges[i] + (0.5 - lo) / hist[i] * (edges[i + 1] - edges[i])
    return {"mean": float(hist @ mids), "median": float(median),
            "beyond 5%": float(hist[mids > 0.05].sum()), "beyond 10%": float(hist[mids > 0.10].sum())}


def vol_state(C, quantile):
    """A state of the moving volatility named by where its level sits in the long run:
    (h_fast, h_slow, the diffusion's annual volatility there).  The level is H = h_fast +
    h_slow at the stationary law's `quantile` -- a key of `fairprice.moments`'s "H
    quantiles", such as "5%" -- and it is split between the two factors as the lattice's
    stationary law splits that level on average: nodes weighted by their share and by
    their nearness in H, linearly, so that on the grid's diagonals it is the
    interpolation between the two around the level."""
    import fairprice as FP
    import volprocess as VP
    L, _ = _vol_lattice(C)
    HF, HS = L["hf"], L["hs"]
    Ht = FP.moments(*VOL_PROCESSES[C.vol])["H quantiles"][quantile]
    Hn = (HF[:, None] + HS[None, :]).ravel()
    width = max(HF[1] - HF[0] if HF.size > 1 else 0.0, HS[1] - HS[0] if HS.size > 1 else 0.0)
    w = L["pi"] * _np.maximum(0.0, 1.0 - _np.abs(Hn - Ht) / width)
    hf = float(w @ _np.repeat(HF, HS.size) / w.sum())
    return hf, Ht - hf, float(L["sig bar"]) * exp(Ht) * sqrt(VP.SESSIONS)


def vol_depth_curves(C, quantile, xs):
    """Section 06's q(x) and c_c(x) under the moving volatility, in the state `vol_state`
    names, over a call period with the earnings calendar averaged: {"q": [...], "cc":
    [...], "sigma": the diffusion's annual volatility in that state}.  Real-world exits and
    the fair premium per unit of spot, from the near grid's cells (`_vol_cells`), cubic in
    the state and linear in depth between the cells' centres."""
    import lattice
    L, _ = _vol_lattice(C)
    h, xmax = lattice.GRIDS["near"]
    n = int(round(xmax / h))
    x, cells = _vol_cells(C, L, "near", n, h)
    hf, hs, sig = vol_state(C, quantile)
    out = {"sigma": sig}
    for name, key in (("q", "exits"), ("cc", "prem")):
        table = cells[key].mean(axis=0)                  # (nodes, n), the calendar averaged
        cell = _np.arange(n)
        curve = lattice._at_state(table, L["hf"], L["hs"], _np.full(n, hf), _np.full(n, hs),
                                  cell)
        out[name] = [float(v) for v in _np.interp(xs, x, curve)]
    return out


def _vol_node_sigma(L):
    """The diffusion's annual volatility at each of the lattice's nodes, as vol_state
    reads a state's: sigma-bar * e^H a session, H = h_fast + h_slow."""
    import volprocess as VP
    H = _np.clip(_np.add.outer(L["hf"], L["hs"]).ravel(), -VP.H_CLIP, VP.H_CLIP)
    return float(L["sig bar"]) * _np.exp(H) * sqrt(VP.SESSIONS)


def vol_sigma_assigned(C):
    """Section 07's volatility at assignment: the diffusion's annual volatility averaged
    over the lots assigned, in the state each is in at the end of its put's week -- the
    exact entry's first-period census, by node -- and, beside it, over the chain's
    stationary law: {"assigned": ..., "long run": ...}."""
    import lattice
    L, _ = _vol_lattice(C)
    sig = _vol_node_sigma(L)
    w = lattice.spread_tables(_vol_run(C), L, verbose=False)["first census"].sum(axis=(1, 2))
    return {"assigned": float(w @ sig / w.sum()), "long run": float(L["pi"] @ sig)}


def vol_sigma_exit(C):
    """Section 07's volatility at exit: the diffusion's annual volatility averaged over the
    lots called away, in the state at the end of the call period each leaves in ("exit")
    and at its start ("start"), and the exit mass it is read over ("mass", which falls
    short of the walk's P[exit] by the kernel's own error, half a percent at the running
    example).  A lot's first period is read from the exact entry's census on the near grid,
    every later one from the stationary walk's on the fine grid, and both are carried
    through the kernel, the one table that keeps where the volatility goes with the step
    in depth; in the four call kinds that hold an earnings release, each node's jump is
    laid over the step as the walk lays it (_vol_earnings).  The kernel's exits are the
    tables' to that half percent, so the averages are the walk's to well inside the
    whole points section 07 quotes."""
    import lattice
    L, _ = _vol_lattice(C)
    sig = _vol_node_sigma(L)
    earnings = bool(_vol_run(C)["earnings"])
    first = lattice.spread_tables(_vol_run(C), L, verbose=False)["first census"]
    first = _np.moveaxis(first.astype(_np.float64), 1, 0) / float(L["first"][0])
    later = stationary(C, "P")["census"][None]           # (kinds, nodes, cells), per lot
    mass = start = end = 0.0
    for g, census in (("near", first), ("fine", later)):
        h = lattice.GRIDS[g][0]
        cumK = _np.cumsum(L[f"kern {g}"].astype(_np.float64), axis=2)   # (a, b, D)
        D = cumK.shape[2]
        W = (D - 1) // 2
        # From cell c a step d leaves the lot in cell c + d - W, so it exits to node b
        # with probability cumK[a, b, W - c - 1]; past the kernel's reach, all of it.
        if earnings:
            shift, wy = _vol_earnings(L, h)
            E = int(_np.abs(shift).max()) + 2
        for kd in range(census.shape[0]):
            for a in range(census.shape[1]):
                u = census[kd, a]
                if not u.any():
                    continue
                if earnings and kd > 0:
                    f = _np.floor(shift[a]).astype(int)
                    t = shift[a] - f
                    law = (_np.bincount(f + E, wy * (1 - t), 2 * E + 2)
                           + _np.bincount(f + 1 + E, wy * t, 2 * E + 2))
                    u = _np.convolve(u[:W + 2 * E + 2], law)
                    cell = _np.arange(u.size) - E
                else:
                    u = u[:W]
                    cell = _np.arange(u.size)
                i = W - cell - 1
                keep = i >= 0
                to_b = u[keep] @ cumK[a][:, _np.minimum(i[keep], D - 1)].T
                m = float(to_b.sum())
                mass += m
                start += m * float(sig[a])
                end += float(to_b @ sig)
    return {"exit": end / mass, "start": start / mass, "mass": mass}


def _vol_cells(C, L, g, n, h):
    """Each phase's per-cell figures on grid g: {name: (13, nodes, n)}."""
    x = (_np.arange(n) + 0.5) * h
    ex = _np.exp(x)
    call = _np.moveaxis(L[f"call {g}"], 2, 0)        # (rows, nodes, kinds, n)
    if g == "near":
        cntP, s1P, s2P, sRP, sgP, cntQ, s1Q, sgQ = call
    else:
        cntP, s1P, s2P, sRP, cntQ, s1Q = call
    prem = exp(-C.r * C.tau_c) * (s1Q - ex * cntQ)
    if C.iv_spread:
        if g != "near":
            raise NotImplementedError("a volatility spread is kept on the near grid only: the "
                                      "article reads it over finite horizons")
        prem = prem + _vol_spread(C, L)["call"]
    cells = {"prem": prem, "cost": s1P - ex * cntP, "exits": cntP,
             "exitdepth": x * cntP - sRP}

    def by_phase(F):
        return _np.ascontiguousarray(_np.moveaxis(F[:, list(_PHASE_KIND), :], 1, 0))

    return x, {k: by_phase(v) for k, v in cells.items()}


def _vol_earnings(L, h, M=20_000):
    """Each node's earnings jump as depth offsets in cells, at the scale of the period's
    starting state (the plan's one approximation): (offsets (nodes, 2M), weights (2M,)),
    the law's quantile midpoints on each side."""
    import volprocess as VP
    proc = VP.Process(float(L["sig bar"]), True, True)
    u = (_np.arange(M) + 0.5) / M
    y = _np.concatenate([-proc.aeu * _np.log1p(-u), proc.aed * _np.log1p(-u)])
    wy = _np.concatenate([_np.full(M, proc.pe / M), _np.full(M, (1 - proc.pe) / M)])
    H = _np.clip(_np.add.outer(L["hf"], L["hs"]).ravel(), -VP.H_CLIP, VP.H_CLIP)
    s = proc.sig_bar * _np.exp(proc.be * H)
    comp = _np.log(proc.pe / (1 - s * proc.aeu) + (1 - proc.pe) / (1 + s * proc.aed))
    return -(s[:, None] * y[None, :] - comp[:, None]) / h, wy


def _vol_earnings_fft(shift, wy, F_len):
    """The offsets of _vol_earnings split linearly onto whole cells, each node's law in
    Fourier space (nodes, F_len//2 + 1); a negative offset wraps, as the walk expects."""
    f = _np.floor(shift)
    t = shift - f
    f = f.astype(int)
    out = _np.empty((shift.shape[0], F_len // 2 + 1), complex)
    for a in range(shift.shape[0]):
        law = _np.bincount(f[a] % F_len, wy * (1 - t[a]), F_len)
        law += _np.bincount((f[a] + 1) % F_len, wy * t[a], F_len)
        out[a] = _np.fft.rfft(law)
    return out


def _smooth_size(n):
    """The least 2^a 3^b 5^c >= n, a size numpy's FFT handles fast."""
    best = 1 << (n - 1).bit_length()
    p5 = 1
    while p5 < best:
        p35 = p5
        while p35 < best:
            p = p35
            while p < n:
                p *= 2
            best = min(best, p)
            p35 *= 3
        p5 *= 5
    return best


def _vol_walk(C, measure, h, x_max, j_max, eps, min_steps):
    """occupation() under the moving volatility: the lattice walk, cached on disk."""
    import hashlib
    import json
    import lattice
    if measure != "P":
        raise NotImplementedError("the moving volatility's walk is the real world's: the "
                                  "pricing-drift twin is a run at mu = r")
    g = VOL_GRIDS.get(round(h, 10))
    if g is None or abs(lattice.GRIDS[g][1] - x_max) > 1e-12:
        raise ValueError(f"the lattice holds grids {lattice.GRIDS}, not h = {h}, x_max = {x_max}")
    L, lkey = _vol_lattice(C)
    census_h = VOL_CENSUS if g == "near" else (None,)
    key = hashlib.sha1(json.dumps([lkey, g, j_max, eps, min_steps, C.iv_spread, census_h,
                                   lattice.VERSION]).encode()).hexdigest()[:12]
    path = os.path.join(lattice.CACHE, f"walk-{key}.npz")
    if os.path.exists(path):
        with _np.load(path) as z:
            seq = {k: z[k] for k in z.files}
    else:
        seq = _vol_walk_run(C, L, g, h, x_max, j_max, eps, min_steps, census_h)
        tmp = path[:-4] + ".tmp.npz"
        _np.savez_compressed(tmp, **seq)
        os.replace(tmp, path)
    ent = _vol_entry(C, L)
    m = C.mu - C.delta
    surv = [float(v) for v in seq["surv"]]

    def close(s, win=10):
        total = sum(s)
        if len(s) < win + 2 or s[-1 - win] <= 0:
            return total, None
        ratio = (s[-1] / s[-1 - win]) ** (1.0 / win)
        if ratio < 1.0:
            total += s[-1] * ratio / (1 - ratio)
        return total, ratio

    lists = {k: [float(v) for v in seq[k]] for k in
             ("prem", "basis", "exitcost", "exits", "depth", "exitdepth")}
    EJ, r_s = close(surv)
    Eprem, r_p = close(lists["prem"])
    Ebasis, r_b = close(lists["basis"])
    Ecost, _ = close(lists["exitcost"])
    Eexits, _ = close(lists["exits"])
    Edepth, _ = close(lists["exitdepth"])
    return {
        "nu": m - C.sigma ** 2 / 2, "m": m, "sigma": C.sigma, "steps": len(surv),
        "surv": surv, "prem": lists["prem"], "basis": lists["basis"],
        "exitcost": lists["exitcost"], "exitdepth": lists["exitdepth"],
        "depth": lists["depth"], "E[overshoot]": -Edepth / Eexits if Eexits > 0 else float("nan"),
        "E[J]": EJ, "E[prem]": Eprem, "E[basis]": Ebasis, "E[exitcost]": Ecost,
        "P[exit]": Eexits, "ratio": (r_s, r_p, r_b), "escaped": float(seq["escaped"]),
        "h": h, "x_max": x_max, "q(x0)": 1 - surv[1] if len(surv) > 1 else float("nan"),
        "vol": C.vol, "grid": g, "entry": ent,
        "census": {H: seq[f"census {H}"] for H in census_h},
    }


def _vol_walk_run(C, L, g, h, x_max, j_max, eps, min_steps, census_h):
    """The walk itself: depth x volatility node x earnings phase, a call period a step, the
    transition applied as a batched product in Fourier space."""
    n = int(round(x_max / h))
    nodes = L["pi"].size
    x, cells = _vol_cells(C, L, g, n, h)
    ex = _np.exp(x)
    K = L[f"kern {g}"]
    D = K.shape[2]
    W = (D - 1) // 2
    earnings = bool(_vol_run(C)["earnings"])
    E, Eh = 0, None
    if earnings:
        shift, wy = _vol_earnings(L, h)
        E = int(_np.abs(shift).max()) + 2              # the jump's reach, in cells
    F_len = _smooth_size(n + D - 1 + 2 * E)
    if earnings:
        Eh = _vol_earnings_fft(shift, wy, F_len).astype(_np.complex64)
    Kh = _np.empty((F_len // 2 + 1, nodes, nodes), _np.complex64)
    for a in range(0, nodes, 32):
        Kh[:, a:a + 32, :] = _np.moveaxis(_np.fft.rfft(K[a:a + 32], F_len, axis=-1), 2, 0)
    # The first call period is the exact entry's (decision 10): its figures come from the
    # lots simulated from their exact states, and the grid takes the survivors over at the
    # start of their second period, from U.  The census below is the grid's, from j = 1;
    # the census functions add the first period's from the same lots.
    f = _vol_first(L)
    if C.iv_spread:
        f["prem"] += _vol_spread(C, L)["first"]
    U = L[f"entry2 {g}"].astype(_np.float64) / float(L["first"][0])
    nxt = [(q + 4) % EARN_WEEKS for q in range(EARN_WEEKS)]   # U'[q] comes from U[q + 4]
    census = {H: _np.zeros((EARN_WEEKS, nodes, n)) for H in census_h}
    seq = {k: [1.0 if k == "surv" else f[k]] for k in
           ("surv", "prem", "basis", "exitcost", "exits", "depth", "exitdepth")}
    escaped = 0.0
    for j in range(1, j_max):
        S = float(U.sum())
        seq["surv"].append(S)
        seq["prem"].append(float((U * cells["prem"]).sum()))
        cx = U.sum(axis=(0, 1))
        seq["basis"].append(float(cx @ ex))
        seq["depth"].append(float(cx @ x) / S if S > 0 else float("nan"))
        seq["exitcost"].append(float((U * cells["cost"]).sum()))
        seq["exits"].append(float((U * cells["exits"]).sum()))
        seq["exitdepth"].append(float((U * cells["exitdepth"]).sum()))
        for H, acc in census.items():
            wt = 1.0 if H is None else max(0.0, H - (j + 0.5) * C.tau_c) / H
            if wt:
                acc += wt * U
        if S < eps and j >= min_steps:
            break
        Uh = _np.fft.rfft(U, F_len, axis=-1)
        if earnings:
            Uh[:4] *= Eh
        Uh = _np.ascontiguousarray(_np.moveaxis(Uh, 2, 0)).astype(_np.complex64)
        V = _np.fft.irfft(_np.moveaxis(_np.matmul(Uh, Kh), 0, 2), F_len, axis=-1)
        escaped += float(V[:, :, W + n:F_len - E].sum())
        U = V[nxt][:, :, W:W + n].astype(_np.float64)
    out = {k: _np.array(v) for k, v in seq.items()}
    out["escaped"] = _np.array(escaped)
    for H, acc in census.items():
        by_kind = _np.zeros((5, nodes, n))
        for p, kd in enumerate(_PHASE_KIND):
            by_kind[kd] += acc[p]
        out[f"census {H}"] = by_kind
    return out


def _vol_census(C, horizon):
    """(depths, census by call kind (5, nodes, n), grid name): the near walk's at a horizon
    it keeps, or the stationary walk's (the fine grid) at horizon None."""
    if horizon is None:
        occ = stationary(C, "P")
        h = 0.0125
    else:
        if horizon not in VOL_CENSUS:
            raise ValueError(f"the moving volatility keeps the census at {VOL_CENSUS} years")
        occ = occupation(C, "P")
        h = 0.01
    cen = occ["census"][horizon]
    return (_np.arange(cen.shape[2]) + 0.5) * h, cen, occ["grid"]


def _vol_split_beta(C, horizon, premium=True):
    """split_beta() under the moving volatility: each side's OLS slope of a lot's payoff on
    the stock's return over one call period, census-weighted over depth, volatility and the
    earnings calendar, the lot's premium included (with `premium`) as a published beta's is."""
    L, _ = _vol_lattice(C)
    x, cen, g = _vol_census(C, horizon)
    ex = _np.exp(x)
    call = _np.moveaxis(L[f"call {g}"], 2, 0)
    cntP, s1P, s2P = call[0], call[1], call[2]
    n_up, su_up, suu_up, n_dn, su_dn, suu_dn = _np.moveaxis(L["call const"], 2, 0)
    c = (exp(-C.r * C.tau_c) * (call[-2] - ex * call[-3]) if g == "near"
         else exp(-C.r * C.tau_c) * (call[5] - ex * call[4]))
    if not premium:
        c = 0.0 * c
    wt = _np.moveaxis(cen, 0, 1)                      # (nodes, kinds, n), per arrival
    exc = ex - 1.0
    # up side: p0 = min(e^R, e^x) - 1 over R > 0, the premium on top
    sp0 = su_up[..., None] - s1P + cntP * ex
    sp0u = suu_up[..., None] - (s2P - 2 * s1P + cntP) + exc * (s1P - cntP)
    up = [n_up[..., None], sp0 + c * n_up[..., None], su_up[..., None],
          sp0u + c * su_up[..., None], suu_up[..., None]]
    dn = [n_dn[..., None], su_dn[..., None] + c * n_dn[..., None], su_dn[..., None],
          suu_dn[..., None] + c * su_dn[..., None], suu_dn[..., None]]
    # the first call period, from the exact entry's lots, at its census weight
    f, w0 = _vol_first(L), _w0(C, horizon)
    out = []
    for name, side in (("up", up), ("dn", dn)):
        w, sp, su, spu, suu = (float((wt * _np.broadcast_to(v, wt.shape)).sum()) for v in side)
        pc = 1.0 if premium else 0.0
        w += w0 * f[f"{name} n"]
        sp += w0 * (f[f"{name} p0"] + pc * f[f"{name} c"])
        su += w0 * f[f"{name} u"]
        spu += w0 * (f[f"{name} p0u"] + pc * f[f"{name} cu"])
        suu += w0 * f[f"{name} uu"]
        mp, mu_ = sp / w, su / w
        out.append((spu / w - mp * mu_) / (suu / w - mu_ * mu_))
    return out[0], out[1]


def _vol_book_delta_life(C, horizon, channel="both"):
    """book_delta_life() under the moving volatility: (inventory delta, short-put delta),
    each option's delta averaged over its life.  `channel`: "both" (the price's and the
    volatility's, first order, by the trapezoid in the drift), "price" (the price's alone),
    or "exact" (each option's real-world edge over (mu - r)*tau, which makes the real-world
    test an identity of the ledger's)."""
    L, _ = _vol_lattice(C)
    x, cen, g = _vol_census(C, horizon)
    if g != "near":
        raise ValueError("the life delta is kept on the near grid only")
    ex = _np.exp(x)
    cntP, s1P, s2P, sRP, sgP, cntQ, s1Q, sgQ = _np.moveaxis(L["call near"], 2, 0)
    tc = C.tau_c
    if channel == "both":
        D = 0.5 * ((tc * s1P + sgP) + (tc * s1Q + sgQ)) / tc
    elif channel == "price":
        D = 0.5 * (s1P + s1Q)
    elif channel == "exact" and C.mu != C.r:
        D = ((s1P - ex * cntP) - (s1Q - ex * cntQ)) / ((C.mu - C.r) * tc)
    elif channel == "exact":            # mu = r: no edge to divide, and first order is exact
        return _vol_book_delta_life(C, horizon, "both")
    else:
        raise ValueError(f"unknown channel {channel!r}")
    wt = _np.moveaxis(cen, 0, 1)
    f, w0 = _vol_first(L), _w0(C, horizon)       # the exact first call period
    D0 = {"both": f["D both"], "price": f["D price"],
          "exact": (f["exitcost"] - exp(C.r * tc) * f["prem"]) / ((C.mu - C.r) * tc)
          if C.mu != C.r else f["D both"]}[channel]
    inv = (float((wt * (1.0 - D)).sum()) + w0 * (1.0 - D0)) / (float(wt.sum()) + w0)
    ent = _vol_entry(C, L)
    put = {"both": ent["D"], "price": ent["D price"], "exact": ent["D exact"]}[channel]
    return inv, put * C.tau_p / C.cadence


def vol_boundaries(C):
    """Section 10's two boundaries under the moving volatility: lots come back iff
    mu - delta > c1, their capital iff mu - delta > c2 -- sigma^2/2 and sigma^2 at constant
    sigma (criteria).  From the lattice read as a Markov additive process (lattice.long_run):
    c1 = m - kappa'(0), the long-run drag of log S, and c2 = m + kappa(-1), the long-run growth
    of E[S0/S_t], which is (1/T) log of the tilted path's E[exp(sum K)] and not the time-
    average of K, Jensen's inequality putting the second below it (test 10).  Also the
    long-run variance of log S, kappa''(0), which exceeds sigma^2: a move and the drag it
    later causes are correlated."""
    import lattice
    lr = lattice.long_run(_vol_run(C))
    m = C.mu - C.delta
    return dict(lr, count_ok=m > lr["c1"], capital_ok=m > lr["c2"])


# ----------------------------------------------------------------------
# Working capital: leverage, the liquidation barrier and survival
#
# Everything above describes an operator who buys whatever the puts assign.
# A real account has a finite equity A and a broker who insists that equity
# stay above a fraction gamma_s of what the shares are worth, and a book
# carried on borrowed money therefore has a price below which it is sold out
# from under the operator.  The account's life is a first-passage time.
#
# It is governed by the SAME exponent theta = 2nu/sigma^2 that decides whether
# the depth census's capital integral converges ([eq:capital-criterion]).
# That is not a coincidence: both are the exponent of the exponential
# martingale of the same drifting walk, once as the decay rate of a stationary
# tail and once as the decay rate of a hitting probability in the barrier.
# One constant, read twice.
#
# The barrier below is STATIC: it holds the lot count fixed and lets only the
# price move.  The wheel's own dynamics push both ways -- new assignments grow
# the debit during exactly the declines that threaten the account, while
# premium income and called-away lots repay it -- and the net sign is not
# obvious a priori.
#
# It has now been settled, by `wheel_sim.py --scenario constrained`, and the
# answer is that these formulas are RIGHT ABOUT WHAT THEY DESCRIBE and that
# what they describe is not an operator.  Simulated with the book frozen as
# the closed form freezes it, the barrier is reproduced at every horizon and
# at probabilities from 0.9% to 27%, worst disagreement 0.9 standard errors.
# Simulated with
# the account allowed to go on selling puts under a utilization rule, the
# same paths give a different number, because a frozen book DE-LEVERS as the
# price rises while an operator buys instead: the barrier follows the price up
# and does not follow it down.  The size of that gap is set by the cash
# policy -- at the running example, thirty years past the first refused put,
# P(liquidation) runs 12.3% under full retention against a frozen 6.4%, 20.9%
# under the draw meant to hold the account's size fixed, and 31.1% under
# withdrawing the income.  Read these functions as the frozen case, and
# the multiple as the operator's.
# ----------------------------------------------------------------------

def _log_ncdf(z):
    """log N(z), usable in the far left tail where N(z) itself underflows.

    The crossover is -7 and not something more comfortable because
    NormalDist.cdf is 0.5*(1 + erf(z/sqrt(2))) and erf saturates at -1 in
    double precision: N(z) is *exactly* zero below z = -8.3, and the
    cancellation in 1 + erf has already eaten most of the significant digits
    by -8.  Below the crossover this uses the Mills-ratio asymptotic
    N(z) = phi(z)/|z| * (1 - 1/z^2 + 3/z^4 - 15/z^6 + 105/z^8 - ...), whose
    first dropped term is 945/z^10 -- 3e-6 relative at the crossover and
    falling fast, against a term that is a probability being added to another.
    """
    if z > -7.0:
        return log(N(z))
    zz = z * z
    series = 1 - 1 / zz + 3 / zz**2 - 15 / zz**3 + 105 / zz**4
    return -zz / 2 - log(-z) - log(2 * pi) / 2 + log(series)


def leverage(C, u=None):
    """Gross exposure per unit of equity at utilization u.

    Utilization is margin posted over equity.  Posting gamma_s per unit of
    exposure, u of equity carries L = u/gamma_s of stock, so the broker's own
    ceiling u = 1 is L = 1/gamma_s: four times equity at portfolio margin,
    twice it under Reg T, and no leverage at all when shares must be paid for
    in full.  Defaults to the configured stopping rule u*.

        L = u / gamma_s.                                     [eq:leverage]
    """
    return (C.u_star if u is None else u) / C.gamma_s


def liquidation_barrier(L, gamma_s):
    """f*, the price ratio at which equity / market value crosses gamma_s.

    A book worth M carried on equity A = M/L is financed by a debit
    D = M*(1 - 1/L), and the debit does not move when the price does.  After
    the price multiplies by f the broker weighs f*M - D against gamma_s*f*M,
    and calls when

        f* = (1 - 1/L) / (1 - gamma_s).                        [eq:barrier]

    Two boundary cases are the formula telling the truth rather than special
    pleading.  f* <= 0 is an unlevered book, which owes nothing and is never
    called.  f* >= 1 is a position already in violation on the day it is put
    on, and it happens exactly when L >= 1/gamma_s -- the broker's ceiling,
    recovered from the barrier instead of assumed.
    """
    if L <= 1.0:
        return 0.0
    if gamma_s >= 1.0:                     # nothing may be borrowed at all
        return float("inf")
    return (1.0 - 1.0 / L) / (1.0 - gamma_s)


def first_passage_prob(a, nu, sigma, horizon=None):
    """P(the log price ever falls a below where it started), for a > 0.

    ln(S_t/S_0) = nu*t + sigma*W_t, so this is first passage of a Brownian
    motion with drift down to -a.  Over an unbounded horizon it is the
    classical

        P = exp(-2*nu*a/sigma^2) = e^(-theta*a) = f*^theta,     [eq:survive]

    theta = 2nu/sigma^2 being the census tail exponent again; over [0, H] the
    reflection principle gives

        N((-a - nu*H)/(sigma*sqrt(H)))
          + e^(-2*nu*a/sigma^2) * N((-a + nu*H)/(sigma*sqrt(H))),
                                                       [eq:first-passage]

    whose first term is the paths that end below the barrier and whose second
    is those that touched it and came back.  As H grows the first term dies
    and the second collapses onto f*^theta -- checked as a unit test, since
    the finite- and infinite-horizon forms are the pair the constrained
    analysis reads in opposite directions.

    With nu <= 0 the walk hits any barrier almost surely and the unbounded
    answer is 1, which the exponential delivers on its own.
    """
    if a <= 0:
        return 1.0
    theta = 2 * nu / sigma**2
    if horizon is None:
        return min(1.0, exp(-theta * a))
    if horizon <= 0:
        return 0.0
    sd = sigma * sqrt(horizon)
    direct = N((-a - nu * horizon) / sd)
    # For nu < 0 the exponential overflows while its companion N(.) underflows;
    # their product is a probability either way, so they are paired in logs.
    reflect = exp(min(0.0, -theta * a + _log_ncdf((-a + nu * horizon) / sd)))
    return min(1.0, direct + reflect)


def first_touch_terms(h, nu, sigma, t):
    """The two terms of P(T_h <= t), T_h being the first time a price watched all the
    time has risen h in the log, for h > 0:                      [eq:touch-by]

        N((nu*t - h)/(sigma*sqrt(t)))                above the line at t
          + e^(2*nu*h/sigma^2) * N((-nu*t - h)/(sigma*sqrt(t)))
                                                     reached it, and below it at t.

    The first is `q_exit` with t for the call period.  Their sum is
    `first_passage_prob` read upwards, (h, -nu) for its (a, nu); it is split here
    because section 07 quotes the two apart.
    """
    if h <= 0 or t <= 0:
        raise ValueError("first_touch_terms: h and t must be positive")
    sd = sigma * sqrt(t)
    return (N((nu * t - h) / sd),
            exp(2 * nu * h / sigma**2 + _log_ncdf((-nu * t - h) / sd)))


def first_touch_median(h, nu, sigma):
    """The time by which half the walks of `first_touch_terms` have reached the line,
    in years; infinite where fewer than half ever do."""
    if first_passage_prob(h, -nu, sigma) <= 0.5:
        return float("inf")
    lo, hi = 1e-12, 1.0
    while sum(first_touch_terms(h, nu, sigma, hi)) < 0.5:
        hi *= 2.0
    for _ in range(200):
        mid = sqrt(lo * hi)
        if sum(first_touch_terms(h, nu, sigma, mid)) < 0.5:
            lo = mid
        else:
            hi = mid
    return hi


def first_touch_slow_share(h, nu, sigma, t):
    """The share of the average E[T_h] = h/nu that waits longer than t make up.

    T_h is inverse Gaussian, and its average over the waits up to t alone is
    (h/nu) * (first term - second term) of `first_touch_terms`.  With nu <= 0 the
    average is infinite and the waits beyond any t make up all of it.
    """
    if nu <= 0:
        return 1.0
    above, back = first_touch_terms(h, nu, sigma, t)
    return 1.0 - (above - back)


def debit_growth(C, debit, income):
    """g, the log growth rate of the debit under the configured cash policy.

    The debit compounds at the borrowing rate and is fed by whatever cash the
    operator takes out beyond what the strategy brings in:

        dD/dt = r_b*D + draw - income
          =>   g = r_b + (draw - income)/D.               [eq:debit-growth]

    `draw = None` is the policy that holds the debit flat -- the operator
    services the interest and withdraws the rest, draw = income - r_b*D -- so
    g = 0 and the barrier of [eq:barrier] is static, which is what everything
    before this function assumed.  That default is a *policy*, not the absence
    of one, and it is not the same as draw = 0: retaining all income repays
    the debit and gives a strongly negative g.

    Exact only when the net drain is proportional to the debit, which the two
    natural policies satisfy on the nose (g = 0, and g = r_b for an operator
    who withdraws income and lets the interest accrue).  For a fixed cash
    draw it is a linearization around the current debit.

    Where it breaks, measured (`wheel_sim.py --scenario constrained`): the
    debit is not a smooth exponential but a jump process, grown by assignments
    and repaid by call-aways, and the account's size is not fixed.  At the
    running example the g = 0 policy realizes g = +0.9%/yr rather than 0 --
    small -- while the g = r_b policy realizes +1.5% rather than +5.0%,
    because withdrawing the income shrinks the account faster than the
    interest compounds it.  The RANKING survives and the arithmetic does not:
    the policy that pins g = r_b is still the one that gets liquidated, nearly
    seven times as often as the one that pins g = 0.
    """
    if C.draw is None:
        return 0.0
    if debit <= 0:
        return 0.0                         # nothing borrowed, nothing to grow
    return C.r_b + (C.draw - income) / debit


def _drift(C, measure, g):
    """(nu - g, sigma): the drift the debit-to-value ratio actually sees.

    Liquidation is a statement about R = D/M.  With inventory pinned at
    capacity, ln M moves with the price alone, at drift nu; ln D grows at g;
    so ln R is Brownian with drift g - nu and volatility sigma, started at
    ln(1 - 1/L) and absorbed at ln(1 - gamma_s).  Same barrier, same distance
    a = -ln f*, same reflection formula -- only nu is displaced:

        theta_eff = 2*(nu - g) / sigma^2.                   [eq:theta-eff]

    Every survival result therefore reads nu - g wherever it used to read nu,
    and

        nu - g <= 0   =>   liquidation is certain at any leverage,

    which is the third stability boundary: the price's median growth has to
    outrun the debt's.
    """
    m, s = C.world(measure)
    return m - s**2 / 2 - g, s


def liquidation_prob(C, measure, L=None, horizon=None, g=0.0):
    """P(a book levered L times is sold out), in `measure`'s world."""
    nu_eff, s = _drift(C, measure, g)
    f = liquidation_barrier(leverage(C) if L is None else L, C.gamma_s)
    if f <= 0.0:
        return 0.0
    if f >= 1.0:
        return 1.0
    return first_passage_prob(-log(f), nu_eff, s, horizon)


def max_leverage(C, measure, eps, gamma_s=None, g=0.0):
    """Largest L whose eventual-liquidation probability is at most eps.

    Inverting [eq:survive] through [eq:barrier] at f* = eps^(1/theta),

        L_max = 1 / (1 - (1 - gamma_s) * eps^(1/theta)).         [eq:lmax]

    theta <= 0 leaves nothing to invert: the barrier is hit almost surely at
    any leverage whatever, so the answer is an unlevered book.  gamma_s = 1
    gives L_max = 1 for the same reason from the other side -- shares paid for
    in full cannot be levered, whatever the tolerance.  A debit growing at
    g >= nu reaches theta <= 0 and lands in the first case.
    """
    gs = C.gamma_s if gamma_s is None else gamma_s
    nu_eff, s = _drift(C, measure, g)
    theta = 2 * nu_eff / s**2
    if theta <= 0:
        return 1.0
    den = 1.0 - (1.0 - gs) * eps ** (1.0 / theta)
    return float("inf") if den <= 0 else 1.0 / den


# ----------------------------------------------------------------------
# Capacity: what a finite account can carry, when it fills, and what may
# be taken out of it
#
# The block above prices a barrier for a book of a GIVEN size.  This one asks
# how big the book gets.  Equity A buys capacity
#
#     I_max = L_max * A,                                     [eq:capacity]
#
# arrivals are refused once the book is that big, and the account's steady
# state is Little's law run backwards: inventory is pinned by capital, so the
# arrival rate is the output rather than the input,
#
#     lambda_eff = I_max / E[W],                           [eq:lambda-eff]
#
# and the binding resource is capital while the thing that consumes it is
# holding time.  Everything here is that identity plus arithmetic.
#
# Two approximations, both deliberate and both the constrained simulator's to
# correct (they are why this file must not be the source of a quoted survival
# probability):
#
#  * UNIFORM THINNING.  The constrained steady state is taken to be the
#    unconstrained stationary one scaled by lambda_eff/lambda.  Measured on an
#    account that blocks but cannot be sold out (a sold-out path would leave one
#    side of the comparison), against a simulated control over the same sixty
#    years, the count, the income and the implied E[W] all survive it to about
#    2%, so the income and RoE figures below rest on solid ground.  What bends
#    is the composition, once the account starts refusing: mean depth +4%, the
#    deepest bin +1.6 points.  A blocked book is DEEPER than a thinned one, not
#    shallower as the design discussion guessed, because the arrivals blocking
#    refuses are the newest ones and a new lot is a shallow lot.
#
#    Thinning is a statement about AVERAGES, and so is A*.  One name's book
#    piles up as the price falls, so an account above A* by the averages still
#    meets its capacity: at the running example the model's 30y capital (8.23,
#    above A* = 6.81) is refused a put on 98.5% of simulated paths.
#
#    What is NOT a few per cent is the throughput, if the operator follows the
#    cash policy these formulas assume.  A/A* is a statement about an account
#    whose size is constant in SHARES; g = 0 holds the debit constant in
#    DOLLARS, and a dollar-constant account shrinks against a compounding
#    price.  Simulated on the 30y account, it sells one put in four once it
#    starts refusing, against two in three under the draw that keeps the
#    model's account stationary, r + econ_excess - m -- a fifth of the "maximum
#    sustainable" figure max_sustainable_draw reports.
#  * THE PUT COLLATERAL IS LEFT OUT of capacity, of the barrier and of the
#    financing ledger alike -- one exclusion, applied uniformly.  Capacity is
#    a statement about shares.  The collateral against the one open put is
#    gamma_p*k* ~ 0.196, which is 1.9% of a saturated running example's
#    capacity, and the price of carrying it through three formulas is worse
#    than the price of naming it once.  Its interest goes with it, out of the
#    income and out of the P&L; the premiums' float stays, being the shares'
#    own trade.  Since economics() credits the collateral r and charges it r,
#    what is left between this block's `econ_excess_shares` and economics()'s
#    `econ_excess` is the denominator alone.
# ----------------------------------------------------------------------

def survival_utilization(C, measure, eps, g=0.0):
    """u*, the stopping rule that implements a survival tolerance.

    Config.u_star is a free dial whose default (1.0) is the broker's own
    ceiling -- where f* = 1 and the account is in violation on the day it
    saturates.  The dial an operator can actually reason about is a tolerance
    for being sold out, and it fixes u* completely: u = gamma_s*L, so the
    utilization delivering L_max is gamma_s*L_max.  Solving for u* was this
    item's original design and there is nothing left to solve -- the leverage
    a saturated account realizes IS L_max, because saturation pins the book at
    capacity and capacity was defined as L_max*A.
    """
    return C.gamma_s * max_leverage(C, measure, eps, g=g)


def max_debit_growth(C, measure, L, eps):
    """g_max: the fastest a debit may grow while liquidation risk stays <= eps.

    [eq:survive] is one equation, f*^theta_eff = eps, in two unknowns.
    max_leverage() reads it as an equation in L at g = 0; read instead as an
    equation in g at a given L, theta_eff = 2(nu - g)/sigma^2 gives

        nu - g  =  sigma^2 * ln(eps) / (2 * ln f*),                [eq:gmax]

    both logarithms being negative, so g_max falls as the barrier is
    approached.  An unlevered book owes nothing and has no barrier to hit, so
    nothing bounds its debit growth (+inf); a book at the broker's ceiling is
    in violation already, and no cash policy whatever rescues it (-inf).
    """
    f = liquidation_barrier(L, C.gamma_s)
    if f <= 0.0:
        return float("inf")
    if f >= 1.0:
        return float("-inf")
    m, s = C.world(measure)
    return m - s**2 / 2 - s**2 * log(eps) / (2 * log(f))


def max_sustainable_draw(C, measure, L, eps, income, debit):
    """Cash per year an operator may take out and still survive at `eps`.

    [eq:gmax] inverted through g = r_b + (draw - income)/D:

        draw_max  =  income + (g_max - r_b) * D.                   [eq:draw]

    A constraint, not an optimum: it says what a chosen leverage costs in
    drawing power, and the whole point of reporting it is that the answer goes
    NEGATIVE -- a demand for deposits rather than a permission to withdraw --
    well below the leverage a broker allows.  With no debit there is no
    barrier and no interest, and the binding statement is the obvious one:
    withdraw the income and the account never borrows.
    """
    if debit <= 0:
        return income
    g = max_debit_growth(C, measure, L, eps)
    if g == float("inf"):
        return income
    return income + (g - C.r_b) * debit


def saturation(C, measure, occ, eps, equity=None, L_max=None, econ=None):
    """One frontier cell: an account of equity A run to its capacity.

    `occ` must be a STATIONARY occupation measure (the Richardson pair from
    stationary()): the transient inverse below runs centuries into the tail,
    where a single grid's O(h^2) bias has accumulated.  `L_max` overrides the
    stopping rule, for walking the leverage axis at a fixed account size.

    Leverage is not solved for.  It is L_max(gamma_s, eps) whenever the
    stopping rule binds at all, and above the critical equity

        A* = E[I(inf)] / L_max                                     [eq:astar]

    it stops binding, because the book never grows into its capacity: the
    account holds the unconstrained stationary inventory and its leverage is
    whatever that happens to be, falling through 1 (no borrowing at all) at
    A = E[I(inf)].  A* is the equity a wheel actually needs, and throughput
    retention below it is exactly A/A*.
    """
    A = C.equity if equity is None else equity
    e = economics(C, measure, occ) if econ is None else econ
    I_inf, lam = e["I"], e["lambda"]
    if L_max is None:
        L_max = max_leverage(C, measure, eps)
    A_star = I_inf / L_max

    cap = float("inf") if A == float("inf") else L_max * A
    I_bar = min(cap, I_inf)                  # the steady state actually reached
    thr = I_bar / I_inf                      # = lambda_eff/lambda = min(1, A/A*)
    L_real = I_bar / A
    # The premiums waiting for their options to expire are cash in the
    # account, and an account that borrows holds them against its debit: the
    # debit is what the shares cost beyond the equity and that cash.  The part
    # they offset is credited through the lower debit, at r_b; only the rest,
    # if any, is idle cash earning r and stays in the income as float.
    held = e["premium_held"] * thr
    offset = min(held, max(0.0, I_bar - A))
    debit = max(0.0, I_bar - A - held)

    # Uniform thinning: every flow and every stock scales with the throughput,
    # so every RATE -- the excess return, and hence the return on equity -- is
    # invariant to it, and only leverage moves them.
    float_idle = e["premium_float"] * (1.0 - offset / held) if held > 0 else 0.0
    income = (e["income"] - e["collateral_interest"] - e["premium_float"]) * thr \
        + float_idle * thr
    ee = ((e["econ_pnl"] - e["collateral_interest"] - C.r * I_inf)
          / I_inf)                                   # shares-only, see the header
    g_max = max_debit_growth(C, measure, L_real, eps)
    return {
        "A": A, "A*": A_star, "L_max": L_max, "L": L_real,
        "u*": C.gamma_s * L_max,
        "capacity": cap, "I": I_bar, "throughput": thr,
        "lambda_eff": lam * thr, "T_sat": time_to_inventory(C, occ, lam, cap),
        "debit": debit, "income": income,
        "econ_excess_shares": ee,
        "g_max": g_max,
        "draw": max_sustainable_draw(C, measure, L_real, eps, income, debit),
        # roe*A = pnl - r_b*D + r*(idle cash), and idle - D = A - I_bar, so the
        # whole ledger collapses to section 9's [eq:levered-excess] -- the
        # excess earned on leverage less the spread paid on the borrowed part.
        "roe_excess": levered_excess(ee, L_real, C.fin_spread,
                                     cash=held / I_bar),
    }


# ----------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------

def _fmt(v, spec, width, never=False):
    """Format to `spec`, but let the two infinities say what they mean."""
    if v == float("inf"):
        return f"{'never' if never else '+inf':>{width}}"
    if v == float("-inf"):
        return f"{'-inf':>{width}}"
    return format(v, spec)


def frontier(C, measure, far, econ, A_30, eps=0.10):
    """The (gamma_s, A, eps) frontier for a finite account.

    Three readings of one steady state.  The first says how much equity the
    strategy needs and how little of the broker's permission survives; the
    second, what an account smaller than that gets instead; the third, what
    leverage costs in the only currency an operator spends -- cash taken out.
    """
    I_inf = econ["I"]
    print(f"   -- finite account: capacity, saturation and the draw "
          f"(eps = {eps:.0%}) --")
    print(f"      {'gamma_s':>7} {'ceiling':>7} {'u*':>6}  {'L(1%)':>7}"
          f" {'A*(1%)':>7}  {'L(10%)':>7} {'A*(10%)':>7} {'% ceil':>7}")
    for g in (1.00, 0.50, 0.25, 0.15):
        Cg = replace(C, gamma_s=g)
        l1, l10 = max_leverage(Cg, measure, 0.01), max_leverage(Cg, measure, 0.10)
        print(f"      {g:>7.2f} {1 / g:>7.2f} {g * l10:>6.3f}  {l1:>7.4f}"
              f" {I_inf / l1:>7.2f}  {l10:>7.4f} {I_inf / l10:>7.2f}"
              f" {l10 * g:>7.1%}")

    Cg = replace(C, gamma_s=0.25)
    sat = saturation(Cg, measure, far, eps, equity=1.0, econ=econ)
    A_star = sat["A*"]
    print(f"      at gamma_s = 0.25:  L_max = {sat['L_max']:.4f},"
          f"  A* = {A_star:.2f} lots,  E[W] = {econ['E[T]']:.2f}y")
    print(f"      {'A':>6} {'cap':>7} {'T_sat':>7} {'thruput':>7} {'debit':>6}"
          f" {'income':>6} {'draw':>7} {'draw/A':>6} {'RoE-r':>7}")
    grid = [1.0, 3.0, 5.0, A_30] + [x * A_star for x in (0.78, 0.99, 1.0, 1.10)]
    for A in sorted(grid) + [float("inf")]:
        s = saturation(Cg, measure, far, eps, equity=A, econ=econ)
        print(f"      {A:>6.2f} {s['capacity']:>7.2f}"
              f" {_fmt(s['T_sat'], '>7.1f', 7, never=True)} {s['throughput']:>7.1%}"
              f" {s['debit']:>6.3f} {s['income']:>6.4f}"
              f" {_fmt(s['draw'], '>7.4f', 7)} {s['draw'] / A:>6.2%}"
              f" {s['roe_excess']:>+7.3%}")

    # The leverage axis stops at whichever of two ceilings comes first: the
    # broker's, and the STRATEGY's own -- a book cannot grow past the
    # stationary demand E[I(inf)], so realized leverage is capped at
    # E[I(inf)]/A however much is permitted.  Drifting up to that cap is
    # II-13's untended account, which levers itself without anyone deciding to.
    L_reach, L_broker = I_inf / A_30, 1.0 / Cg.gamma_s
    L_cap = min(L_reach, L_broker)
    print(f"      the draw constraint at A = {A_30:.2f} (the model's own 30y"
          f" capital), gamma_s = 0.25:")
    print(f"      [L <= {L_cap:.3f}: the broker permits {L_broker:.2f} and the"
          f" wheel demands E[I(inf)]/A = {L_reach:.2f}, whichever binds first]")
    print(f"      {'L':>7} {'f*':>7} {'drawdown':>8} {'P(liq)':>7} {'g_max':>8}"
          f" {'draw':>8} {'draw/A':>7} {'RoE-r':>8}")
    ladder = (1.0, max_leverage(Cg, measure, 0.01), sat["L_max"],
              1.25, 1.5, 2.0, 3.0, L_cap)
    # Dedupe on what the column will SHOW, but compute on the exact value: in
    # the Q-world two rungs of the ladder are the same 1.0001 to four places.
    rungs = {round(L, 4): L for L in ladder if L <= L_cap}
    for L in sorted(rungs.values()):
        s = saturation(Cg, measure, far, eps, equity=A_30, L_max=L, econ=econ)
        f = liquidation_barrier(L, Cg.gamma_s)
        print(f"      {L:>7.4f} {f:>7.4f} {1 - f:>8.1%}"
              f" {liquidation_prob(Cg, measure, L):>7.4f}"
              f" {_fmt(s['g_max'], '>+8.4f', 8)} {_fmt(s['draw'], '>8.4f', 8)}"
              f" {_fmt(s['draw'] / A_30, '>7.2%', 7)} {s['roe_excess']:>+8.3%}")


# ----------------------------------------------------------------------
# Sensitivity: how far the capacity result moves when the stock is not the
# running example's
#
# A* = E[I(inf)]/L_max is the equity a wheel needs, and every number in the
# block above is that quantity at ONE stock, sigma = 20% and mu = 10%.  This
# is the only place the article asks how much of it belongs to the stock and
# how much to the strategy, and the answer sorts the parameters into two
# kinds that behave nothing alike.
#
# The dials an operator CHOOSES are benign and near-linear.  A* goes exactly
# as 1/T along the cadence -- lambda ∝ 1/T with E[W] untouched, so it is an
# identity rather than a fit -- nearly as lambda along p*, and sub-linearly
# in the call length n.  Selling puts twice as often needs twice the equity,
# which is what anyone would guess before computing anything.
#
# The two an operator only ESTIMATES are not benign.  A* runs 3.31 / 6.81 /
# 13.41 / 26.58 across sigma = 15 / 20 / 25 / 30% and diverges at 38.7%, where
# nu = 0 and lots stop returning at all; the elasticity d ln A*/d ln sigma is
# about 2.8 at the running example, so a 1% relative error in the volatility
# estimate is a 2.8% error in the equity required, and it is unbounded as the
# boundary is approached.  Along mu it is 19.23 at 7%, 6.81 at 10% and 3.74
# at 13%, with no stationary state at all at 4%.  Two stocks a practitioner
# would describe the same way -- "a quality name around 20 vol" -- differ by
# 2x in the equity their wheels need if one of them is actually at 25.
#
# Both terms of A* = E[I(inf)]/L_max move the same way, which is why the
# effect compounds: survivable leverage collapses toward 1 exactly where the
# inventory demand explodes, so the equity discount the broker's permission
# buys -- 32% at the running example -- is 50% at sigma = 15% and 14% at
# sigma = 25%.  Leverage helps least precisely where capital is scarcest.
#
# Two things this sweep deliberately does not report.  Income and RoE:
# above sigma = 27.4% the capital integral diverges (m > sigma^2 fails) while
# the lot count is still perfectly stationary, so every column here is
# count-based and the divergence is flagged instead of being quietly
# integrated.  And the Q-world: mu does not enter it, so half the sweep would
# be a no-op -- the pricing measure's own version of these figures is
# frontier()'s, printed under the Q heading of every report.
# ----------------------------------------------------------------------

def _sweep_cell(C, measure, A_ref, gamma_s, eps, x_cap=60.0):
    """One sensitivity cell: a stationary solve and the capacity it implies.

    `A_ref` is the account the throughput and fill-time columns are read at
    -- one fixed equity across the whole sweep, so those two columns answer
    "what does an operator who sized for the running example get on THIS
    stock" -- and None means the unconstrained operator, which is how the
    reference cell itself is solved.
    """
    crit = criteria(C, measure)
    theta = crit["tail_exponent"]
    cell = {"nu": crit["nu"], "theta": theta, "resolved": False,
            "count_ok": crit["count_ok"], "capital_ok": crit["capital_ok"]}
    if not crit["count_ok"]:
        return cell                    # nothing stationary to report at all
    # The census decays like e^{-theta*x}, so a grid sized for the running
    # example's theta = 2.75 truncates a flatter one.  x_max is set by the
    # same rule report() applies to the capital integral, theta*x_max > 8.
    #
    # Past x_cap the cell is refused rather than approximated.  It is not a
    # cost dodge: theta -> 0 IS the stability boundary, where E[W] diverges,
    # and nu there is a difference of two numbers that cancel -- sigma = 30%
    # at mu = 7% is nu = 7e-18 rather than the exact zero it should be, which
    # asks for a grid of 4e18 cells and takes the process down with it.  A
    # cell this flat has no quotable answer at any grid; saying so is the
    # honest report.
    if 8.0 / theta > x_cap:
        return cell
    far = stationary_converged(C, measure, x_max=max(20.0, 8.0 / theta))
    e = economics(C, measure, far)
    s = saturation(replace(C, gamma_s=gamma_s), measure, far, eps,
                   equity=A_ref, econ=e)
    cell.update({k: s[k] for k in ("A*", "L_max", "throughput", "T_sat")})
    cell.update({"I": e["I"], "E[W]": e["E[T]"], "lambda": e["lambda"],
                 "siegmund": e["E[T]_siegmund"], "x_max": far["x_max"],
                 "j_max": far["j_max"], "tail_gap": far["tail_gap"],
                 "tail_ok": far["tail_ok"], "resolved": True})
    return cell


def _sweep_job(job):
    """One cell of the sensitivity sweep.  A pmap worker."""
    return _sweep_cell(*job)


def _sweep_axes():
    """(axis, label, Config) for every one-at-a-time cell of the sweep."""
    cells = [("sigma", f"{s:.0%}", Config(sigma=s))
             for s in (0.15, 0.20, 0.25, 0.28)]
    cells += [("mu", f"{mu:.0%}", Config(mu=mu))
              for mu in (0.04, 0.07, 0.10, 0.13)]
    cells += [("p*", f"{p:.0%}", Config(p_star=p))
              for p in (0.05, 0.10, 0.20, 0.35)]
    cells += [("tau_c", f"n={n}", Config(n=n)) for n in (1, 2, 4, 8, 13)]
    cells += [("cadence", f"T={w}wk", Config(cadence=w / 52)) for w in (1, 2, 4)]
    return cells


def sensitivity(measure="P", gamma_s=0.25, eps=0.10, workers=None):
    """The sweep: A* along each parameter, and on the (sigma, mu) plane.

    Every cell re-solves the depth walk, which is what makes this the one
    sweep in the project that the process pool is for -- gamma_s, A and eps
    never touch the walk, so a whole frontier comes out of a single solve,
    and none of these parameters does.
    """
    base = Config()
    ref = _sweep_cell(base, measure, None, gamma_s, eps)
    A_ref = ref["A*"]

    # Both tables go through the pool in ONE round.  Their slowest cells are
    # the near-boundary ones and they sit in different tables, so two rounds
    # would run those two back to back for no reason.
    cells = _sweep_axes()
    sig, mus = (0.15, 0.20, 0.25, 0.30), (0.04, 0.07, 0.10, 0.13)
    plane = [Config(sigma=s, mu=mu) for s in sig for mu in mus]
    got = pmap(_sweep_job, [(C, measure, A_ref, gamma_s, eps)
                            for C in [c for _, _, c in cells] + plane],
               workers=workers)
    got, grid = got[:len(cells)], got[len(cells):]

    print("\n" + "=" * 78)
    print("SENSITIVITY: how far A* moves when the stock is not the running "
          "example's")
    print("=" * 78)
    print(f"   A* = E[I(inf)]/L_max is the equity a wheel needs, in share "
          f"prices, at gamma_s = {gamma_s:.2f} and eps = {eps:.0%}; E[I] is "
          f"A* unlevered,\n   since L_max = 1 when shares are paid for in "
          f"full.  A/A* and T_sat are what an account sized on the\n   running "
          f"example (A = {A_ref:.2f}) gets on the stock in that row: the "
          f"throughput it retains and the years\n   it takes to fill.  'never' "
          f"is an account that is never full, the strategy demanding less "
          f"than it may hold.\n   cap? is whether stationary CAPITAL converges "
          f"(m > sigma^2); the count columns beside it are unaffected.  Each "
          f"cell is solved until\n   doubling the period cap moves E[J] by "
          f"less than 1%, so the figures below carry that much truncation.")
    print(f"      {'axis':>7} {'cell':>6} {'nu':>8} {'theta':>6} {'lambda':>7}"
          f" {'E[W]':>6} {'E[I]':>8} {'L_max':>7} {'A*':>8} {'A/A*':>6}"
          f" {'T_sat':>7} {'cap?':>5}")

    flags = []
    for (axis, label, _), c in zip(cells, got):
        if not c["resolved"]:
            why = ("nu <= 0: lots never return, and no stationary anything"
                   if not c["count_ok"] else
                   "nu > 0 but at the boundary: E[W] is beyond any affordable "
                   "grid")
            print(f"      {axis:>7} {label:>6} {c['nu']:>+8.4f} "
                  f"{c['theta']:>6.2f}   -- {why}")
            continue
        # A cell whose tail was still growing when the cap was reached is a
        # LOWER BOUND, and says so in the two columns the truncation moves.
        lb = " " if c["tail_ok"] else ">"
        print(f"      {axis:>7} {label:>6} {c['nu']:>+8.4f} {c['theta']:>6.2f}"
              f" {c['lambda']:>7.2f} {lb}{c['E[W]']:>5.2f} {lb}{c['I']:>7.2f}"
              f" {c['L_max']:>7.4f} {lb}{c['A*']:>7.2f} {c['throughput']:>6.1%}"
              f" {_fmt(c['T_sat'], '>7.1f', 7, never=True)}"
              f" {'yes' if c['capital_ok'] else 'NO':>5}")
        if not c["tail_ok"]:
            moved = ("no doubling measured" if c["tail_gap"] is None
                     else f"+{c['tail_gap']:.1%} on the last doubling")
            flags.append(f"{axis}={label} ({moved}, E[W]/Siegmund = "
                         f"{c['E[W]'] / c['siegmund']:.2f})")
    if flags:
        print(f"      [> = tail cap reached with the sum still growing, so a "
              f"lower bound: {'; '.join(flags)}]")

    # The one interaction worth a grid: sigma and mu meet only through
    # nu = mu - delta - sigma^2/2 and theta = 2nu/sigma^2, so the plane is
    # where the two stability boundaries of [the stability section] are
    # curves rather than points, and where an operator reads off what drift
    # a stock of their volatility needs before the wheel has a steady state.
    print(f"\n   -- A* on the (sigma, mu) plane, same gamma_s and eps --")
    print(f"      [count boundary nu = 0 at mu = delta + sigma^2/2; capital "
          f"boundary at mu = delta + sigma^2, marked *:\n       inside it the "
          f"lot COUNT is stationary and the capital integral is not.  'never' "
          f"is nu <= 0; '~inf' is nu > 0\n       but so close to the boundary "
          f"that E[W] is finite in principle and unquotable in practice]")
    print(f"      {'':>9} " + "".join(f"{f'mu={mu:.0%}':>10}" for mu in mus))
    for i, s in enumerate(sig):
        row = grid[i * len(mus):(i + 1) * len(mus)]
        out = []
        for c in row:
            if not c["count_ok"]:
                out.append(f"{'never':>10}")
            elif not c["resolved"]:
                out.append(f"{'~inf':>10}")
            else:
                out.append(f"{'>' if not c['tail_ok'] else ' '}{c['A*']:>8.1f}"
                           + ("*" if not c["capital_ok"] else " "))
        print(f"      sigma={s:.0%} " + "".join(out))
    print(f"      [the running example is sigma=20%, mu=7%: A* = {A_ref:.2f}]")


def report(C, args):
    print("\n" + "=" * 78)
    print(f"REGIME: {C.label}   p*={C.p_star:.0%}  tau_p={C.tau_p:.4f}  "
          f"T={C.cadence:.4f}  tau_c={C.tau_c:.2f}  sigma={C.sigma:.0%}  "
          f"delta={C.delta:.1%}  mu={C.mu:.0%}  r={C.r:.0%}")
    print("=" * 78)

    for measure in ("P", "Q"):
        crit = criteria(C, measure)
        m, s = C.world(measure)
        theta = crit["tail_exponent"]
        print(f"\n-- {measure}-world:  m = {m:+.4f}   nu = {crit['nu']:+.4f}   "
              f"tail exponent 2nu/sigma^2 = {theta:.2f}")
        print(f"   lot count stable (nu > 0):    "
              f"{'YES' if crit['count_ok'] else 'NO':>3}   ({crit['nu']:+.4f})")
        print(f"   capital stable (m > sigma^2): "
              f"{'YES' if crit['capital_ok'] else 'NO':>3}"
              f"   ({m:.4f} vs {crit['sigma2']:.4f})")
        if not crit["count_ok"]:
            print("   -> lots trap forever with positive probability; "
                  "E[T] and stationary I* diverge.")
            continue

        occ = occupation(C, measure, h=args.h, x_max=args.x_max)
        e = economics(C, measure, occ)
        print(f"   k* = {e['k']:.4f}   realized assignment {e['p_real']:.3f}"
              f"   E[d] = {e['E[d]']:.3f}   E[x0] = {e['E[x0]']:.4f}"
              f"   q(x0) = {e['q(x0)']:.3f}")
        print(f"   c_p = {e['c_p']:.5f}   lambda = {e['lambda']:.2f}/yr")
        print(f"   {'horizon':>10} {'E[I]':>8} | {'cost cap':>9} {'cash inc':>9}"
              f" {'excess/yr':>10} | {'mkt cap':>8} {'econ P&L':>9} {'excess/yr':>10}")
        for H in (5.0, 10.0, 30.0):
            x = economics(C, measure, occ, horizon=H)
            print(f"   {f'{H:.0f}y':>10} {x['I']:>8.2f} | {x['capital']:>9.2f}"
                  f" {x['income']:>9.4f} {x['excess']:>+10.4f}"
                  f" | {x['mv_capital']:>8.2f} {x['econ_pnl']:>9.4f}"
                  f" {x['econ_excess']:>+10.4f}")
            if measure == "Q":
                lk = x["leak"] / x["mv_capital"]
                resid = x["econ_excess"] + lk
                print(f"   {'':>10} {'':>8}   no-arbitrage residual "
                      f"{x['econ_excess']:+.4f} + leak {lk:.4f} = {resid:+.4f}")
        x30 = economics(C, measure, occ, horizon=30.0)
        print(f"   per lot: P[eventual exit] = {occ['P[exit]']:.4f}"
              f"   call premiums {occ['E[prem]']:.4f}"
              f"   upside given away at call-away {occ['E[exitcost]']:.4f}")
        print(f"   30y flows/yr: premiums {x30['premiums']:.4f}"
              f"   dividends {x30['dividends']:.4f}"
              f"   acquisition loss {x30['acq_loss']:.4f}"
              f"   call-away loss {x30['call_away_loss']:.4f}")
        esc = occ["escaped"]
        print(f"   [near grid {occ.get('method', 'h=' + str(occ['h']))}, x_max={occ['x_max']}, "
              f"{occ['steps']} periods; mass escaping the grid: {esc:.2e}]")

        if not args.far:
            continue
        # Counts converge by x_max = 20 and want the extrapolation; the
        # capital integral below wants the far tail and tolerates a coarse h,
        # so the two are computed on grids sized for their own job.
        far = stationary(C, measure, h=args.far_h)
        f = economics(C, measure, far)
        t90 = time_to_fraction(C, far, 0.9)
        print(f"   stationary ({far['method']}, x_max={far['x_max']},"
              f" {far['steps']} periods, escaped {far['escaped']:.2e}):")
        print(f"     E[T] = {f['E[T]']:.2f}y ({f['E[J]']:.1f} call periods)"
              f"   Siegmund {f['E[T]_siegmund']:.2f}y"
              f"   E[I] = {f['I']:.2f}   time to 90% of it: "
              f"{'never' if t90 == float('inf') else f'{t90:.0f}y'}")
        if crit["capital_ok"]:
            wide = economics(C, measure, occupation(
                C, measure, h=args.far_h, x_max=args.far_x_max, eps=1e-7))
            conv = (theta - 1) * args.far_x_max
            flag = "" if conv > 8 else f"  [NOT converged: (theta-1)*x_max={conv:.1f}]"
            print(f"     stationary capital = {wide['capital']:.1f}"
                  f"   excess = {wide['excess']:+.4f}/yr"
                  f"   [single grid h={args.far_h}, x_max={args.far_x_max}]{flag}")
        else:
            print("     stationary capital = INFINITE (m < sigma^2): the mean is "
                  "carried by depths the system reaches only over centuries.")

        frontier(C, measure, far, f, x30["mv_capital"])


def _grid_job(job):
    """One (measure, h, x_max) cell of grid check (a).  A pmap worker."""
    C, measure, h, xm = job
    occ = occupation(C, measure, h=h, x_max=xm)
    return economics(C, measure, occ, horizon=30.0), occ["escaped"]


def _basis_job(job):
    """One (config, measure, x_max) cell of grid check (b).  A pmap worker."""
    cfg, measure, xm = job
    return occupation(cfg, measure, h=0.05, x_max=xm, eps=1e-7)["E[basis]"]


def convergence_check(args):
    """(a) finite-horizon numbers are grid-insensitive; (b) the criterion bites."""
    print("\n" + "=" * 78)
    print("GRID CHECK (a): 30-year numbers vs. grid resolution and extent")
    print("=" * 78)
    C = Config(label="Standard")
    print(f"{'meas':>5} {'h':>6} {'x_max':>6} {'E[I]':>8} {'capital':>9}"
          f" {'income':>9} {'excess':>10} {'escaped':>10}")
    cells = [(C, measure, h, xm)
             for measure in ("P", "Q")
             for h, xm in ((0.02, 4.0), (0.01, 4.0), (0.01, 6.0), (0.005, 4.0))]
    for (_, measure, h, xm), (x, esc) in zip(cells, pmap(_grid_job, cells)):
        print(f"{measure:>5} {h:>6.3f} {xm:>6.1f} {x['I']:>8.3f}"
              f" {x['capital']:>9.3f} {x['income']:>9.4f}"
              f" {x['excess']:>+10.4f} {esc:>10.2e}")

    print("\n" + "=" * 78)
    print("GRID CHECK (b): does sum_j E[e^{x_j}; alive] converge?  (m > sigma^2 ?)")
    print("=" * 78)
    grid = [4.0, 8.0, 16.0, 32.0]
    print(f"{'regime':>14} {'meas':>5} {'m':>8} {'sig^2':>8} {'2nu/s^2':>8}   "
          + "".join(f"{f'xmax={v:g}':>11}" for v in grid))
    cases = [("Standard", Config(label="Standard"), "P"),
             ("Standard", Config(label="Standard"), "Q"),
             ("sigma=25%", Config(sigma=0.25), "P"),
             ("delta=4.5%", Config(delta=0.045), "P")]
    cases = [c for c in cases if criteria(c[1], c[2])["count_ok"]]
    jobs = [(cfg, measure, xm) for _, cfg, measure in cases for xm in grid]
    got = pmap(_basis_job, jobs)
    for i, (label, cfg, measure) in enumerate(cases):
        crit = criteria(cfg, measure)
        vals = got[i * len(grid):(i + 1) * len(grid)]
        print(f"{label:>14} {measure:>5} {crit['m']:>8.4f} {crit['sigma2']:>8.4f}"
              f" {crit['tail_exponent']:>8.2f}   "
              + "".join(f"{v:>11.1f}" for v in vals)
              + ("   converges" if crit["capital_ok"] else "   DIVERGES"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--h", type=float, default=None,
                    help="one near grid at this step (unset: the Richardson pair, II-32)")
    ap.add_argument("--x-max", type=float, default=4.0)
    ap.add_argument("--far-h", type=float, default=0.025)
    ap.add_argument("--far-x-max", type=float, default=50.0)
    ap.add_argument("--no-far", dest="far", action="store_false")
    ap.add_argument("--no-sweep", dest="sweep", action="store_false")
    ap.add_argument("--no-grid-check", dest="grid_check", action="store_false")
    args = ap.parse_args()

    for C in (Config(p_star=0.20, label="Standard"),
              Config(p_star=0.10, label="Conservative")):
        report(C, args)
    if args.sweep:
        sensitivity()
    if args.grid_check:
        convergence_check(args)


if __name__ == "__main__":
    main()
