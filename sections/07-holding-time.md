# How Long a Lot Stays {#sec:holding}

[The depth section](#sec:depth) followed a lot from one call to the next. A new lot leaves at its first call with a chance of 42%. If every later call had the same chance, the average lot would wait for 2.4 calls, a little under ten weeks. But the chance does not stay the same. A lot that misses its first call is usually deeper than before, so its second call has a smaller chance, and its third a smaller one still.

This section works out how long lots really stay. It first works out what share of the lots is still held after one call, after two, and so on. Then it asks why the wait is so long, and how much of it comes from the rule that a lot can leave only on the day a call expires. After that it shows what the second and the third model change. It ends with the stocks whose lots may never leave.

## Why the chance falls

In every call period the same two things happen to a lot, however old it is: the drift takes it a little closer to its strike, and a random move takes it one way or the other. For some lots the price ends above the strike, and they leave. The lots that stay are the ones whose price fell, or did not rise enough, so on average they are deeper than all the lots were before the call. New lots start 1.55 [1.67] log-points deep. Those that miss their first call are on average 5 log-points deep when the second is sold, and those that miss seven are about 15 [16] deep when the eighth is sold. So the chance of leaving falls from call to call: it is **42%** [45%] at the first, **25%** [26%] at the second and **8%** at the eighth.

The wait for an assignment, in [the entry section](#sec:entry), was simpler. Every put has the same chance p\*, so the average wait is 1/p\* puts. A lot's wait has no such formula, because its chance at the next call depends on how many calls it has already missed.

## Detour: first-passage times

> A random walk starts some distance below a line. The time it takes to reach the line for the first time is called its **first-passage time**.
>
> Take the share price of the running example. Suppose it is 1.55 log-points below a line, and we watch it all the time. Two things move it. The drift brings it closer to the line by 5.5 log-points a year. The random moves go up as often as down, so on average they cancel, and only the drift counts. The average time T_h to reach the line is therefore the distance h divided by the drift:
>
> E[T_h]  =  h / ν  =  1.55 / 5.5  =  **0.28 years**    {#eq:first-touch}
>
> This is a little over three months, but few walks take about that long. The chance that a walk has reached the line by the time t is
>
> P(T_h ≤ t)  =  N( (ν·t − h) / (σ·√t) )  +  e^(2ν·h/σ²) · N( (−ν·t − h) / (σ·√t) )    {#eq:touch-by}
>
> The first term is the chance that the price is above the line at the time t. It is the formula [eq:qx](#eq:qx), with t in place of the call period. The second term is the chance that the price reached the line earlier and is below it again. After four weeks the two terms are 42% and 38%, so 80% of the walks have reached the line by then.
>
> Half of them reach it within about three trading days, because in a single day the price typically moves 1.3 log-points, almost the whole distance. Others go down first, and some of those go down a long way. They may also be lucky and come back quickly, but the only steady help is the drift, and it needs a year for every 5.5 log-points. One walk in 23 has still not reached the line after a year, and one in 86 after five years. These slow walks decide the average: the 4% that need more than a year make up 80% of it.
>
> All this needs ν above zero. If ν is zero, every walk still reaches the line in the end, but the average time is infinite. If ν is below zero, some walks never reach it. An example is a price that does not grow at all on average, so that m = 0 and ν = −σ²/2. If it is $50 now, it reaches $100 at some time with a chance of only 50%. This is a fair bet: the price either doubles at some time, or it falls towards zero. [Ross's *Introduction to Probability Models*](#ref:ross-probability-models) covers first-passage times.[^first-touch]

## The survival curve

<a id="para:holding-first-passage-question"></a>
A lot leaves on the first day that its call expires with the depth at zero or below. The depth is the random walk of [eq:depth-walk](#eq:depth-walk), and each call is one step of it, so the number of calls a lot waits is a first-passage time. Between those days the price may reach the strike and fall back again, and then the lot stays. In the running example the drift ν is above zero, so every lot leaves in the end. We should expect most lots to leave soon, and a few to stay for very long.

Let J be the number of calls until a lot leaves. The chance that the lot is still held after j calls is its **survival probability**, S_j:

S_j  =  P( J > j )  =  P( x₁ > 0, x₂ > 0, …, x_j > 0 )    {#eq:survival}

Here x₁, x₂ and so on are the lot's depths on the days its calls expire. The lot is still held if all of them were above zero. S_j is also a share. Take all the lots that the operator buys over many years, and count each lot's calls from the day it was assigned. S_j is the share of these lots that are still held after their j-th call.

There is no simple formula for S_j, but it can be computed call by call. For this it is not enough to know how many lots are left. We also need to know how deep they are, because the depth decides how many leave at the next call. So we follow a curve, f_j(x), which shows how the lots still held after j calls are spread over the depths. The first curve, f₀, is the distribution of the entry depth, [eq:x0-law](#eq:x0-law). Each call then does two things to the curve:

- **The price moves.** The drift shifts the curve by ν·τ_c towards the strike, and the random moves spread it out. They are normally distributed, with a spread of σ·√τ_c.
- **Some lots leave.** The lots whose depth is now zero or less are called away, and that part of the curve is cut off.

As a formula:

f_{j+1}(y)  =  ∫₀^∞ f_j(x) · φ( (y − x + ν·τ_c) / (σ·√τ_c) ) dx / (σ·√τ_c) ,   y > 0    {#eq:survival-step}

The integral goes through all the depths x at which a lot can be before the call. For each of them it multiplies the lots that are there by how likely a move from x to y is, and it adds up the results.

The area under the curve is the share of the lots that are still held:

S_j  =  ∫₀^∞ f_j(x) dx

At the start the area is one, because every lot is still held. Each call cuts a part of it off, and the area of that part is the share of all lots that leave at that call. At the second call, for example, 14 of every 100 lots leave. That is a quarter of the 58 [55] that were still held until then.[^survival]

Figure [fig:survival-curve](#fig:survival-curve) shows the result for the Standard setting, up to an age of thirty years. The left panel shows the share of the lots still held, and the right panel their mean depth. The axis for the age is logarithmic: each step to the right multiplies the age instead of adding to it, so that four weeks and twenty years fit into one picture. Of every 100 lots, about 58 [55] are still held after four weeks, nine after two years, and fewer than one after twenty.

![By the age of a lot, on a logarithmic axis: the share of the lots still held, and their mean depth. The dashed lines mark the median and the mean holding time.](../figures/survival-curve.svg){#fig:survival-curve}

The right panel shows that the lots held the longest are also the deepest. Every lot starts close to its strike. If the price then rises a little, the lot soon leaves. So it rarely stays for long unless the price falls a good way and does not come back. The nine lots of every 100 that are still held after two years are mostly of this kind. They are on average 28 [32] log-points deep, and at that depth the price is about 25% [27%] below the strike. The few that are still held after twenty years are 72 [82] log-points deep, and the price is less than half of the strike.

Old lots also bring little premium. The first call on a lot brings on average 1.66% [1.61%] of the share price. A call on a lot held for a year brings 0.16% [0.14%], and on one held for two years 0.09% [0.08%]. Even this comes from a few lots. About a quarter of the lots held for a year are still within 10 log-points of their strikes, and they bring 96% [93%] of the premium. The calls on all the others are worth next to nothing.

The left panel also gives the mean holding time. Of every 100 lots, all 100 are held during their first call, 58 during the second, 43 during the third, and so on. Added up over all calls, this makes 1,260. So the 100 lots take 1,260 calls together, and one lot takes 12.6 calls on average. The holding time W is the number of calls times the length of one call:

E[W]  =  τ_c · E[J]  =  τ_c · (S₀ + S₁ + S₂ + …)  =  4 weeks × 12.6  =  **0.97 years**    {#eq:holding}

<a id="para:holding-median"></a>
The **median holding time is eight weeks**, or two calls: 58 of 100 lots are still held after the first call and 43, fewer than half, after the second. So more than half of the lots leave within eight weeks, and yet the mean is almost a year. The reason is the few lots that stay for very long. One lot in 25 is still held after five years, one in 54 [52] after ten, and one in 150 [135] after twenty. The 15 [14] lots of every 100 that stay for more than a year make up four fifths of the mean.

The model does not divide the lots into fast and slow ones. They all start close to their strikes and follow the same rules. Only chance decides which of them leave within weeks and which stay for years.

In an operator's own records the long waits are hard to see. The natural way to measure the holding time is to average it over the lots that have already left. But the slow lots are mostly still held, so they are missing from that average. Suppose an operator has run the wheel for two years. In the model, 78 [79] of every 100 lots bought in that time have left, and their mean holding time is 0.21 years [0.20], less than a quarter of the true 0.97. After ten years it is 0.43 years [0.40], still less than half. The median of the lots that have left can be too short as well: after two years it is four weeks, not eight.

The remedy is to count the lots that are still held too. Nobody knows yet how long they will stay, but it is known at how many calls they have already stayed. So we go call by call. Of all the lots whose first call has expired, some left at it and the rest stayed. The same can be counted for the second call, among the lots that have completed one, and so on. A lot is still held after j calls if it stayed at each of them, so the shares that stayed are multiplied:

S_j  ≈  (1 − left₁/ended₁) · (1 − left₂/ended₂) · … · (1 − left_j/ended_j)    {#eq:kaplan-meier}

Here ended_i is the number of lots whose i-th call has expired, and left_i is how many of them left at it. A lot that is still held counts at every call it has completed. This is the **Kaplan–Meier estimator**, after [the paper](#ref:kaplan-meier-1958) that introduced it.[^kaplan-meier]

Suppose the two-year-old account has bought 100 lots. In the first model, 96 of them have completed their first call, and 41 left at it. Of the others, 53 have completed a second call, and 13 left at that one. So S₁ ≈ 1 − 41/96 = 0.57 and S₂ ≈ 0.57 × (1 − 13/53) = 0.43. These are close to the true shares, 0.58 and 0.43, and the median comes out at eight weeks, as it should. The estimator assumes that the lots bought recently behave like the older ones. The mean needs more patience, because it depends on lots that stay for many years.

## Why the wait is so long

A lot can leave only on the day a call expires. Suppose the price rises above the strike in the second week of a call and falls back before the end of the fourth. Then the call expires worthless, and the lot stays. The two terms of [eq:touch-by](#eq:touch-by) show how often this happens, with t set to the four weeks of the call. The first term is the chance that the price is above the strike on the day the call expires, and then the lot leaves. For new lots it is 42%. The second term is the chance that the price reached the strike during the call but is below it again on that day. It is 38%, and these lots stay. So the price reaches the strike of 80 of every 100 new lots during their first call, but only 42 of them leave.

The table shows how much time this costs in the first model. In its first row a lot leaves at the moment the price reaches the strike, so both terms count. The mean is then the average entry depth divided by the drift, as in [eq:first-touch](#eq:first-touch), and the median is the time at which the two terms, averaged over the entry depths, add up to one half. In the other rows only the first term counts, because a lot leaves only if the price is above the strike when a call expires. This is the exit probability, [eq:qx](#eq:qx), and it has to be applied again at every call. So these rows come from the survival curve, computed with [eq:survival-step](#eq:survival-step) for each length of the call.[^call-length]

| A lot can leave | Mean holding time | Median holding time |
|---|---|---|
| at any moment | 0.28 years | 2 trading days |
| every week | 0.61 years | 3 weeks |
| every four weeks | 0.97 years | 8 weeks |
| every quarter | 1.60 years | 26 weeks |

With four-week calls the mean is more than three times as long as it would be if the lot could leave at any moment. The longer the call, the fewer the days on which a lot can leave, and the longer it stays.

Finance knows the same problem from **barrier options**, contracts that end when the price reaches a given level. Many of them check the price only on fixed dates. To price them as if it were checked all the time can give large errors, even when the dates are only a day apart ([Li and Linetsky](#ref:li-linetsky)).

## After the price reaches the strike

Where do the other 0.69 years come from? Follow a new lot from the moment the price first reaches its strike. If the lot could leave at that moment, its wait would be over, after 0.28 years on average. But it has to wait until the call expires. In 53 of 100 cases the price is above the strike on that day, and the lot leaves, about three weeks after the price first reached the strike. In the other 47 the price has fallen back below the strike. These lots go on with a new call, and then another, and it takes them 1.4 years on average from that first visit until they leave. All 100 together wait 0.69 years on average after the first visit.[^first-visit]

So **more than two thirds of the mean holding time come from the call dates**, and less than a third from how deep a lot starts.

## Detour: Wald's identity

> Roll a fair die until it shows a six, and add up all the rolls, the six included. How large is the sum on average? By [eq:wait](#eq:wait) it takes six rolls on average to get a six. One roll brings 3.5 on average. The answer is simply the product: 6 × 3.5 = 21.
>
> This is not obvious, because the rolls themselves decide when we stop. The last one is always a six, and none of the others is. But we can check it by counting. Before the six come five other rolls on average. Each of them shows a number from 1 to 5, which is 3 on average. So the sum is 5 × 3 + 6 = 21.
>
> **Wald's identity** says that this is always so. Let X be the size of one step, N the number of steps until we stop, and S_N the sum of these steps. Then
>
> E[S_N]  =  E[N] · E[X]    {#eq:wald}
>
> All steps must be independent and follow the same distribution, and there are two more conditions. First, the average number of steps must be finite. Second, the decision to stop may depend on the steps already taken, but not on the next ones. Suppose we stop just before the first six. For that we would have to know the next roll, and the identity fails: the sum is 5 × 3 = 15 on average, not 5 × 3.5 = 17.5. [Ross's *Introduction to Probability Models*](#ref:ross-probability-models) covers the identity in the chapter on renewal theory.

## A formula for the wait

The mean holding time can also be calculated without following the lots from call to call. For this we use a trick. On average the random moves of the price cancel, and the drift raises its logarithm by ν a year. So while the lots wait for E[W] years on average, the price climbs by ν·E[W] on average. We turn this round: if we know how far the price has climbed by the day a lot leaves, we know how long the lot has waited.

The climb has two parts. The first is the entry depth, which brings the price to the strike. The second is how far above the strike the price stands on the day the lot leaves. It is called the **overshoot**. To the operator it is lost money, because the shares are sold at the strike, and [the returns section](#sec:returns) counts it as a loss. Here we use it only to measure time:

E[W]  =  ( E[x₀] + E[overshoot] ) / ν  =  (1.55 + 3.79) / 5.5  =  **0.97 years**    {#eq:wald-holding}

This works only for the average over many lots. A single lot's overshoot says nothing about how long that lot has waited. For the average the formula is exact, by Wald's identity, [eq:wald](#eq:wald). One step is one call, which raises the logarithm of the price by ν·τ_c on average, and the number of steps is J, the number of calls until the lot leaves. The average of J is finite, because ν is above zero, and whether a lot leaves depends only on the price up to that day.

The average entry depth is known from [eq:x0-mean](#eq:x0-mean). So the formula is useful if we can find the average overshoot without the survival curve too. That is possible, at least roughly.

When the strike is many steps away, the average overshoot is

β · σ·√τ_c ,   β = −ζ(1/2)/√(2π) ≈ 0.5826    {#eq:siegmund}

a classical correction. What β measures is an **expected overshoot** — the renewal-theory name, in which *over* means *past* rather than *above*: how far beyond a level a walk typically stands the first time it counts, in units of one period's step. Nothing has moved the strike. What the grid changes is where the lot is standing when the strike finally counts, on average 0.58 steps past it — so the distance a lot has to cover is its own depth plus that excess.

Shifting a continuously watched barrier to price something watched only on a schedule is [Broadie, Glasserman & Kou](#ref:broadie-glasserman-kou-1997)'s technique, whose discretely monitored knock-out option is a wheel lot with the call strike as the barrier. [Siegmund](#ref:siegmund-1979) supplied the diffusion approximation this section uses below, and [Chang & Peres](#ref:chang-peres-1997) the expansion its digits and its limitations come from.

> **Detour: where 0.5826 came from, and what it was for.** Nobody knew it measured an overshoot when the number was first computed, which is the more interesting half of its history. It appears in [Chernoff (1965)](#ref:chernoff-1965), where the problem is not a barrier at all but when to stop a sequential experiment that can only be inspected at fixed times, and where it arrives as a definite integral — one that Gordon Latta recognised as −ζ(1/2)/√(2π). That it *measures an overshoot* was found independently: [Siegmund](#ref:siegmund-1979) computed the same 0.583 as a random walk's expected overshoot without knowing Chernoff's number; he later noticed the two were one constant, and his student [Hogan](#ref:hogan-1986) proved it, twenty-one years after Chernoff. A reader who opens Chernoff will find −0.5824 printed beside the integral; evaluating the integral gives −0.5826, so that is a slip in his arithmetic and not a second constant.

One caveat about β, and it cuts against the operator rather than for them. 0.5826 is a limit rather than a fixed feature of the problem: it is what the overshoot settles down to when the barrier is many steps away, so that the walk only reaches it after a long run and no longer arrives from any particular place. A lot is not in that regime. Measured in the unit that governs it — one period's step, σ·√τ_c — a fresh lot sits a distance b from its barrier of

b  =  E[x₀] / (σ·√τ_c)  =  **0.28** of one period's step

below its own call strike. A single step is several times that whole distance, so a lot usually clears the strike on its first or second one, straight from where it started, and the overshoot is set by the size of one step rather than by the limit β describes. At such short range it is larger.

β stays in the argument as a bound rather than as the answer: it fixes what the tax would be if this strategy operated where the textbook does, and the distance between that and what the tax actually is turns out to be the more interesting quantity. It earns its keep later, at [the closed form](#eq:holding-siegmund), where β and the opposite extreme bracket the exact answer from both sides — which is what makes that answer evidence rather than merely output.

Run that backwards from the exact 0.97 years of [eq:holding](#eq:holding), and the overshoot the model is really paying is **0.682** of one period's step, not β's 0.583. Nor does that rest on the identity alone: the same overshoot read straight off the mass that leaves — the mean depth a lot actually stands at when its call is finally assigned — comes to the same **0.682** steps, owing nothing to Wald or to E[W]. In depth terms it is the **call-grid tax**, 0.682 × 0.20 × √(1/13) = **0.038** — which is **2.4 times the typical entry depth of 0.0155**. Read off β alone it would have been 2.1, and β understates the very thing it is there to measure.

The ratio is worth a second look, because it is the one quantity here that does not depend on how the clocks are set in absolute terms. Both the tax and the entry depth scale with volatility and with the square root of a period, so their ratio is governed by n = τ_c/τ_p — roughly √n. Selling calls on a slower clock than the puts is what creates the tax, and running both clocks faster or slower does not make it go away: as long as calls run longer than puts, the grid costs more than the entry. b moves the same way, as 1/√n, so the faster the calls outrun the puts the further inside β's limit the strategy operates: the lever that makes the tax matter is the one that makes the textbook constant least appropriate for measuring it.

Siegmund's correction also gives a usable closed form, and it is [eq:wald-holding](#eq:wald-holding) with a single substitution. Wald gives the mean exactly, but only in terms of an overshoot the model has to compute; put β's far-barrier limit in its place — the entry depth as a hole of size E[x₀], deepened by the grid tax, divided by the rate at which drift works it off — and it becomes something evaluable by hand:

E[W]  ≈  ( E[x₀] + β·σ·√τ_c ) / ν  =  (0.0155 + 0.0323) / 0.055  =  **0.87 years**    {#eq:holding-siegmund}

which lands 10% below the exact 0.97 and is the right formula to reason with. (It takes β bare; the far-barrier bound below adds the drift correction θ/4 and reads 0.89, so the two differ by about two hundredths of a step.) Every term is legible: the hole, the grid tax, and the drift that has to fill it. It also makes plain why the answer is so large. The numerator is dominated by a term that has nothing to do with how deep the assignment was; and the denominator is a small difference of larger quantities, ν = μ − δ − σ²/2 = 0.10 − 0.025 − 0.02 = **0.055**, so a modest move in any of the three carries the holding time a long way. At the twentieth century's μ ≈ 13% the mean is **0.64 years**.

The way to close the 10% is not a better approximation but a bracket around the exact answer. Everything in [eq:holding-siegmund](#eq:holding-siegmund) is exact except the overshoot — Wald gives the mean, E[x₀] is known, ν is a parameter — and the overshoot depends on exactly one thing: b, the distance from the barrier in steps that [the caveat above](#eq:siegmund) already put at 0.28. That function has no closed form at a general b, but it is known at both ends of the range, and a lot's b lies between them. So the overshoot lies between the two end values, and so does E[W]. The result is a bound rather than an estimate — and it is the only check on the exact 0.97 that does not run back through the same grid that produced it.

The two ends are one dial at its extremes. **Far** is b → ∞: the barrier is many steps off, the walk reaches it only after a long run, and the excess has settled to β, corrected for the drift accumulated over one period — β + θ/4 = **0.602**, with θ = ν·√τ_c/σ = **0.076** being a period's drift in step units, so the correction is about two hundredths. **Near** is b → 0: the walk starts *on* the barrier, so the first step alone carries it past and the excess is a whole step's worth, nothing having been spent getting there. That is the mean first ladder height — how far a walk beginning on a level stands beyond it the first time it is across — and it comes to e^(βθ)/√2 = **0.739**, or 1/√2 with no drift. Both are [Chang & Peres](#ref:chang-peres-1997)'s.

A lot sits at b = **0.279**, much nearer the close end. The overshoot falls as b rises, so a lot's value has to lie between the two, and it does: **0.682**, closer to 0.739 than to 0.602, as 0.279 steps would lead you to expect. Putting the two constants through [eq:wald-holding](#eq:wald-holding) brackets the holding time itself — **0.89 years** at the far end, **1.03** at the near — with the exact 0.97 inside. A reader who wants one number should use the closed form and expect it to run light; a reader who wants to know how light has both bounds.

Under the market's pricing drift the same three terms give ν = 5% − 2.5% − 2% = **0.5%** — one substitution, r for μ — and the same computation gives **E[W] ≈ 9 years**, more than nine times the real-world figure from a drift eleven times smaller. Option prices therefore behave as if lots of this stock, once acquired, were effectively permanent. That is a statement about the drift replication forces, not a forecast that they will be: it is the same distinction [the entry section](#sec:entry) draws, met again on the other side of a holding time. Like everything in the next subsection, the 9 years is a one-σ figure: the moving volatility's holding times are measured at the real-world drift, the one a lot is actually held under. (Round figures are the right ones here: with a drift that small the mean is carried by the far tail, and the third significant digit is a property of the numerics rather than of the strategy.)

Two things are worth carrying out of this subsection. The 0.97 is not merely computed but bounded — 0.89 and 1.03, from opposite ends of a dial that never touches the grid — which is why the exact figure can be quoted without hedging about resolution. And what that figure is most sensitive to is ν: three terms of ordinary size differencing to something small, with the holding time inversely proportional to whatever is left. The pricing drift has just shown what a single substitution in that denominator does.

<a id="para:holding-moving-volatility"></a>
**When the volatility moves.** Under [the fitted process](#para:volatility-that-moves) a lot's holding time does not change — a mean of 0.97 years and a median of eight weeks, as at one σ — and the bracketed numbers above are its readings wherever they differ from one σ's. That is not because nothing moved. Wald's identity survives a volatility that moves, with one term added ([Asmussen](#ref:asmussen-2003)):

E[x₀] + E[overshoot]  =  ν·E[W]  +  ψ(state at assignment)  −  E[ψ(state at exit)]

where ψ of a volatility state is how far the price's drift, starting from it, runs ahead of its long-run average ν before the volatility settles back — negative in a turbulent state, where the drag σ²/2 is larger. Three things move, and they cancel. A lot is assigned deeper, 1.67% against 1.55%, since a large fall now and then carries the price well past the strike in one step. The overshoot is smaller, 0.62 of a step against 0.68: most periods run calmer than σ, and a calm period carries a lot less far past its strike. And the state term adds what the drag costs: lots are assigned in turbulent spells — the volatility at assignment averages 19%, against 16% over the long run — and leave in calm ones, at 15%, since the rise that takes a lot out is also what calms the volatility. The hole comes to 1.67 + 3.45 = 5.12 points against 1.55 + 3.79 = 5.33, and the state term adds 0.21: 5.33 points to climb at the same drift, against 5.33.

Conservative lots are where the mean moves, from 0.93 years to 0.98. Their puts are struck further out, so at one σ they are assigned shallower than Standard's, 1.31% against 1.55%. Under the fitted process the further strike is reached even more often in turbulent spells — the volatility at assignment averages 21% — where a week's move is large enough to carry the price well past either strike, and the two regimes land almost equally deep ([the gap at assignment](#para:gap-at-assignment)). So a Conservative lot's entry deepens by 0.30 points, more than twice Standard's 0.13; the overshoot gives back 0.26 and the state term adds 0.24: 5.41 points to climb against 5.13, six percent more.

<a id="para:holding-temporary"></a>
**When part of a move comes back.** Under [the temporary parts](#para:price-partly-comes-back) the median stays at eight weeks, and a lot's chance of leaving at its first call barely moves, 44% against 42%: the week's fall that assigns a lot is mostly permanent. What thins is the tail. The mean falls by about a fifth, from 0.97 years to 0.77, and one lot in thirty-two is still held at five years rather than one in twenty-five. Wald's identity says where the difference comes from, written for depth against the permanent price, y = x + u, with u = u_f + u_s the two temporary parts together: y takes independent steps at the permanent drift ν_P = m − σ_P²/2, so

E[x₀] + E[overshoot] + E[u at assignment] − E[u at exit]  =  ν_P·E[W]

The hole is about what it was at one σ, 1.52 + 3.68 = 5.20 points against 5.33. Two things shorten the climb out of it. The temporary parts pay for 0.65 points of it: a lot arrives with them 0.34% below zero, which comes back on its own, and it leaves with them 0.31% above zero, because the rise that takes a lot out is partly a temporary one, which lets it go before the permanent price has climbed the whole way. And the permanent price climbs faster, ν_P = 5.9% a year against 5.5%, since only σ_P² holds it back over years: 4.55 points at 5.9% a year is 0.77 years. The lots still held after years are the ones whose falls were permanent, and there are fewer of them.

## When lots never leave

<a id="para:when-lots-never-leave"></a>
Everything above assumed ν > 0, and that assumption was doing more work than it looks. A favourable drift pulls the depth walk toward zero, so every lot leaves eventually and the only question is when. Reverse it — ν ≤ 0, which arrives through σ rather than through anything the operator chooses, since ν = m − σ²/2 — and the walk is pushed away from its own exit. Lots still leave, by luck rather than by drift, but some wander deeper and never return. Every figure in this subsection holds σ at one value: the moving volatility is built only at the running example, where ν is positive.

The size of that group is classical, and the shape of the answer follows from a single observation. Write p(h) for the chance that a walk drifting away from a barrier at distance h ever reaches it anyway. To cover 2h it must first cover h, and from there it faces the same problem over again from the same distance — so p(2h) = p(h)², and a function turning addition of distance into multiplication of probability is an exponential. Only the rate in the exponent is left, and one more observation fixes it. Whether the walk ever gets there depends on nothing except where it stands now, so that chance cannot drift up or down on its own as the walk moves: averaging p across one short step must give back the value it started from. Take the step to be Gaussian, mean |ν|·dt away from the barrier and variance σ²·dt, and write p(h) = e^{−c·h}. Then p(h) = E[p(h + step)] reduces to E[e^{−c·step}] = 1, and for a Gaussian that expectation is exp(−c·|ν|·dt + c²σ²·dt/2). Drift and variance pull opposite ways in that exponent and cancel at exactly one rate, c = 2|ν|/σ², so p(h) = exp(−2|ν|·h/σ²). Here h is the hole from before, x₀ deepened by the same grid tax, so averaging over the entry law and taking the complement gives

P( J = ∞ )  =  1 − E[ exp( −2|ν|·(x₀ + β·σ·√τ_c) / σ² ) ]    {#eq:trapped}

At σ = 50%, with μ and δ unchanged, ν = −5.0% and the closed form gives 4.7%. That formula carries β, and here the direction of β's error is the whole point. β understates the overshoot, so h comes out too shallow; a shallower hole is easier to escape; and a formula that makes escape too easy reports too few lots trapped. Running the walk itself and counting what never comes back gives **5.1% of every assignment permanently trapped**, against the closed form's 4.7% — **7.8%** low, and low in the direction that flatters the strategy. Not delayed. Trapped, with nothing in the strategy that will ever release them. The rest of the inventory recycles around them while the trapped stratum grows at λ × 5.1% ≈ **0.53 lots a year**, without bound.

Selling puts more often makes the per-assignment fraction *smaller*, because a shorter put period means shallower entries and a shallower hole is easier to escape — but it multiplies the arrivals. Against a monthly put clock the trapped share falls from **6.4%** to 5.1% while the arrival rate quadruples, and the stratum grows three times faster: 0.53 lots a year against **0.17**. The arithmetic favours the arrivals.

The closed form remains the one to reason with, because it shows that only two things govern the answer — the depth a lot enters at, and the tax sitting on top of it. But that 7.8% is a shortfall of the figure, not eight points of it, and it is not the worst case. The formula is worst precisely where an operator would go to escape the problem.

Push the strike far enough out that assignment lands at no depth at all — b → 0, the safe end of the dial — and nothing is left for the entry depth to contribute, so the whole trapped fraction is the grid. There [eq:trapped](#eq:trapped) reads **3.2%** where the truth is **3.9%**, short by nearly a fifth. That truth is one of the few numbers in this article known exactly rather than computed. Measure a lot's recovery in units of one period's step and its depth follows a Gaussian random walk with drift −θ per step, θ = |ν|·√τ_c/σ = **0.028** here; a lot escapes exactly when that walk's all-time maximum reaches b, so at b = 0 the trapped fraction is the chance that maximum is zero — which [Janssen & van Leeuwaarden](#ref:janssen-vanleeuwaarden-2007) give in closed form:

P(M = 0)  =  √2·θ · exp{ (θ/√(2π)) · Σ_r ζ(1/2 − r)·(−θ²/2)^r / (r!·(2r+1)) }    {#eq:trapped-zero}

The walk above is checked against it. And the shortfall at that end is not an accident of these parameters: the ratio of the two is √2·β = **0.824**, with nothing left in it to vary. [eq:trapped](#eq:trapped) is 17.6% low there whatever the stock, the cadence or the drift — β's fingerprint again, in the one place an operator is most likely to look for shelter.

This is the first appearance of something the model will keep saying in different ways: the wheel does not fail by losing money on trades. It fails by accumulating positions that never resolve. [The stability section](#sec:stability) makes the boundary precise.

## What this section changed

<a id="para:holding-naive-against-mean"></a>
Repeating a fresh lot's 42% odds period after period would have said 2.4 periods — under ten weeks. The correct answer is a median of eight weeks and a mean of a year, and the gap between them is not a technicality: capital is committed for the *mean*, not the median. Every lot that leaves quickly frees its capital quickly; the operator's balance sheet is dominated by the ones that don't.

Those two facts are worse together than apart. The mean is the number that commits the capital, and it is the one a book cannot show its owner until the lots carrying it have closed — which is to say, not while the decision is still live. A volatility that moves leaves both where they are for Standard lots, by [three changes that cancel](#para:holding-moving-volatility), and lengthens a Conservative lot's mean by six percent. A price that partly comes back [shortens the mean by about a fifth](#para:holding-temporary) and leaves the median where it was.

Turning "a mean holding time of 0.97 years" into "how much stock am I holding and what does it cost me" takes one more step, and it is a famous one. That is [the inventory section](#sec:inventory).

[^first-touch]: [The first-passage script](#repro:holding-touch) computes these figures, for the running example or for any other distance. It checks the two chances after four weeks by simulation.

[^survival]: [The holding-time script](#repro:holding-time) computes the curve on a grid of depths. A grid keeps lots slightly too long, because it cannot place the strike exactly, so the long-run figures are computed on two grids and extrapolated. [The verification section](#sec:verification) compares them with a simulation that uses no grid.

[^kaplan-meier]: [The account-record script](#repro:holding-record) computes these figures for an account of any age. It simulates such an account as well, applies the estimator to what the operator would see, and compares the result with the true shares.

[^call-length]: [The call-length script](#repro:holding-calls) computes the table, and checks the means by simulating lots one by one.

[^first-visit]: [The first-visit script](#repro:holding-visit) computes the 0.69 years from the holding time and the first-passage time, and simulates how the lots divide.
