# Stability: Two Ways to Be Buried, and a Third if You Borrow {#sec:stability}

The wheel never stops selling puts. Lots arrive whatever else is happening, and they leave only when the market comes back to fetch them. So the question that decides whether the strategy is operable at all is whether the warehouse stays finite — and it turns out there are two separate ways for the answer to be no, with two different boundaries, and the stricter one is not the one people worry about.

<a id="para:boundaries-belong-to-the-stock"></a>
Both of those are properties of the stock. An operator who borrows to hold the warehouse acquires a third that is a property of themselves, and it is the only one of the three that is fast.

## The first boundary: do lots come back?

By [the holding-time section](#para:holding-first-passage-question), a lot leaves when its depth walk first stands at or below zero on a day a call expires. A walk drifting downward gets there eventually with certainty; a walk drifting upward may never get there at all. The condition is simply that the drift points the right way:

**ν  =  μ − δ − σ²/2  >  0**    {#eq:count-criterion}

Above the line, every lot eventually comes back, mean holding time is finite, and Little's law returns a finite inventory. Below it, a fixed fraction of every year's assignments — [eq:trapped](#eq:trapped) — never returns. Those lots accumulate at a constant rate, forever, and no amount of patience recovers them. The failure is not that returns are poor; it is that the strategy has an absorbing state and keeps feeding it.

Rearranged, this is a statement about volatility: the wheel needs **μ − δ > σ²/2**. At μ = 10% and δ = 2.5%, that means σ below **38.7%**.

## The second boundary: does the capital come back?

Counting lots is not counting money, as [the inventory section](#para:counts-not-money) warned. A lot's cost basis, measured against today's price, is e^x — exponential in depth. So even where the *number* of trapped lots is finite, the capital they represent need not be.

Follow one surviving lot for a call period. Its depth moves by −ν·τ_c + σ·√τ_c·Z, so its basis-to-price ratio is multiplied by e^(−ν·τ_c + σ·√τ_c·Z), whose expectation is

E[ multiplier ]  =  e^( (σ² − m) · τ_c )    {#eq:basis-multiplier}

The lot's relative basis shrinks in expectation only if σ² < m. Equivalently — and this is the version worth remembering — the operator's capital is denominated in shares while their commitment is denominated in dollars paid, so what has to decay is E[1/S]. For a lognormal price that decays exactly when

**m  =  μ − δ  >  σ²**    {#eq:capital-criterion}

The same condition appears from the other end. The depth census of [eq:census](#eq:census) has an exponentially decaying tail, ρ(x) ~ e^(−θ·x), with

θ  =  2ν / σ²    {#eq:theta}

and capital integrates e^x against that census. The integral converges only if θ > 1 — which is [eq:capital-criterion](#eq:capital-criterion) again. The tail exponent is the single most informative number about a configuration of this strategy: it says how fast the deep strata thin out, and whether the money in them is bounded.

It also has a name outside this article. θ = 2ν/σ² is the rate at which a drifting random walk's all-time worst level decays — in insurance mathematics, the **adjustment coefficient** of Cramér and Lundberg, the number that governs whether an insurer's reserves ever run out ([Asmussen](#ref:asmussen-2003) treats it in his chapter on Cramér–Lundberg theory). An actuary reading θ > 1 sees the whole structure at a glance: a condition on how heavily the tail is discounted, of exactly the form their own ruin problem turns on. The strategy's capital boundary and an insurer's solvency boundary are the same mathematics wearing different clothes, which is less of a coincidence than it looks — both are asking whether rare, deep excursions are rare enough to pay for.

Seen through [the inventory section](#sec:inventory)'s generalised law, the two boundaries stop being two unrelated convergence questions and become one. H = λG needs a finite arrival rate and a finite per-lot total G, and [Whitt's](#ref:whitt-1991) statement of it is an equivalence, so each boundary is one of those requirements failing:

- **lots return if and only if W is finite** — the weighting f = 1, which is the count;
- **their capital returns if and only if G is finite at f = e^x** — the same law, weighted by what a lot actually ties up.

Below the first boundary the holding times themselves diverge and the count goes with them. Between the two, the count law survives intact and it is the *weighted* total that runs away. So this section is not a separate stability theory bolted onto the inventory section; it is the failure analysis of the identity that section is built on, and the strategy has exactly as many boundaries as that identity has hypotheses.

In volatility terms the capital boundary sits at **σ < 27.4%** — against 38.7% for the lot count. The two are far apart, and the running example sits well inside both:

| | condition | boundary in σ | boundary in δ | Standard regime |
|---|---|---|---|---|
| lots come back | μ − δ > σ²/2 | σ < 38.7% | δ < 8.0% | ✔ comfortable |
| capital comes back | μ − δ > σ² | σ < 27.4% | δ < 6.0% | ✔ **by 7.4 points** |

At σ = 20% and δ = 2.5%, the strategy clears the capital boundary by 7.4 volatility points, or 3.5 points of dividend yield; at the twentieth century's μ ≈ 13% the two boundaries stand at 45.8% and 32.4%. A name at 28% volatility, or the same name raising its payout to 6%, is on the other side — where lots still recycle, one by one, but the expected capital tied up in them does not converge.

Between the two boundaries lies a regime worth naming, because it is counterintuitive: **every lot comes back, and the capital still runs away.** Inventory is finite, each individual position resolves eventually, nothing looks broken from the inside — and expected capital is unbounded, because the rare very deep lots cost exponentially more than the common shallow ones. An operator in this band who reasons "every position I have ever held has eventually recycled" is stating something true and irrelevant.

### What the divergence looks like to someone with a balance

Unbounded expected capital is a statement about an operator with unlimited money, and no real account has any. [The constrained section](#sec:constrained) gives capacity a ceiling set by the account's equity, and a put whose assignment would breach it is not sold. Nothing can then diverge: the account holds what it can pay for and refuses the rest.

So past the capital boundary what runs away is not the capital committed but the capital *demanded* — A\*, the equity at which the ceiling stops binding — and what shrinks is the fraction of the strategy the account manages to run. Reading that fraction for an account sized at the running example's own A\* of 6.81 share prices, and moving the stock underneath it:

| σ | where it sits | A\* | share of the strategy that account runs |
|---|---|---|---|
| 20.0% | inside both | 6.81 | 100% |
| 25.0% | inside both | 13.41 | 51% |
| 27.4% | *on* the capital boundary | 18.46 | 37% |
| 30.0% | past it | 26.58 | 26% |
| 38.7% | on the count boundary | infinite | 0% |

The crossing is not a cliff. At the capital boundary itself the account is still running over a third of the wheel, and the fraction reaches zero only at the *first* boundary, where holding time itself is infinite. What the second boundary marks is where the equity required begins to move much faster than the stock does: 30% volatility is not a different asset class from 20%, and it asks for four times the money.

And note what that failure mode looks like from the inside: **no margin call, no loss, nothing a statement would show.** An account past the capital boundary holds a handful of deep lots, sells a put only when one of them finally leaves, and has quietly stopped being a wheel while every position in it still resolves exactly as promised.

## The third boundary: does the account outrun its own debt?

Neither boundary so far moves when the operator buys the stock on borrowed money. [eq:count-criterion](#eq:count-criterion) is a statement about the drift of a random walk and [eq:capital-criterion](#eq:capital-criterion) one about E[1/S]; financing changes who paid for the shares, not how the price moves. What borrowing adds is a boundary of its own, and it is derived in [the constrained section](#sec:constrained) by the same first-passage argument as everything else here.

Its two ingredients are a race. A book carried on a debit is sold out when the debit rises to a fixed fraction of what the book is worth at market; the market value moves with the price, whose median grows at ν; and the debit grows at a rate the operator sets by deciding what to do with the income — call it g, defined in [eq:debit-growth](#eq:debit-growth). The ratio of the two is one more drifting walk against one more barrier, and it drifts away from that barrier rather than toward it only if

**ν  >  g**    {#eq:account-criterion}

Three things about it earn it a place beside the other two rather than above them.

**It is the only one of the three that spares an unlevered account.** An operator who borrows nothing has no debit, no barrier, and no exposure to this boundary whatever the stock does. That is the whole reason it is third rather than first: the other two bind everybody.

**It is the only one of the three the operator can move.** ν belongs to the stock, and all an operator can do about it is own something else. g is a cash policy, revisited every time income arrives, and it moves survival by a factor of two and a half: measured over the thirty years after an account fills up, retaining all income gets **12%** of accounts sold out, and withdrawing the income while the interest accrues gets **31%** — on identical stocks, at identical leverage, on the same price paths. Retained income pays the debit down; withdrawn income leaves the interest to compound on it. [The constrained section](#sec:constrained) has all four policies and the mechanism in full.

**And it is the fast one.** The other two can be crossed for years before an operator notices, because all they withhold is recoveries that were never on a schedule to begin with. This one ends the account on a particular morning, at a price someone else chose, and the recovery that follows is no use because the shares are gone.

One caution about the arithmetic, which the same section carries in full. The closed form pins the withdraw-everything policy at g = r_b = 5%, just inside ν = 5.5%; simulated, the rate that policy actually realizes is **about +0.9%**, because withdrawing the income shrinks the account faster than the interest compounds the debit. Read as ν > g, the boundary is then far from crossed, and the policy is still the one liquidated most often: ν is how fast a book grows while it keeps its lots, and an account shrinking against the price has a book that grows more slowly. ν > g is the criterion for an account that holds its size; the evidence beyond it is the ranking of the policies, not any nominal rate.

(The two liquidation figures are from `python code/wheel_sim.py --scenario constrained --paths 16000`, at a fixed seed.)

## What the option market thinks

Now run both of the stock's own tests under the market's pricing drift, m = r − δ = 2.5%, which by [the entry section](#para:one-drift-two-readings) is a full reading of the model rather than a different model:

| | real world (m = 7.5%) | the market's prices (m = 2.5%) |
|---|---|---|
| ν | +5.5% | +0.5% |
| tail exponent θ | 2.75 | **0.25** |
| lots come back | ✔ | ✔ barely |
| capital comes back | ✔ | ✘ **fails** |
| mean holding time | 0.97 years | ≈ 9 years |
| equilibrium lots | 10.1 | ≈ 94 |

**The option market prices this stock as one whose wheel inventory never clears.** Under the measure that sets the premiums the operator collects, holding times run to nine years, equilibrium inventory approaches a hundred lots, and expected capital is infinite. The third boundary tightens in step, since ν is the ceiling on g: the room a levered operator has to take cash out of the account falls from 5.5% a year to half a point.

This is the sharpest statement in the article, and it is not a paradox. Risk-neutral pricing is what the market charges to bear risk; it deliberately assumes away the compensation for holding equities. Reading the wheel in that measure therefore shows the strategy stripped of its only real engine — and what remains does not clear. **The entire difference between a wheel that recycles in a year and one that never recycles is the equity risk premium μ − r = 5%.** The strategy is not an income machine that happens to hold stock. It is a leveraged bet that stocks go up, wearing the costume of an income machine, and its stability rests on the same assumption its returns do.

## The ratchet: crash, then flatline

Boundaries describe steady states. The way real portfolios get into trouble is a transition, and one shape of transition is far worse than the others.

A geometric decline — the stock falling by the same percentage repeatedly — is the *benign* case, which is worth knowing because it is the one that sounds most alarming. Each successive assignment happens at a lower price, so each new lot's basis is a fixed fraction of the last, and the total cost basis of infinitely many lots converges like a geometric series. Falling markets, by themselves, do not bury the strategy; they buy inventory ever more cheaply.

What buries it is falling and then *stopping*. Simulating a crash (a quarter with an expected 30% log-drop at 35% volatility) followed by three years of flat market at μ = 0, then a return to calm, on a stock that pays no dividend:

    year                     1.0    2.0   2.25    3.0    4.0    5.0    6.0    8.0   10.0
    lots held               3.01   4.47   6.52   9.01  10.90  11.91  12.28  11.17  10.22
    capital, market value   3.20   4.66   6.72   9.20  11.10  12.10  12.48  11.37  10.42
    capital, cost basis     3.48   5.23  10.06  13.05  16.44  18.45  19.19  17.67  16.06
    paper loss (the gap)    0.28   0.57   3.34   3.85   5.35   6.35   6.71   6.30   5.64

Two things happen, and on a weekly cadence the first is no longer negligible. Through the crash quarter itself inventory rises from 4.5 to 6.5 lots: thirteen puts are sold into a falling market in the space of that quarter, where an operator selling monthly would have written three.

Market-value capital rises with the lot count, 4.7 to 6.7, and it can do nothing else — at market a share is worth a share however far it has fallen, so Track B counts lots and only lots. What nearly doubles is the *cost basis*, 5.2 to 10.1. The difference between the two rows is the accumulated paper loss on standing inventory, as [the returns section](#sec:returns) named it, and it is the one quantity in the table that behaves violently: **nearly sixfold in a single quarter, 0.6 to 3.3.** That is the crash's real signature. It is not capital newly committed; it is capital already committed and now under water. And it comes back only slowly with the market: between years 6 and 10 the lot count falls by a sixth, 12.3 to 10.2, and the paper loss by less, 6.7 to 5.6.

But the larger damage is still the flatline that follows. With μ = 0 the drift on that stock becomes ν = −2%, in the unstable region on *both* criteria, and the warehouse simply fills: lots keep arriving at 10.4 a year and few leave. Inventory **nearly triples** from its pre-crash level over the next three years, and then almost five *further* years of restored, healthy drift claw back less than a fifth of the peak.

(Those figures come from 300 simulated paths at a fixed seed: `python code/wheel_sim.py --scenario stress --paths 300`.)

That asymmetry — filled in three years, drained in decades — is the ratchet, and it follows directly from the transient of [the inventory section](#sec:inventory). Accumulation happens at the arrival rate, which is fast and constant. Release happens at the first-passage rate, which is slow and gets slower with depth. Through the flatline the warehouse gains about 2.0 lots a year; once healthy drift returns it sheds about 0.45. A strategy whose inventory fills four times faster than it drains does not mean-revert in any sense an operator would recognize.

## Reflexivity: the parameters move together

One last reason the boundaries are closer than they look. The model treats μ, σ and δ as constants. In stress they move, they move at the same time, and every one of them moves the wrong way.

- **Volatility rises in falling markets** — reliably, and by a lot. Since it enters ν quadratically and enters both criteria, a move from 20% to 30% is enough to cross the capital boundary, and one to 40% crosses the count boundary as well. That is the level of volatility rising and staying risen, which moves ν directly. It is not what [the returns section](#para:smaller-book-moving-volatility) simulates: there volatility swings around a fixed average variance, and the book's mean holding time shortens rather than lengthens.
- **Rising volatility widens the strikes** the operator sells at a fixed p\*, which sounds protective, but the assignments that do occur land deeper.
- **Dividend cuts** arrive in exactly the same conditions, and δ falling helps ν — but a cut usually signals a fall in μ that more than offsets it.
- **The operator's own μ estimate** is at its least reliable precisely when it matters most, since the "fundamentally sound" judgment that justifies μ > 0 is being tested by the same event.

The effect compounds: everything downstream depends on ν, ν is a difference of quantities of similar size, and stress attacks every term in it simultaneously. A configuration calibrated comfortably inside both of the stock's boundaries in calm markets can be outside both in a quarter, and the transition is not gradual — [eq:trapped](#eq:trapped) turns on as soon as ν changes sign. The borrower's boundary goes the same way and for the same reason, since ν is one side of it too: the cash policy that was survivable at 20% volatility need not be at 30%, and nothing about the policy has changed.

## When the volatility moves: the boundaries as eigenvalues

Both boundaries above take σ as one number. Under [the volatility that moves](#para:volatility-that-moves), [scaled](#para:set-not-fitted) so that its variance still averages σ² over the years, a lot's depth no longer takes independent steps: each period's move depends on a volatility that the earlier moves helped set. Both boundaries survive the change, and each is still read off a single function.

> **Detour: a walk whose steps depend on a moving state.** Let a state J move as a Markov chain — here J is the volatility — and let a running total S add up steps whose distribution depends on where J stands. Probabilists call the pair a *Markov additive process*. For a walk of independent steps, E[e^(α·S_t)] = e^(t·Λ(α)) exactly, where Λ(α) is the logarithm of a year's step's moment generating function. With a state behind the steps the same holds in the long run, and Λ(α) is then the logarithm of the largest eigenvalue of the matrix whose entry in row a, column b is E[e^(α·R); J moves to b | J starts at a], R being a year's step: the powers of that matrix are what compound the years, and the largest eigenvalue of a matrix of positive entries is the rate at which its powers grow ([Asmussen](#ref:asmussen-2003), ch. XI; [Ney and Nummelin](#ref:ney-nummelin-1987) for a state that varies continuously, as the volatility does). As for independent steps, Λ's slope at zero is the long-run drift of S and its curvature there the long-run variance. With one state the matrix is a single number, and for the log price Λ(α) = α·ν + α²σ²/2.

<a id="para:boundaries-as-eigenvalues"></a>
Take S to be ln S_t. Lots come back when the log price drifts up in the long run, Λ′(0) > 0, and that slope is one period's mean log return averaged over the states the volatility visits, each weighted by the time spent in it ([Asmussen](#ref:asmussen-2003), corollary XI.2.9): how persistent the volatility is, and how it answers the price, move the lots' boundary only through where it spends its time. Capital comes back when E[S₀/S_t] decays, Λ(−1) < 0. That is the logarithm of an eigenvalue, not an average of each state's own growth rate: a turbulent stretch compounds while it lasts, so the average understates the growth, by Jensen's inequality, and a boundary read from it would sit too low. Written as the drift m each one needs, at the running example's σ = 20%:

| | one σ | the fitted process |
|---|---|---|
| lots return when m exceeds | σ²/2 = 2.00% | 2.00% |
| capital returns when m exceeds | σ² = 4.00% | 4.31% |

The lots' boundary stays where it was: the process is scaled so that its variance averages σ², and a mean drift sees that average and little else. The capital's moves by a third of a point, and the running example's m = 7.5% clears it by 3.19 points rather than 3.50 — a volatility that moves takes a third of a point of the margin without changing its average.

<a id="para:theta-moving-volatility"></a>
θ carries over the same way. Λ(−θ) = 0 is what insurance mathematics calls the Lundberg equation, and its positive root is the adjustment coefficient for a Markov additive process just as 2ν/σ² is for one σ ([Asmussen](#ref:asmussen-2003), theorem XIII.8.3); call it θ_v. A lot's chance of ever standing x deep falls in proportion to e^(−θ_v·x) as x grows, so θ_v is the rate at which the deep strata thin out, and it exceeds 1 exactly when capital comes back — Λ is convex and zero at zero, so Λ(−1) < 0 and θ_v > 1 say the same thing. At the running example θ_v = 2.08, against θ = 2.75.

## When part of a move comes back: the boundaries in permanent variance

<a id="para:boundaries-temporary"></a>
Under [the temporary parts](#para:price-partly-comes-back) the same reading applies, with the two temporary parts as the state and the log price as the running total, and here the eigenvalue has a closed form. Over any stretch the temporary parts add to ln S_t − ln S₀ only their own change, u(t) − u(0), and that change never grows beyond their spread however long the stretch runs. In the detour's terms, e^(−α·(u_f + u_s)) is an exact eigenvector of the tilted step: a year's step tilts the expectation by e^(α·(u′ − u)) for the temporary parts' change, and the eigenvector, evaluated where they end, cancels it. So Λ(α) is the permanent part's alone, α·(m − σ_P²/2) + α²·σ_P²/2, with no Jensen term, and both boundaries keep their one-σ form with the permanent variance in σ²'s place:

**lots come back when μ − δ > σ_P²/2, and their capital when μ − δ > σ_P²**

Holding the temporary parts' shares of σ² at their fitted values, σ_P² is 0.80·σ² at every σ, and the boundaries move out:

| | one σ | with the temporary parts |
|---|---|---|
| lots come back when σ is below | 38.7% | 43.4% |
| capital comes back when σ is below | 27.4% | 30.7% |
| lots come back when δ is below | 8.0% | 8.4% |
| capital comes back when δ is below | 6.0% | 6.8% |
| tail exponent θ at the running example | 2.75 | 3.71 |

The running example clears the capital boundary by 10.7 volatility points rather than 7.4. The walk itself agrees, exits and all, read where each settles within a century: at σ = 34%, past both readings' capital boundaries, a cohort of lots' expected capital grows by 1.67% a year in its hundredth year, against σ_P² − m = 1.70%, and at σ = 30% one σ's walk reads 1.47% against σ² − m = 1.50%.

Both boundaries become easier to clear, and that needs reading with care. The options are still priced at σ, a week's moves still carry nearly all of σ², and a lot assigned in a fall still has most of that fall to climb. What the temporary parts change is how variance accumulates over years, and the boundaries are statements about years. The option market's reading does not move at all. Under the pricing measure the stock's drift is r − δ in every state: an expected rebound is a real-world expected return, like μ itself, and replication prices it away with the rest. So that reading keeps one σ's boundaries, and the distance between the two worlds grows.

## The three failure modes

The wheel has three failure modes. The first two are slow, silent, and are not "losing money on a trade":

1. **ν ≤ 0** — lots stop coming back, and a fixed fraction of every year's assignments is trapped permanently.
2. **m ≤ σ²** — lots come back but the capital in them does not converge, so the strategy's demands grow without bound even while every individual position eventually resolves. Inside a finite account nothing can diverge, and the same crossing appears instead as the equity the strategy demands running away from the equity the account has, with the share of the strategy it manages to run decaying behind it.
3. **ν ≤ g** — the debit outgrows the price and someone else closes the account. This one *is* losing money on a trade, and it is the fast one; it is also the only one an unlevered operator is exempt from, and the only one any operator can move.

Of the two that bind everybody, the second is the tighter and the less intuitive, and at the article's own running parameters it is 7.4 volatility points away. Whether an operator is inside it is not a matter of temperament or conviction about the company; it is arithmetic on three numbers. Whether they are inside the third is not arithmetic on the stock at all — it is arithmetic on what they do with the cash.
