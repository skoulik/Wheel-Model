# The Finite Account: Capacity and Survival {#sec:constrained}

Every result so far belongs to an operator with unlimited money. [The strategy section](#sec:strategy)'s step 1 sells a put every cadence period *regardless* of how much inventory is already held, and that "regardless" has been doing quiet work ever since: it is what makes arrivals independent of the system's state, which is what makes Little's law apply in the direction it was applied, which is what produced ten lots and 0.97 years and every figure downstream of them.

Real accounts have a balance. Eventually one of two things happens — the operator cannot pay for the next assignment, or the broker will not lend them the difference — and the put does not get sold. This section is about that operator.

The change is not a refinement. An unconstrained wheel is a system in which every arrival is served immediately and forever, no matter how many are already inside; a constrained one refuses arrivals when it is full. The first is the classical infinite-server queue that Part II has been describing. The second is a **loss system**, and its arrival rate is no longer something the operator sets. It is something the account's capital decides.

**Everything before this section is the case A = ∞, and this section recovers it exactly.** With unlimited equity, capacity is unlimited, no put is ever refused, nothing is ever borrowed, and every formula in Parts I and II stands unaltered. It is the property against which the whole of what follows is checked, and the code's defaults are the unconstrained operator precisely so that the equality has to hold rather than be claimed.

## Detour: margin, and what a margin call is

> A broker will lend against shares held in an account. How much depends on the account type, and the rule is written as a fraction: the operator must keep their own money in the account equal to at least **γ_s** of what the shares are worth at market. Shares paid for in full are γ_s = 1 — every dollar is the operator's. A standard margin account is γ_s = 0.50, a portfolio-margin account 0.25, and the most aggressive arrangements available go to about 0.15.
>
> <a id="para:margin-call-permission"></a>
> The fraction is not a loan the operator draws down deliberately. It is a *permission*, continuously re-evaluated against the market price. Buy ten share prices' worth of stock with five share prices of your own money at γ_s = 0.25 and the broker is content: the debit is five, your equity is five, and the requirement is 2.5. Now let the price fall by a third. The position is worth 6.67, the debit is still five — it does not move when the price does — so your equity is 1.67 against a requirement of exactly 1.67, and the broker sells the entire book at whatever the market pays that morning. That is a **margin call**, or more precisely a forced liquidation, since at retail scale the call and the sale are often the same event. Note how little of the fall it took: a third, on a position only twice the operator's own money.
>
> Two features of this matter for everything below. It is *not* a loss the operator chooses to realize: the position is closed by someone else, at the worst possible moment, and a subsequent recovery is of no use because the shares are gone. And it depends on the price path rather than the price at any horizon — the account is destroyed by the *lowest* point the market visits, not by where it ends up. That is what makes survival a first-passage problem, of exactly the kind [the holding-time section](#sec:holding) already met from the other side.

## Three numbers

The finite account adds three parameters to the model, and no more.

**γ_s, the equity fraction.** A property of the account type rather than a dial the operator turns: a fact about their broker and their paperwork.

**A, the account's equity**, measured — like everything else in this article — in share prices. A = 8.23 means the operator's own money would buy eight lots outright at today's price. The unconstrained model is A = ∞.

**ε, the survival tolerance.** The probability of being sold out that the operator is willing to live with. The examples use ε = 10%, and one property of it has to be flagged immediately because it recurs: **it is a statement about unbounded time.** A 10% eventual risk is not a 10% risk over any particular decade, and every probability derived from it below carries a horizon.

Margin posted as a fraction of equity is the **utilization** u, and posting γ_s per unit of exposure means u of equity carries

L  =  u / γ_s    {#eq:leverage}

of stock. The broker's own ceiling is u = 1, which is L = 1/γ_s: four times equity at portfolio margin, twice under Reg T, and no leverage at all for shares paid in full. The operator's **stopping rule** u\* is where they choose to stop selling new puts, and it need not be — and, it will turn out, should emphatically not be — the broker's.

One clarification before the machinery, since [the returns section](#sec:returns) has already made the argument and it should not be made twice. The quantity γ_s governs is **equity required**, which is not Track B and does not replace it. Track B remains exposure — what the position is worth at market, independent of how it was paid for — and it stays the denominator of every return there. What the finite account adds is a second ledger line beside the three tracks, and what that line determines is not return but **capacity**: how much of the strategy a given balance can run, and how far the price can fall before someone else closes it.

## The barrier

A book carried on borrowed money has a price below which it is sold out, and the price is arithmetic. A position worth M carried on equity A = M/L is financed by a debit D = M·(1 − 1/L), and the debit does not move when the price does. After the price multiplies by f, the broker compares f·M − D against γ_s·f·M and calls when

f\*  =  ( 1 − 1/L ) / ( 1 − γ_s )    {#eq:barrier}

Both boundary cases come out of the formula unaided. f\* ≤ 0 is an unlevered book: it owes nothing, and there is no price at which it is called. f\* ≥ 1 is a position in violation on the day it is opened, and it happens exactly at L ≥ 1/γ_s — the broker's own ceiling, recovered from the barrier rather than assumed alongside it.

The account survives if the price never touches f\* times where it started. Since ln(S_t/S₀) = ν·t + σ·W_t, this is first passage of a drifting random walk to a level a = −ln f\* below its start. Over a horizon H the reflection principle gives

P( sold out by H )  =  N( (−a − ν·H)/(σ·√H) )  +  e^(−2ν·a/σ²) · N( (−a + ν·H)/(σ·√H) )    {#eq:first-passage}

whose first term counts the paths that finish below the barrier and whose second counts those that touched it and came back. Let H grow and the first term dies while the second collapses onto a strikingly simple limit:

P( sold out, ever )  =  e^(−θ·a)  =  f\*^θ,    θ = 2ν/σ²    {#eq:survive}

**That θ is not a new constant, and the coincidence is worth stopping on.** It is the tail exponent of the depth census — the same 2ν/σ² that [the stability section](#sec:stability) uses to decide whether the capital tied up in standing inventory converges. One constant, read twice: once as the rate at which the deep strata of the warehouse thin out, and once as the rate at which a levered account's chance of destruction falls with the distance to its barrier. They are the same number because they are the same object, the exponential martingale of one drifting walk, read in two directions. The parameter that says whether expected capital is finite also says whether the account holding it survives, and an operator who has computed one has computed the other.

When the volatility moves, the exponent carries over and little else does. For a barrier far below, [Asmussen](#ref:asmussen-2003)'s theorem XIII.8.3 gives P(sold out, ever) ≈ C·h·e^(−θ_v·a), with [the stability section's θ_v](#para:theta-moving-volatility) in place of θ — 2.08 at the running example against 2.75, so the chance of being sold out falls more slowly with the distance to the barrier. The factor h is set by the volatility on the day the book is levered, and it moves by less than a tenth either way: over the fitted process's states it runs from 0.94 of its average at the 5th percentile to 1.10 at the 95th, the volatility having largely forgotten where it started by the time a distant barrier comes into reach. C turns on how far past the barrier the price lands when it gets there — at one σ the path is continuous and C = 1 — and has no simple form ([Asmussen](#ref:asmussen-2003), p. 379); nor has [eq:first-passage](#eq:first-passage) a counterpart at finite horizons. The closed-form figures below therefore stay at one σ, and the simulated ones are set beside the fitted process's where the section measures what an operating account faces.

Inverting [eq:survive](#eq:survive) through [eq:barrier](#eq:barrier) at f\* = ε^(1/θ) gives the leverage a tolerance permits:

L_max  =  1 / ( 1 − (1 − γ_s) · ε^(1/θ) )    {#eq:lmax}

## How little leverage survives

At the running example, where θ = 2.75:

| γ_s | broker's ceiling | L_max at ε = 1% | L_max at ε = 10% | usable share of the permission |
|---|---|---|---|---|
| 1.00 (fully paid) | 1.00 | 1.0000 | 1.0000 | 100% |
| 0.50 (Reg T) | 2.00 | 1.1034 | 1.2762 | 64% |
| 0.25 (portfolio margin) | 4.00 | 1.1635 | 1.4807 | 37% |
| 0.15 (most aggressive) | 6.67 | 1.1894 | 1.5821 | 24% |

**Survivable leverage lands between 1.3 and 1.6 times total, not 1.3 to 1.6 times whatever the broker allows.** It moves far less than the permission does — from Reg T to the most aggressive margin the permission more than triples and the survivable leverage rises by a quarter — so the usable share of that permission *falls* as the broker grows more generous, from all of it at γ_s = 1 to under a quarter at γ_s = 0.15. A portfolio-margin account is offered four times its equity in stock and can survive 1.48 times. The stopping rule that implements the tolerance is u\* = γ_s·L_max = **0.37**: an account that stops selling puts at thirty-seven percent utilization, where the broker would let it run to a hundred.

The reason the permitted number is so much larger is not that brokers are reckless. It is that the barrier at L_max = 1.4807 is a long way down — f\* = 0.433, a **57% drawdown** — and that a tolerance of 10% is a tolerance for being sold out at *some* time, however distant. Spread over the horizons:

    horizon              5 y     10 y     30 y     60 y    100 y    ever
    P(sold out)        1.69%    4.66%    8.87%    9.82%    9.98%     10%

Nearly all of the eventual risk arrives within a career: nine tenths of it inside thirty years, and almost none after sixty. The drift that brings lots back carries the price away from the barrier too, so an account that has not met it within a few decades has usually left it far behind. An operator who reasons over thirty years rather than over eternity therefore gains little — the same 10% risk taken over thirty years permits 1.51 times rather than 1.48. What the unbounded reading buys is a number that needs no horizon convention, and the rest of this section shows why that matters: the natural horizons here are emergent, not chosen.

## Capacity, and Little's law backwards

Equity A carrying leverage L_max buys room for

I_max  =  L_max · A    {#eq:capacity}

lots. A put whose assignment would breach that is not sold. And now Little's law, which [the inventory section](#sec:inventory) used to turn a known arrival rate into an inventory, runs the other way. Inventory is no longer an output — it is pinned at capacity by the account's capital. So the arrival rate becomes the output:

λ_eff  =  I_max / E[W]    {#eq:lambda-eff}

Both steps of that inversion have a source. Counting only the puts actually sold comes from [Little](#ref:little-1961)'s own paper, which takes up the case where "arrivals come with rate λ but not all arrivals join the system", states that the law then does not hold as written, and gives two repairs — count only the arrivals that join, or keep the refused ones and give them zero waiting time. The first of those is [eq:lambda-eff](#eq:lambda-eff). And running the law *backwards* — from an inventory to an arrival rate, rather than the usual direction — is the step that is not automatic. [Glynn and Whitt](#ref:glynn-whitt-1989-extensions) proved what it costs: from the time averages alone one gets an inequality rather than an equation, and equality needs an extra condition, the simplest being that the system empties infinitely often. A wheel does — on one name the book is empty about a tenth of the time — so the inversion holds here.

Neither of those underwrites the modelling assumption the equation actually rests on, which is that mean holding time survives the blocking unchanged. That is measured further down.

That inversion is the most useful thing in this section, and it is worth stating without the algebra around it. **The binding resource is capital, and the thing that consumes capital is holding time.** An account cannot sell more puts than its capital will let it hold assignments for, and how long it holds them is [the holding-time section](#sec:holding)'s 0.97 years. That figure has until now been the article's most *surprising* number; here it becomes its most load-bearing one. Halve the holding time and the same account runs twice the strategy.

Income follows, since every flow scales with the arrival rate:

income  ∝  L_max(γ_s, ε) · A / E[W]    {#eq:income-capacity}

It is worth writing down the version of that statement one reaches by mistake, because it is the natural one and it is badly wrong. Read capacity off the *broker's* ceiling instead of the survivable one and it becomes income ∝ A/(γ_s·E[W]) — which says a portfolio-margin account earns four times a cash account's income on the same equity, and an aggressive-margin account six and a half times. The overstatement is the ratio 1/(γ_s·L_max): **1.6× at γ_s = 0.50, 2.7× at 0.25, 4.2× at 0.15.** Correctly risked, a portfolio-margin account earns **48% more** than a cash account on the same equity, not four times as much. The broker's fraction is a secondary parameter dressed as a decisive one.

### The approximation this rests on

The constrained steady state is taken to be the unconstrained one **thinned uniformly** — every flow and every stock scaled by λ_eff/λ, with the shape of the depth census unchanged. That is an assumption, and it is the assumption a whole section of results rests on, so it was measured rather than argued. Simulating a blocked account against an unconstrained control on the same price paths over sixty years — an account of 8.23 share prices, run unlevered so that it refuses puts but can never be sold out, since a path sold out would leave one side of the comparison and not the other:

    quantity                     constrained   thinned prediction    error
    puts sold                          0.512                0.512    +0.0%
    mean inventory, lots               4.695                4.592    +2.3%
    income per year                    0.373                0.370    +0.8%
    implied E[W]                       0.882                0.863    +2.3%

About two percent on everything count-like. Thinning is a good approximation for the capacity and income figures below. Where it bends is composition, not count — a subject this section returns to once the machinery it depends on is in place.

## A\*, the equity a wheel actually needs

Capacity has to be at least the strategy's own appetite, or the account spends its life refusing trades. The strategy's appetite is the stationary inventory E[I(∞)], so the equity above which the constraint never binds is

A\*  =  E[I(∞)] / L_max    {#eq:astar}

and this is the sharpest single result of the reframe:

| γ_s | equity the broker's ceiling implies | A\*, the equity actually needed |
|---|---|---|
| 1.00 | 10.08 | 10.08 |
| 0.50 | 5.04 | 7.90 |
| 0.25 | 2.52 | 6.81 |
| 0.15 | 1.51 | 6.37 |

Read the two columns against each other. A portfolio-margin operator, told they may hold four times their equity, would size the account at 2.52 share prices to run a strategy that demands 10.08 lots. They need **6.81** — a factor of 2.7. At the most aggressive margin available the same gap is **4.2×**, and it widens with every increase in the permission, which is the opposite of what the permission is for.

<a id="para:capacity-from-equity"></a>
And the whole of that permission, correctly risked, buys a **32% discount** on the equity required. Not four times more strategy per dollar; a third less capital. **Capacity comes from equity, and leverage buys only a third of it.** Close to seven share prices of the operator's own money, to run one weekly put on one name.

### Below A\*, and how slowly it bites

An account smaller than A\* does not fail. It runs a fraction of the strategy, and the fraction is exact: throughput retention is **A/A\***, and the realized leverage of such an account is exactly L_max. Both are identities rather than fits — the account fills to capacity and stays there, so its inventory *is* I_max and its arrival rate *is* [eq:lambda-eff](#eq:lambda-eff).

The interesting part is how long the account takes to notice. **T_sat**, the time until expected inventory reaches capacity, replaces the unconstrained model's arbitrary "90% of the asymptote" convention with a real threshold — the date the account starts refusing puts:

    equity A            1.00    3.00    5.00    5.50    6.74    6.81    8.23
    capacity, lots      1.48    4.44    7.40    8.14    9.98   10.08   12.19
    throughput         14.7%   44.1%   73.5%   80.8%   99.0%    100%    100%
    T_sat, years         0.2     1.8     7.5    10.9      57   never   never

Two things in that table, pointing opposite ways.

**The good news is real but it is a trade, not an escape.** [The inventory section](#para:inventory-approach-years) reported that the unconstrained book takes nineteen years to reach nine tenths of its equilibrium. A constrained account reaches its own equilibrium sooner, because a capacity ceiling truncates exactly the slow deep tail that makes the approach take decades — 7.5 years at A = 5, under two at A = 3. But it reaches it in proportion to how little of the strategy it is running. An operator who wants to be at equilibrium in two years gets there by running under half of the wheel. An operator running all of it inherits the nineteen years unchanged, and one running 99% of it waits fifty-seven.

**The bad news is in the last column, and the table cannot show it.** An account at the model's own thirty-year capital — 8.23 share prices, which is what [the returns section](#para:capital-market-value) reports the strategy as consuming — sits above A\*. Its capacity at the survivable rule is 12.19 lots against a stationary book of 10.08, so by the model's arithmetic it never fills and never refuses a put. Simulated, it refuses one on **98.5% of paths**, half of them within 5.6 years, and once it has started refusing it sells only two puts in three. The arithmetic is of averages, and a single name's book is not its average: every lot rides the same price, so the book piles up as the price falls and empties as it recovers ([the inventory section](#sec:inventory) has the mechanism), and a ceiling a fifth above the mean is met at the first deep fall. A\* is the equity at which the *average* book fits. The book an operator actually holds needs more.

### And every number above is a number about one stock

A\* = E[I(∞)]/L_max inherits everything E[I(∞)] is sensitive to, which is a great deal. Sweeping the parameters one at a time, each cell re-solving the whole walk:

    sigma            15%      20%      25%      30%      38.7%
    E[W], years     0.64     0.97     1.51     2.62   infinite
    A*              3.31     6.81    13.41    26.58   infinite

    mu                4%       7%      10%      13%
    A*              none    19.23     6.81     3.74

The two failing cells fail in different ways. At σ = 38.7% the drift ν is exactly zero — this is [the stability section](#sec:stability)'s first boundary, σ = √(2(μ−δ)), arrived at from the capital side — so holding time is infinite and no finite equity suffices. At μ = 4% the drift has gone negative and there is no A\* at all: a fixed fraction of every year's assignments never returns, so the account does not need more equity, it needs a different stock. The other end of the μ row is the twentieth century's μ ≈ 13%, at which the same wheel needs little more than half the equity.

The dials an operator *chooses* behave: A\* moves exactly as 1/T along the cadence, nearly proportionally with p\*, sub-linearly in the call length. The two parameters an operator only *estimates* do not. The elasticity of A\* to volatility at the running example is **2.8** — a 1% relative error in the volatility estimate is a 2.8% error in the equity required — and it *rises* as volatility does, averaging 3.0 over the move from 20% to 25% and growing without bound as the stability boundary is approached. Two stocks a practitioner would describe identically, "a quality name around 20 vol", differ by **2×** in the capital their wheels need if one of them is actually at 25.

The effect compounds, because both terms of A\* move the same way: survivable leverage collapses toward 1 exactly where inventory demand explodes. **The 32% equity discount that the broker's permission buys is 50% at σ = 15% and 14% at σ = 25%.** Leverage helps least precisely where capital is scarcest.

And the operational consequence, which is the one to carry: an account sized correctly for the running example — A = 6.81 — and run on a σ = 25% stock retains **51% throughput and saturates in 6.0 years**. Sizing for the wrong stock does not produce an error of a few percent. It produces an operator running half the strategy they think they are running, and it takes them six years to find out.

**So A\* must be read as a function of the stock and never as a number.** It is not a constant of the strategy; it is the strategy's most parameter-sensitive output.

## What the operator does with the cash

Nothing so far has said what happens to the income. It turns out to matter more than γ_s and more than the broker — and it is the one lever on this list that the operator fully controls.

Liquidation is a statement about the ratio of debit to market value, R = D/M. With inventory pinned at capacity, M moves only with the price, so ln M has drift ν. The debit compounds at the borrowing rate r_b and is fed by whatever cash is taken out beyond what the strategy brings in, so dD/dt = r_b·D + draw − income and

g  =  r_b + ( draw − income ) / D    {#eq:debit-growth}

Then ln R is a Brownian motion with drift g − ν, started at ln(1 − 1/L) and absorbed at ln(1 − γ_s) — the same barrier, the same distance, the same reflection formula. **A cash policy enters survival in exactly one way, by displacing the drift.** Only the exponent moves:

θ_eff  =  2 ( ν − g ) / σ²    {#eq:theta-eff}

Every survival result above reads ν − g where it read ν, and that is the whole change.

This immediately exposes something that was hidden in plain sight: **the static barrier of [eq:barrier](#eq:barrier) is a policy, not the absence of one.** g = 0 holds exactly when draw = income − r_b·D — the operator who *services the interest and withdraws the rest*. That is a perfectly sensible way to run an account, and every figure above is its figures. The other policies are a different matter, and the static barrier cannot tell them apart.

Simulating four cash policies on the same account, the same paths and the same stopping rule, over the thirty years after the account first refuses a put:

| what is done with the income | liquidated | what the static barrier says |
|---|---|---|
| retain everything | **12.3%** | 6.4% |
| service the interest, withdraw the rest (g = 0) | 14.4% | 5.8% |
| draw only enough to keep the account's size, by the model's reckoning | 20.9% | 6.4% |
| withdraw the income, let the interest accrue | **31.1%** | 5.9% |

**The cash policy moves survival by a factor of two and a half. The barrier formula does not see it at all** — it reads between 5.8% and 6.4% for all four. Even full retention is twice as risky as the closed form says; withdrawing the income is more than twice as risky as servicing it.

Retained income repays the debit, and on most surviving paths repays all of it: of the accounts that owed something when they first filled, nearly three in four of those still running at the sixtieth year owe nothing, and across them the debit falls from 29% of the book's value to 8%. The account de-levers itself. Withdrawn income leaves the interest compounding at r_b = 5% against a price whose median grows at ν = 5.5% — a race the borrower wins narrowly on the median path and loses on any path that falls for long, with no dividend left in the account to close the gap.

One qualification, because it withdraws an appealing piece of arithmetic. The closed form says the withdraw-everything policy pins g = r_b = 5% exactly, just inside ν = 5.5%, so the third stability boundary below is barely cleared. Simulated, the realized g under that policy is **about +0.9%, not 5%** — withdrawing the income shrinks the account faster than the interest compounds the debit, and the linearization behind [eq:debit-growth](#eq:debit-growth) is exact only where the drain is proportional to the debit. Read as ν > g, the boundary is then far from crossed, and yet this is the policy liquidated most often. What the comparison leaves out is the account's size. ν is the rate a book grows at while it keeps its lots, and this one does not keep them: the account shrinks by 5.0% a year against the price, so its book grows by about half a point a year in dollars while the debt grows by 0.9%. **ν > g is the criterion for an account that holds its size**, which is what the static barrier assumes; one that shrinks has a book growing more slowly than the price, and the debt need only outgrow the book. Quote the table as the evidence, and do not quote g = r_b as a measured rate.

What sets the order is the debt's tail, not its average: the accounts that withdraw the income end the run owing less than the retaining ones, 6.7% of the book's value against 8.0%, and are liquidated two and a half times as often. Two things decide it. The first is how often the debt climbs past half the book's value: within thirty years of the first refusal it does on a third of the retaining accounts, about half of the servicing and stationary-draw ones, and two thirds of those withdrawing the income. The second is what happens once it has. A debt that size is half again what the stopping rule allows, so every put is refused and the book is as good as frozen — the static barrier's own assumption — and there ν > g decides after all, with the g the policy produces in that state. The frozen book grows about 5.4% a year, as a book that keeps its lots should. Servicing holds the debit flat, so the ratio of debt to book falls away from the barrier at that full rate; retaining lets the debit grow 3.4% a year, since a frozen deep book's income covers only a third of the interest; the stationary draw, which goes on taking its share of the equity, grows it 4.5% a year and withdrawing the income 4.8%, so under those two the ratio drifts back from the barrier at under a point a year and the price's noise decides the rest. A debt past half the book goes on to the barrier on 30% of the servicing accounts, 36% of the retaining ones, 43% under the stationary draw and 49% when the income is withdrawn.

<a id="para:third-boundary"></a>
**A third stability boundary.** [The stability section](#sec:stability) found two conditions for the wheel to work: lots come back iff ν > 0, and the capital in them comes back iff m > σ². The finite account adds a third in the same currency — the account survives iff **ν > g**, the price's median growth outrunning the debt's — and [the stability section](#sec:stability) is where the three are set beside each other and compared.

It belongs beside the other two rather than above them, for a reason worth naming: it is the only one of the three that does not bind an unlevered account at all. An operator who borrows nothing is exempt. It is also the only one of the three the operator can *move*, since g is a cash policy and the other two are properties of the stock.

### The maximum sustainable draw

[eq:survive](#eq:survive) is one equation in two unknowns. [eq:lmax](#eq:lmax) read it as an equation in L at g = 0; read instead as an equation in g at a given L,

ν − g  =  σ² · ln(ε) / ( 2 · ln f\* )    {#eq:gmax}

both logarithms being negative, so the sustainable growth rate falls as the barrier is approached. Inverting through [eq:debit-growth](#eq:debit-growth) turns it into cash:

draw_max  =  income + ( g_max − r_b ) · D    {#eq:draw}

This is a **constraint, not an optimum.** It does not say what an operator should withdraw; it says what a chosen leverage costs in spendable cash. And what makes it worth reporting is that the answer goes negative, at a leverage well inside anything a broker would query. Wherever the stopping rule binds, the draw as a share of equity depends on the leverage alone — thinning scales the income, the debit and the equity together — so one ladder serves every account small enough to climb it. At γ_s = 0.25:

    leverage L         1.000    1.164    1.481    1.750    2.000    2.500
    barrier f*         0.000    0.187    0.433    0.571    0.667    0.800
    P(sold out, ever)   0.0%     1.0%    10.0%    21.5%    32.8%    54.1%
    draw, % of equity  7.48%    8.33%    8.68%    7.31%    4.15%  -11.38%
    excess RoE        +4.32%   +5.02%   +6.39%   +7.55%   +8.63%  +10.79%

Two readings of the same six columns, and they point in opposite directions. Down the last row, leverage improves the reported return on equity monotonically, from 4.32% to 10.79%. Down the row above it, the cash the operator may actually take out rises by about a point as far as the survivable leverage — each borrowed lot brings in more cash than the interest on what it cost — and then **collapses, and goes negative** a little past twice the equity: a demand for deposits rather than a permission to withdraw. Past the stopping rule, return on paper and cash in hand move opposite ways, and only one of them is spendable.

How far up that ladder an account climbs is set by its size, which the ratchet below returns to: the thirty-year account settles at 1.22, between the second rung and the third, where it may draw 8.53% of its equity a year.

Note also what the draw column does *not* do along the account-size axis: it is a flat 8.68% of equity at every A below A\*. That degeneracy is not a coincidence but a tautology — g_max solves the same equation L_max was solved from, so wherever the stopping rule binds it returns exactly the policy that rule was chosen under, g = 0. There is no slack anywhere the constraint is active. The draw axis is sharp along leverage and empty along size.

**And a warning about the phrase "sustainable", which this section uses in two incompatible ways.** The 7.5–8.7% above holds the *liquidation risk* fixed. It does not hold the *account* fixed: the g = 0 policy keeps the debit constant in dollars, while everything in this article counts an account in share prices, and a dollar-constant account shrinks against a compounding price. Simulated on the thirty-year account, the frontier's own cash policy shrinks its equity against the price by 4.4% a year, and once the account has started refusing puts it sells only **one in four** of them. Staying stationary in the units the model counts costs a draw of r + excess − m = **1.73% of equity per year** — and even that lets the simulated account shrink by 0.8% a year in shares, since it is reckoned on the model's book and the account's own book sits below its ceiling most of the time (below); under it the account sells two puts in three. Two figures, both called sustainable, a factor of five apart, because they hold different things constant. **The article's frontier figures are the arithmetic of an account that stays the same size; an operator who wants to draw 8.7% is choosing a shrinking business.**

## The ratchet: where the closed form breaks

Everything to this point has treated the barrier as static — the book frozen, the price moving. That is the assumption [eq:barrier](#eq:barrier) is built on, and it is time to test it, because a real account does not hold still.

Simulate the same paths twice. Once with the book frozen at the moment the account first saturates — refuses its first put — the price alone moving it; once with the account allowed to go on operating under its stopping rule. The frozen run is [eq:survive](#eq:survive)'s assumption measured rather than computed, and it passes: 6.36% against a closed form's 6.30% at thirty years past saturation, 0.3 standard errors apart, and across a factor of thirty in probability, on this account and on a more heavily levered one, the worst disagreement is 0.9 standard errors. **The closed forms are right about what they describe.**

What they describe is not an operator. The same paths, with the account operating:

    thirty years past saturation      frozen book    operating book
    P(sold out)                            6.36%            20.88%
    standard error                        +-0.20            +-0.33

**A factor of three, at identical leverage on identical prices** — 3.3 against the closed form itself. The mechanism is a ratchet, and it is the cleanest statement in this section of what a static barrier gets wrong.

A frozen book *de-levers as the price rises*. That is the whole of the closed form's comfort: every rally puts distance between the account and its barrier, permanently. An operator on a utilization rule does the opposite. A price rise raises their equity, the rule then permits another put, and they sell it — so the barrier follows the price up. A price fall merely blocks, and the barrier stays where it is. **The barrier ratchets upward and never comes back down.** Measured directly: the drift of ln(M/D), which is precisely what the barrier sees, is **+0.36% ± 0.03 per year** where the closed form assumes ν − g = **+5.50%**. The quantity the formula treats as drifting briskly away from the barrier barely moves away from it at all.

So the untended steady state is the state of maximum fragility, and **the stopping rule is mandatory rather than prudent**: a mechanical put-selling rule with no withdrawals converts the broker's permission into actual leverage without the operator ever deciding to lever anything.

### Where the drift stops, and why it is not the broker's ceiling

The account does not ratchet up forever. In the model's steady state it stops at the strategy's own appetite: the book settles at the stationary inventory however much is permitted, so realized leverage settles at E[I(∞)]/A, against a permitted 4.00 — the draw table's ladder, climbed as far as the account's size allows. The wheel simply has nothing to buy with the rest of the money.

For the thirty-year account that is 1.22, inside its own stopping rule, so by the averages the rule never binds on it. It binds anyway, on 98.5% of paths, for the reason the throughput table could not show: the book that piles up as the price falls reaches the rule at exactly the moments when leverage is dangerous. A smaller account runs out of room even on the averages. One of five share prices, left untended, settles at 2.02, where its excess return on equity reads **higher, 8.70% against 4.32% unlevered**, while the cash it may sustainably withdraw has fallen to **3.9% of equity per year**, from 8.7% at the survivable rule; below 4.6 share prices the account settles where the draw is negative. That pairing is the answer to why the stopping rule is mandatory, and it is not the obvious answer. The drifted account does not look bad on paper — it looks *better*. What it cannot do is pay out what an account showing that return would be expected to. An untended wheel migrates to a state of higher reported return, higher fragility, and less distributable cash, and only one of those three is visible in a performance figure.

### Two smaller corrections, both in the operator's favour

**Realized leverage sits well below the stopping rule.** The prudent account's is **0.88** against a rule of 1.48, because a book refilled one lot a week is under its ceiling most of the time.

**And the fill-up years are years the account cannot be sold out in.** The closed form starts a saturated account; a real one is unlevered for its entire fill-up. From an empty book the prudent account's liquidation probability is **0.9% by ten years, 14.0% by thirty and 36.6% by sixty** — against 20.9% in the thirty years *after* saturation. The favour is smaller than it sounds, because at this account the fill-up is short: half the paths start refusing puts within six years. And note the thirty-year figure against the ε = 10% the stopping rule was solved under. Allowed to keep buying, the account exceeds its own eventual-risk tolerance inside thirty years, which is the ratchet showing up in the one number the operator chose.

### And when the volatility moves

Every one of these survival figures is worse under the fitted process. The simulator, unlike the closed forms, can carry the fitted process. Jumps break the continuous path that the figures above check the barrier along, so for this comparison both processes are checked at every daily close. From an empty book, the thirty-year account is then sold out by thirty years on 16.4% of paths against 13.5% at one σ, and by sixty on 40.3% against 36.1%. Its frozen barrier — the closed form's own assumption — is touched within thirty years of filling on 9.9% of paths against 6.3%. On the levered testbed (A = 5, L = 2) the gap is wider: 57.9% against 52.6% by thirty years. A price that can gap down meets a fixed barrier more often than one that has to travel to it.

## Capacity moves with the price

One mechanism has been implicit throughout and deserves to be stated on its own, because it is short and it overturns an intuition.

Capacity in *lots* is equity over the requirement per lot. With the account holding I lots and a cash balance C — negative when it is a debit — equity marked to market is C + I·S, so

I_max  =  I / γ_s  +  C / ( γ_s · S )    {#eq:capacity-lots}

and the price-dependence runs entirely through the second term. **A net creditor's capacity in lots rises as the price falls**: the same cash buys more of a cheaper stock, and it buys it faster than the held lots lose value. **A net debtor's capacity falls**, and it falls to meet the book — I_max = I exactly when equity reaches γ_s·I·S, which is the maintenance requirement. That is the margin call, seen from the other side: *the margin call is the moment capacity falls to meet the book.*

That mechanism is not peculiar to this strategy, and it shows up on a much larger sample. [Santa-Clara and Saretto](#ref:santa-clara-saretto-2009), replaying option-writing strategies on the S&P 500 under the exchanges' margin rules, find that margin requirements cap how much can be written and force investors out of their positions precisely when they are losing money — the same forced exit at the worst moment, arrived at from market history rather than from a barrier. Their setting is index puts and this one is a wheel on a single name, so none of their magnitudes transfer; what transfers is that the mechanism is real and is the binding one in practice.

The prudent account is on average a net creditor, realized leverage of 0.88 being what that looks like. So for the accounts this section recommends, a falling market makes blocking *less* likely, not more.

## The census the constraint leaves behind

Which settles a question the reframe raised and got backwards.

Blocking does not remove arrivals at random; it removes them when the account is full. The natural guess is that a constrained book is *shallower* than an unconstrained one — blocking bites during drawdowns, so the account misses exactly the lots it would have bought cheapest, which are the ones that would have gone deepest. Measured against a simulated unconstrained control on the same paths — on the unlevered account of the thinning test, for the same reason — that guess is **wrong, and wrong in sign**:

    depth census                      unconstrained    constrained, after the first refusal
    share of lot-time deeper than 35%        0.321                                   0.337
    mean depth                              0.3055                                  0.3184

**A blocked book is 4.2% deeper**, with the deepest bin's share up 1.6 points.

Two reasons the intuition failed, and both are already on the page. Blocking removes the *newest* arrivals — and a new lot is a shallow lot, entering 1.6% below its strike by [the entry section](#para:entry-depth-figures)'s law. Refusing arrivals therefore strips the shallow end of the census, not the deep end. And the drawdown story was backwards too, by the previous subsection: a near-unlevered account's capacity in lots *rises* as the price falls, so blocking is if anything rarer during a drawdown, not more common.

The effect belongs to the years after the account starts refusing, and is smaller averaged over the whole run, fill-up years included: +1.9%. Its direction matters, because it points the wrong way for the operator. The composition error of uniform thinning makes the constrained book slightly deeper — slightly slower, slightly less able to earn on its calls — than the count-based figures above assume.

## What the option market thinks

[The stability section](#sec:stability) ran the two stability boundaries under the market's own pricing drift and found that the option market prices this stock as one whose wheel inventory never clears. The finite account has a matched pair, and it is the free test of whether any of this machinery is right.

Under m = r − δ the tail exponent falls from θ = 2.75 to θ = 0.25. Everything in this section moves with it:

| | real world | the market's prices |
|---|---|---|
| L_max at ε = 10% | 1.4807 | **1.00008** |
| P(sold out) at L = 1.4807 | 10.0% | **81.1%** |
| A\*, equity required | 6.81 | 93.65 |
| E[W] | 0.97 y | 9.01 y |

**The leverage carrying a 10% eventual liquidation risk in the real world carries 81% under the pricing measure, and the measure permits no leverage at all** — L_max is 1.00008, which is a rounding error away from paying for everything in full. The market prices this stock as one whose levered wheel is sold out, beside its verdict that the same stock's inventory never clears. The two statements are the same statement, because they are the same θ — which is [eq:survive](#eq:survive)'s "read twice" arriving as a consistency check rather than as a remark.

None of this section was fitted to that. It is the strongest evidence available that the machinery is doing what it claims.

## What the constraint changes

The finite account changes four things and leaves one alone.

1. **Capacity comes from equity, not from permission.** A\* = E[I(∞)]/L_max is **6.81** share prices at portfolio margin against a broker's ceiling that implies 2.52, and **6.37** against 1.51 at the most aggressive margin available — a factor of 4.2 — while the whole of that permission, correctly risked, buys a **32% discount** on the equity required. And A\* fits only the average book: an account above it by the averages still refuses puts on almost every path.
2. **Survivable leverage moves far less than what the broker allows**, landing at 1.3–1.6× total across every account type, so that the usable share of the permission falls from 100% to 24% as the permission grows.
3. **Little's law runs backwards**, so income is proportional to L_max·A/E[W] and mean holding time becomes the strategy's binding operational quantity.
4. **The account has a failure mode the unlevered wheel does not**, governed by ν > g, and it is the only one of the three stability boundaries the operator can move — by a factor of two and a half, by deciding what to do with the income.

What it leaves alone is the return. Leverage multiplies both the wheel and the buy-and-hold benchmark it is measured against, so [the returns section](#sec:returns)'s verdict survives the reframe untouched. The finite account is not a story about making more money. It is a story about how much of the strategy an operator can actually run, how long it takes them to find out, and who closes the position when it goes wrong.

And one warning that outranks all four. **The closed forms in this section are right about capacity on average and wrong about survival**, and by a knowable amount: uniform thinning holds to about 2% and T_sat lands at 10.7 years simulated against 11.4 analytic, while the static barrier understates an operating book's liquidation risk by a factor of about three, because a book that is refilled after every recovery ratchets its barrier upward and never lowers it. Every survival figure here should be read as a lower bound on what an operating account faces.

(The simulated figures in this section come from `python code/wheel_sim.py --scenario constrained --paths 16000`, at a fixed seed; the analytic ones from `python code/model.py`.)
