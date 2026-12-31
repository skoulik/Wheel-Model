# The Depth Process {#sec:depth}

[The entry section](#sec:entry) ended with a lot that starts a little below its strike. This section follows the lot from there. It works out how the distance to the strike changes from one call to the next, and two things that this distance decides: the chance that the lot leaves at its next call, and the premium that the call brings. Most of the section uses the simple price model, in which the stock's volatility is constant. The last two parts make this model more realistic. In the first, the volatility changes over time. In the second, the price tends to take back a part of each move: after a fall it recovers a little, and after a rise it slips back a little.

## The state variable

Every call on a lot is written at the same strike K_c, the price the operator paid for the shares. The stock's price S moves and the strike does not. The lot's **depth** is the distance between them. [The entry section](#sec:entry) measured it on the day of assignment, and from here on we measure it on any day:

x  =  ln( K_c / S )    {#eq:depth-def}

On the day of assignment x is the entry depth x₀. After that it grows when the price falls and shrinks when the price rises, and it is below zero when the price is above the strike. What counts is the day a call expires. If x is then zero or less, the lot is called away. If it is above zero, the call expires worthless and the operator sells the next one.

In the simple price model, a lot's future depends only on its depth. Suppose a lot was bought at $50 and the price is now $45. Years later another lot is bought at $100, and the price falls to $90. Both lots are 10% below their strikes, so they have the same depth. Their next calls have the same chance of taking the shares away, and bring the same premium as a percentage of the share price. What was paid for a lot, and when, makes no difference. In [the last two parts of this section](#para:volatility-that-moves) this changes, and a lot's future depends on other things as well.

> **Detour: the random walk with drift.** A **random walk** is a running total of independent random steps: each period, add a number drawn from the same distribution. If those numbers have a nonzero average, the walk has a **drift** — a systematic tilt in one direction, on top of the wobble. Over many steps the drift accumulates in proportion to time while the wobble accumulates in proportion to the *square root* of time, so drift eventually wins over any fixed distance; but "eventually" can be very long, and before then the wobble dominates. When steps are normally distributed the walk is called Brownian motion with drift, and questions like "when does it first reach zero?" have well-developed answers. [Ross's *Introduction to Probability Models*](#ref:ross-probability-models) covers both the walk and the first-passage questions used in [the next section](#sec:holding).

## The depth walk and its drift

The log price is a random walk with drift; the strike is a constant; so depth is the same walk with the sign flipped ([the derivation](#drv:nu) does the flip, and says why the two terms below end up with opposite signs). Over a call period of length τ_c the depth changes by

x  →  x  −  ν·τ_c  +  σ·√τ_c · (a standard normal draw)    {#eq:depth-walk}

Depth is drawn *toward exit* at rate ν per year, and jostled by an amount σ·√τ_c each period.

The drift itself is

**ν  =  m − σ²/2  =  μ − δ − σ²/2**    {#eq:nu}

and it deserves unpacking, because all three terms will matter and the last one surprises people.

- **μ, the total return**, makes lots shallower: a stock that climbs recovers toward its old strikes. This is where "fundamentally sound asset" stops being a slogan and becomes arithmetic. The assumption is not that the company is admirable; it is that μ is positive and reliable.
- **δ, the dividend yield**, keeps them deeper. A dividend is paid *out of the price* — on the ex-dividend day the stock is worth less by exactly that amount. At a fixed total return, every point of yield is a point of price appreciation the operator does not get, and the climb back to the strike takes correspondingly longer. The stock pays you to wait, and makes you wait longer *because* it pays. What holding δ *constant* commits us to is the next subsection.
- **σ²/2, the volatility drag**, also keeps them deeper. A price that swings symmetrically in percentage terms drifts *downward* in logarithm: gain 20% then lose 20% and you are down 4%. Over long horizons what matters to a multiplicative process is not its average return but its average log return, and the difference is exactly σ²/2 — forced, not chosen, as [the derivation](#drv:nu) shows. At σ = 20% this costs 2% a year — of the same order as everything else in the formula.

For the running example ν = 10% − 2.5% − 2% = **5.5% per year**. With that in hand the two terms of [eq:depth-walk](#eq:depth-walk) can be compared, and they are not remotely the same size. The jostle is 0.2 × √(1/13) = **0.055**, five and a half log-points per four-week period, against a pull toward exit of just 0.055 ÷ 13 = **0.0042** — noise beats drift by a factor of thirteen over one period. Depth does not march toward zero; it staggers, and the drift only asserts itself over many periods.

Set the same 5.5% against a typical entry depth of 1.55%: **the drift alone** would need three and a half months to work off the hole a *typical* assignment starts in, and the typical assignment is the shallow case. That is not yet the wait a lot actually faces, and the number moves the wrong way from here — [the holding-time section](#sec:holding) adds a second hole on top of this one, dug by the call schedule rather than by the assignment.

Under the market's pricing drift the same formula gives ν = 5% − 2.5% − 2% = **0.5%**, eleven times smaller. The market prices this stock as one whose strikes are worked off at a crawl.

That is the whole of the dynamics: a pull of ν·τ_c toward the exit each period, and a jostle of σ·√τ_c around it. Every question the rest of this article asks — how long a lot stays, how many accumulate, what they earn while they wait — is a question about that one walk.

## What a constant dividend yield assumes

δ is a single number throughout this article, and it is worth being exact about what that commits us to, because the natural misreading is severe.

A constant yield does **not** say the company cuts its dividend whenever the price falls. It says the payout tracks the price's *trend*. A company raising its dividend at the price's log drift ν has, by construction, a constant yield — the price and the payout compound together — and that is precisely the dividend aristocrat of [the strategy section](#sec:strategy), not a company that trims its cheque every time the stock has a bad quarter. The model is therefore right about the trend.

One condition hides in that sentence, and it is where the σ²/2 stops being a technicality. Raising a payout at a *negative* ν would mean cutting it, so the aristocrat premise silently requires ν > 0: on a stock whose log drift has gone below zero, no dividend policy holds a yield constant except the one that trims the cheque, which is the company this model has no room for. Note what that does *not* require — the stock can still be expected to appreciate, since ν turns negative while μ − δ is comfortably positive. [The stability section](#sec:stability) makes that crossing a boundary of the whole strategy, and the dividend is the least of what fails at it.

What a constant yield leaves out is the *fluctuation* around that trend. Between raises the payout is fixed in dollars, so the realized yield moves inversely with the price: a fall to 0.7 of the reference level lifts it 43%, and the equally likely rise to 1.43 lowers it only 30%. Those two do not cancel, for the same reason σ²/2 did not vanish above — a yield is the *reciprocal* of a price, and a wobble that is symmetric in the logarithm is lopsided in the reciprocal. **Tracking the trend pins the middle of the yield, not its average**, and it is the average that comes out above δ. The cash itself never moves; what moves is the market value the model divides it by. That gap — between the δ the model books and the yield actually collected — is the **correction**, and it has a standard name: a *convexity adjustment*, the term for what has to be carried whenever an average is taken of a curved function of an uncertain quantity rather than the function of its average. [Hull](#ref:hull) treats the family. Two things bound how much it can matter here.

First, it is a property of the *market level*, not of a lot's depth. Every share of one company pays the same cash on the same day, so a lot 40% below its own frozen strike and a freshly assigned lot receive identical dividends. Depth is measured against a lot's own strike, which is a private accident of when it was bought; the yield is measured against the market. The two are different variables and they do not interact. Whatever a sticky dividend does, it does not pay deep lots more than shallow ones.

Second, the effect and its own justification pull in opposite directions. The correction grows with how long a payout stands unchanged, and the deviation between price and payout accumulates like σ·√t. The lot that exits in eight weeks — the median lot, by [the holding-time section](#para:holding-median) — has given the price no time to wander, so the correction is nil. The lot still held after a decade has a large correction and has also long since outlived the premise, because over a decade both its dividend and the market have moved a great deal. **The correction is negligible where the assumption is safe and unsafe where the correction is large.** [The returns section](#para:sticky-dividend-basis-points) prices it out and gets two basis points.

Between them the two bounds settle the parameter: δ held constant is right about the trend and cheap about the wobble. What it cannot absorb is the loss of the trend itself — the company that stops raising its payout, or cuts it. That is a change of premise rather than a change of parameter, and it belongs to [the outlook](#sec:outlook) rather than to δ.

## The exit probability at depth x

A lot at depth x is called away at the end of the current call period if the stock closes at or above the strike — that is, if the walk in [eq:depth-walk](#eq:depth-walk) lands at or below zero. Solving that for the normal draw is [the strike dial](#drv:kstar)'s manoeuvre one step shorter, since the walk is already in logarithms:

q(x)  =  N( (ν·τ_c − x) / (σ·√τ_c) )    {#eq:qx}

This is the same recovery probability a practitioner would compute for a freshly assigned lot, but written as a *function* rather than a constant. The left panel of figure [fig:depth-exit-premium](#fig:depth-exit-premium) draws it for the running example's four-week calls, beside the call premium the next subsection derives:

![Against a lot's depth below its strike, on four-week calls: the chance of leaving at the next call, and the premium that call sells for.](../figures/depth-exit-premium.svg){#fig:depth-exit-premium}

A fresh lot is close to a coin flip: **q ≈ 0.42**, so about two lots in five leave on their first call. Ten log-points down the odds are one in twenty-four, and twenty points down — a stock that has fallen by a fifth since the lot was bought — the call is a formality, worth nothing and virtually certain to expire.

The collapse is fast because the *drift term is negligible next to the noise*. Over one four-week period, ν·τ_c contributes 0.0042 while a standard deviation is 0.055; a lot escapes not because the stock is trending up but because it got lucky this month. Depth is worked off by luck in the short run and by drift only in the long run, and how long "the long run" takes is [the next section](#sec:holding).

How steep that collapse is depends on the call clock, and the two are worth separating. Depth means something only relative to one period's jostle σ·√τ_c — **0.055 on the article's four-week call, 0.100 on a quarterly one** — so a lot ten log-points under water stands 1.8 jostles from the exit on the first clock and 1.0 on the second. The one-period odds follow: **one in twenty-four against the four-week call, one in five against the quarterly**. Shortening the call period does not merely change the units; it moves the cliff edge closer.

## The premium at depth x

The other thing that depends on depth is what the covered call is worth. A lot at depth x carries a strike sitting e^x above the current price, so in units of that price it is a call struck at e^x, and its quote is the ordinary Black–Scholes call price at that moneyness:

c_c(x)  =  BlackScholesCall( spot = 1, strike = e^x, tenor = τ_c, σ_IV, r, δ )    {#eq:ccx}

which is the right panel of figure [fig:depth-exit-premium](#fig:depth-exit-premium).

A fresh lot's four-week call sells for **1.6% of the share price**. Annualized that is better than 20% on the value of the shares — at this depth, and only while the lot is at it. A lot ten points down sells for 0.09%. A lot fifteen points down sells for **one basis point**: nothing.

Read the two panels side by side and the mechanism driving the whole strategy is visible in one sentence. **Depth simultaneously destroys a lot's chance of leaving and its ability to earn while it waits.** The lots that are stuck are exactly the lots that pay nothing for being stuck. Nothing within that pair offsets — the same variable governs both, and governs them in the same direction.

The one thing a deep lot does still collect is its dividend, and it collects it regardless of depth. δ_net accrues on the *market value* of the shares, at the same rate for every lot in the book, because the company pays the same cash on every share it has issued and has no idea what any particular lot cost. For a stuck lot that dividend is the entire return, and it is why [the returns section](#sec:returns) has to take the dividend seriously rather than treating it as a rounding error.

One trap to name, since it is where an operator's own arithmetic will disagree with the model. Measured against what a deep lot *cost*, its yield has fallen — you paid 100, the price is 60, and the model has you collecting 2.5% of 60 rather than of 100. Measured against what the shares are *worth today*, it has not moved. The second is the right measure here for the reason [Track B](#para:track-b) values shares at market: what a position ties up is what the market prices it at today, and the 40 is a loss that has already happened, not a commitment still being funded. Yield on cost feels like the honest number and is the one convention that double-counts the drawdown.

## What the parameters do

μ and δ reach the model through ν and nowhere else, so their effects are read straight off [eq:nu](#eq:nu). σ is the exception: it arrives twice, once through ν and once as the jostle σ·√τ_c that depth is measured against.

- **Higher expected return raises ν**, and everything improves. The strategy is a leveraged bet on being right about μ.
- **Higher volatility lowers ν** — quadratically — *and* widens the jostle, so it moves the drift and the ruler that drift is measured against at the same time. Volatility is the option seller's friend on the premium side, since it is what makes options worth selling, and its enemy on the inventory side twice over. σ ≈ 39% would cut ν from 5.5% to zero at these parameters, which [the stability section](#sec:stability) shows is not a gradual deterioration but a boundary.
- **Higher dividend yield lowers ν** point for point, while adding δ_net of carry. That trade — a slower climb, paid for in cash — looks like it might be neutral. [The returns section](#sec:returns) shows it is not.

## The model has essentially one parameter

Since ν enters everything downstream, one observation is worth registering before leaving it: **two configurations with the same ν, σ and τ_c behave identically no matter how they got there.** High growth with a high yield behaves exactly like modest growth with no yield. A reader who wants to know what this strategy does on some other stock does not need four numbers; they need three, and one of those is the call period they chose themselves.

## A volatility that moves

<a id="para:volatility-that-moves"></a>
Everything above holds σ at one number, and that is what makes depth self-contained: two lots at the same depth face the same future because the stock's next move is drawn from the same distribution for both, on every day. A real stock's volatility does not hold still. It rises after falls and eases after rises, it comes in spells that last for months, and a sudden drop in the price raises it most of all ([Nelson](#ref:nelson-1991); [Chernov, Gallant, Ghysels and Tauchen](#ref:chernov-gallant-ghysels-tauchen-2003)). Once it moves, what a lot's future depends on is its depth and the volatility the stock is in now — and that second number is the same for every lot in the book.

The article carries both models. One σ stays the model that explains: every mechanism in the sections that follow has a formula at one σ and none without it, and every comparison across stocks and settings is made there. The process below is the model that measures. From here on, each section sets its figures beside the constant-σ ones — in brackets where the fitted process reads differently, in a paragraph where the difference is one an operator would feel.

**The process.** The model steps the stock one trading session at a time, five to a week. Its volatility in a session is

σ_t  =  σ̄ · e^(ℓ_f + ℓ_s)

where ℓ_f and ℓ_s are two parts of the log volatility, a fast one and a slow one, and σ̄ is a scale set below. Neither part moves on its own. Each fades toward zero, and each is pushed by what the price just did:

ℓ_i′  =  2^(−1/t_i) · ℓ_i  +  η_i · z̃  +  κ_i · ξ,    i = f, s

Here t_i is the part's half-life in sessions; z̃ is the session's move measured in its own standard deviations, so a fall of one standard deviation is z̃ = −1; ξ is 1 on a session that brings a downward jump and 0 otherwise; η_i is how far one standard deviation of move pushes the part, and κ_i the extra push of a downward jump. Their sums, η = η_f + η_s and κ = κ_f + κ_s, are the whole push on log volatility.

Fitted on the Dividend Aristocrats' daily returns, the fast part halves in about six sessions and the slow one in about five months. η is −0.029: a fall of one standard deviation raises volatility by about 3% and a rise lowers it as much, seven tenths of the push going to the fast part. κ is 0.63: a downward jump nearly doubles volatility at a stroke, and two thirds of that is gone within a few weeks.

The jumps themselves come six or seven times a year downward and once or twice upward, each with a size that is exponentially distributed and grows somewhat with the volatility it lands in ([Kou](#ref:kou-2002)'s law). Each quarter's earnings release adds a jump of its own on a known date, nearly the same size in a calm quarter as in a turbulent one, and unlike the unscheduled jumps it leaves the volatility where it was. [The volatility appendix](#sec:volatility) gives the evidence for each part and where it comes from, the fit itself, and what was tried and dropped, an earnings release's own pull on the volatility among it.

<a id="para:set-not-fitted"></a>
**Two things are set rather than fitted**, so that the comparison with one σ changes one thing only. Each session's drift is whatever makes its expected gross return exactly e^(m·Δt), in every state: the stock's expected return is the article's m however turbulent the day, and the swings and jumps only redistribute outcomes around it. And σ̄ is the scale at which the year's whole variance — the diffusion's, the jumps' and the earnings releases' — averages σ² over the long run, measured over 1.6 million independent draws of the process's long-run state, which pin it to 0.05%. At the running example's σ = 20% the diffusion carries 81% of that variance, the earnings releases 12% and the unscheduled jumps 7%, and the diffusion's own volatility spends nine tenths of the time between 9% and 31% a year, around a typical 14%. That sits well below σ for two reasons. The jumps and the earnings releases take a fifth of the variance, which leaves the diffusion 18%; and that 18% averages calm stretches with short, violent spells, which pull it up, so the volatility spends most of its time below it. The two models hold the same average volatility; what differs is how it is spread over time. Everything else in the process was fitted once, on the Aristocrats, and is held fixed, so a reader's own stock still supplies just ν, σ and the call period.

**What the walk becomes.** With σ_t moving, a period's step in depth is no longer the same draw for every lot on every date: its size depends on the volatility the period starts in, and the volatility it ends in depends on the step. So successive steps stop being independent of one another, as a random walk's are. Depth alone stops being a complete description of a lot; depth together with ℓ_f, ℓ_s and the week of the earnings calendar is one. The exit probability q(x) and the premium c_c(x) become functions of all of them, the premium computed by simulation and tabulated rather than read off Black–Scholes ([the appendix](#sec:volatility) says how it is priced).

![Against a lot's depth below its strike, on four-week calls, in three states of the moving volatility and at one σ: the chance of leaving at the next call, and the premium that call sells for.](../figures/depth-states.svg){#fig:depth-states}

Figure [fig:depth-states](#fig:depth-states) draws both at the two ends of the range the diffusion's volatility spends nine tenths of its time in, 9% and 31%, and at its typical 14%, with one σ beside them. A fresh lot's odds of leaving barely move, from 0.40 to 0.46, though the call it sells pays more than three times as much in the turbulent state as in the calm one. Ten points down the state is nearly everything: the chance of leaving is one in 225 in a calm spell, one in fifty-five in a typical one and one in ten in a turbulent one, against one in twenty-four at one σ. And the state is the same for every lot in the book, so a calm spell holds all the deep lots at once, and a turbulent one lets them go together.

> **Detour: a continuous process on a grid.** The two parts of log volatility take any real values, and a computer can step only finitely many states. The standard way round is [Tauchen](#ref:tauchen-1986)'s. Lay a grid of points h apart over the state, and replace the process by a chain that hops between them, each hop given the probability that the process, started from the point it leaves, ends in the cell around the point it reaches — the cell's edges halfway to its neighbours, the two end cells taking everything beyond. For the simplest case, a quantity that fades and is pushed by a normal draw each step,
>
> y′  =  a·y  +  s·z,
>
> that probability has a formula:
>
> P(y_i → y_j)  =  N( (y_j + h/2 − a·y_i) / s )  −  N( (y_j − h/2 − a·y_i) / s )
>
> where a is how much of y survives a step, s the size of the push, z a standard normal draw and N the standard normal distribution function. Nothing about the process changes but where it may stand: at every step it is rounded to the nearest point. Tauchen judged the chain by its own moments against the process's — close on a handful of points, its spread a little too wide, and closer as the grid refines.

The grid here has 17 points for the fast part and 24 for the slow, 408 in all, a tenth of a unit apart, and departs from Tauchen's recipe in three ways. The process's law over a period has no formula, so each point's hops are simulated, 200,000 paths from every point, rather than read off N. A path that ends between points is shared among the four around it in proportion to its nearness rather than rounded to one. That keeps each hop's mean where the process put it, so a turbulent spell lasts on the grid as long as it does in the process — and a lot assigned in one stays deep while it lasts. The price is a little extra spread, enough that the chain's own law would set σ̄ about half a percent lower than the process's does. Halving either spacing moves nothing the sections that follow quote; the one figure it would, [the capital boundary](#para:boundaries-as-eigenvalues), is computed on finer grids. And the grid reaches further than the bulk of the process needs, to 1.4 in the fast part and 2.3 in the slow, because the lots assigned deepest are assigned in the most turbulent states, and a lot clipped at the grid's edge would be run too calm. `code/volprocess.py` pins the fitted process, and `python code/lattice.py` builds the grid from it.

On that chain `model.py` runs the same depth walk as before, a lot's state being its depth, the chain's point and the week of the earnings calendar, all three moved together each call period. Two pieces are not left to the grid. A put's sale and its lot's first call period are simulated exactly — eight million of them, each from a draw of the process's long-run state — because the gap at assignment is decided there and a grid would blur it; the chain takes each lot over from its second call period. And both of the exact tests the article relies on — at the pricing drift the wheel earns the risk-free rate less the dividend tax, at the real-world drift its delta times the stock's excess return less the same tax ([eq:delta-return](#eq:delta-return)) — hold on the moving volatility to floating point.

<a id="para:gap-at-assignment"></a>
**The gap at assignment.** One result belongs here rather than later, because [the entry section](#para:no-room-for-jumps) had to leave it open: how far below the strike a lot can land. Under one σ the price only drifts and diffuses, so a week rarely ends far past the strike. Under the fitted process a lot can get there in a single session — a jump, an earnings miss — and the deepest assignments come in the most turbulent states. Of the lots assigned:

| more than … below the strike | Standard, one σ | Standard, fitted | Conservative, one σ | Conservative, fitted |
|---|---|---|---|---|
| 5% | 1.8% | 5.4% | 0.9% | 5.4% |
| 10% | 0.001% | 0.6% | 0% | 0.6% |

Three times as many Standard lots land more than 5% down, six times as many Conservative ones, and a landing 10% down goes from about one in a hundred thousand to about one in 160. The average gap moves far less — 1.5% to 1.6% for Standard lots, 1.3% to 1.6% for Conservative ones — because the moves that make the difference are rare. What moves is the tail an operator sizing for the worst case has to plan for.

What the sections that follow set beside their constant-σ figures: how long a lot is held ([the holding-time section](#sec:holding)), how many are held ([the inventory section](#sec:inventory)), what the book earns and how it moves with the market ([the returns section](#sec:returns)), where the boundaries fall ([the stability section](#para:boundaries-as-eigenvalues)) and what a finite account survives ([the constrained section](#sec:constrained)).

## A price that partly comes back

<a id="para:price-partly-comes-back"></a>
Everything above also treats every move of the price as permanent. A fall of 5% this week leaves the stock 5% lower for good, drifting at m from the new level as if it had always stood there. That is what a random walk means, and it is not quite what stock prices do. Part of a move tends to come back: [Fama and French](#ref:fama-french-1988) and [Poterba and Summers](#ref:poterba-summers-1987) write the log price as a permanent random walk plus a temporary part that fades, and find the temporary part in the data. For the wheel this matters more than for most holders of a stock, because the wheel does not buy at random moments. A lot is assigned because the week's fall carried the price through the strike, and if part of that fall is temporary, the lot arrives with a rebound owed to it.

The signature of a temporary part is how variance grows with the horizon. Under a random walk the variance of a return over q sessions is q times one session's, so the ratio of the two — the **variance ratio** of [Lo and MacKinlay](#ref:lo-mackinlay-1988) — is one at every horizon. When part of each move comes back, the longer returns hold less than their share and the ratio falls below one. On the Dividend Aristocrats' own moves, net of the index the same names make up, it is 0.89 at a month, 0.83 at a quarter and 0.76 at a year: over a year, a name's own moves add up to three quarters of the variance a random walk's would.

> **Detour: a quantity that fades back.** The grid detour above stepped a quantity that fades and is pushed, y′ = a·y + s·z, one period at a time. Its continuous-time form is the **Ornstein–Uhlenbeck process**: a quantity u pulled back toward zero in proportion to how far it stands from it, at a rate ω a year, and pushed by normal shocks whose variance accumulates at σ_u² a year. Over any stretch of time t it keeps e^(−ω·t) of where it started, so half of any displacement is gone after ln 2/ω, its **half-life**, and the pushes and the pull balance in a spread around zero whose variance is σ_u²/(2ω). Over an instant the pushes dominate and u moves like a random walk with variance σ_u² a year; over a long stretch the pull wins, and u never wanders far beyond that spread. Where it stands after any stretch, given where it started, is normal, with a mean and a variance in closed form, so it can be stepped exactly over a period of any length ([Glasserman](#ref:glasserman-2003) gives both, in his section on Gaussian short-rate models, where the same process describes an interest rate).

**The process.** The model writes the stock's log price as the sum of three parts. A **permanent** one is a random walk with volatility σ_P, and its drift is set so that the expected price grows at m in the long run, as at one σ. Two **temporary** ones, u_f and u_s, are Ornstein–Uhlenbeck processes, a fast one and a slow one, with rates ω_f and ω_s and pushes of variance σ_f² and σ_s² a year. All the pushes are independent of one another — the simplest assumption the data allow, since a variance ratio measures how much of the variance comes back and how fast, not how the parts move together. Over an instant the three parts move together like one random walk, whose variance is the sum:

σ²  =  σ_P²  +  σ_f²  +  σ_s²    {#eq:variance-split}

So σ keeps its meaning. It is the volatility of the price's moves at each instant, and that is the number options are priced at: the Black–Scholes formula holds whatever the stock's drift does, even when it depends on where the price stands, as long as σ is that instantaneous volatility ([Lo and Wang](#ref:lo-wang-1995)). The premiums quoted at σ_IV = σ stay fair. What changes is the long run: over years the temporary parts cannot wander beyond their spread, so only σ_P² accumulates, and σ_P is the volatility a holder of many years experiences.

The temporary parts also make the stock's expected return move. When they sit below zero the price is expected to recover part of the way, and the stock's expected total return at that moment is

μ_t  =  μ  +  (σ_f² + σ_s²)/2  −  ω_f·u_f  −  ω_s·u_s    {#eq:conditional-return}

The pull terms are the rebound: a temporary part 1% below zero adds ω times 1% a year until it fades. The constant term is a convexity effect of the same kind as the σ²/2 in ν. Over an instant the temporary parts' swings add their variance to the price's like any other move, and lift its expected return by half of it; over years they do not accumulate, and the expected price grows at m all the same. So the instantaneous return, averaged over the stock's states, runs (σ_f² + σ_s²)/2 above μ, 0.41% a year at the running example. That is what a holding kept at a fixed dollar amount earns, since topping it up after falls buys the temporary dips; a share bought and held earns μ over the long run, as at one σ. [The returns section](#sec:returns) holds both the wheel's capital and the stock it is compared with in the first way.

<a id="para:reversion-fitted"></a>
**The parameters**, fitted on the Aristocrats' daily moves net of their index, with each earnings day and the session after it zeroed and the two crises left out: the fast part holds 14% of a session's variance and halves in five sessions, a week; the slow part holds 15% and halves in 63, a quarter. Each share is of the name's own variance in a session, and slightly less than the part carries over an instant, since a part that comes back within days shows a little less of itself in a day's return. Together they reproduce the measured variance ratios from two sessions to a year, missing them by 0.003 on average. Earnings days are zeroed because a move on results is news, and the evidence is that a fall on information continues while a fall without it comes back ([Llorente, Michaely, Saar and Wang](#ref:llorente-et-al-2002)). And the shares apply only to the part of σ² that is the name's own — 68% of it on the Aristocrats, the rest moving with the index of the other names. The market's own moves have behaved differently in different periods. From 1962 to 1985 the weekly returns of whole portfolios leaned the other way, toward continuation ([Lo and MacKinlay](#ref:lo-mackinlay-1988)), and what came back in portfolios did so over several years ([Fama and French](#ref:fama-french-1988)). Since 1988 part of the S&P 500's daily moves has come back within weeks: [its closes](#ref:sp500tr) give a variance ratio of 0.76 at a month and 0.67 at a quarter. The model runs for decades and does not count on a tendency that has changed sign, so it keeps the market's part permanent; [the returns section](#para:edge-from-reversion) shows what the recent tendency would add. At σ = 20%, 68% of σ² times those shares, grossed up to the instant, leaves each temporary part a tenth of σ², and σ_P = 17.8%. The fast part's spread is 0.76% of the price and the slow part's 2.7%; a week's return, averaged over the stock's states, has a variance 3% below σ²·τ_p, since the fast part comes back within days. `python code/reversion.py` measures all of it from the price data.

**What the walk becomes.** Depth against the actual price stops being a complete description of a lot again, but more simply than under the moving volatility. Measured against the permanent part of the price instead, y = x + u_f + u_s, depth takes an ordinary Gaussian step each period, at the permanent drift and volatility, exactly as x did at one σ. The two temporary parts take their own steps, laid on grids by Tauchen's recipe, and a lot exits when its depth against the actual price, x = y − u_f − u_s, is at or below zero at a call expiry. Every transition has a formula, so nothing is simulated. The strike dial sets the put's strike from the week's return averaged over the stock's states, so p\* stays exactly the long-run assignment rate and the model's operator does not time entries; assignment does the selecting by itself. Both exact tests hold on it to floating point, the real-world one in the form an option's expected return takes when the stock's does not stand still: its delta times μ_t − r at each moment, [eq:delta-return](#eq:delta-return) with μ_t in μ's place. `python code/wheel_sim.py --scenario temporary` simulates the same price on paths of its own, sharing no machinery with the walk, and agrees with it within its standard error at one, five and thirty years.

The moving volatility and the temporary parts are kept apart, each set beside one σ on its own, so that what each changes can be read off cleanly. The sections that follow set the temporary parts' figures beside one σ's only where an operator would feel the difference, in a paragraph of their own; the brackets stay the moving volatility's. They are: how long a lot is held ([the holding-time section](#para:holding-temporary)), what the book earns against the stock ([the returns section](#para:edge-from-reversion)), and where the boundaries fall ([the stability section](#para:boundaries-temporary)).

## What this section produced

A walk and two readings of it: a depth drifting at ν against a jostle of σ·√τ_c, an exit probability q(x) that collapses within a few points of the strike, and a premium c_c(x) that collapses with it — and the same walk on a volatility that moves, and on a price part of whose moves come back. What none of the three says is how long a lot waits — q answers one period at a time, and a lot lives through many of them. [The holding-time section](#sec:holding) puts that question to the walk as a whole.
