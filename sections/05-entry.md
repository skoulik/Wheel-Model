# Entry: How Often, and How Deep {#sec:entry}

A lot enters inventory when a put is assigned. This section works out two things about that moment: **how often** it comes, and **how far below the strike** the price is when it does. The first sets how fast lots arrive, and the second how far each one must climb before it can leave. For a given stock and tenor, both follow from one choice, the put's strike. A chance of assignment can also be read in two ways, as what the stock will really do or as what option prices imply, and the section sets out how the article uses each.

## Detour: Bernoulli trials and the geometric distribution

> A single try at something that either happens or doesn't is called a **Bernoulli trial**: one toss of a coin that may land heads, one roll of a die that may show a six, one put that may be assigned. One number describes it completely, the probability p that the thing happens. The probability that it does not is then 1 − p. For a fair coin p is 50%, for a fair die it is one sixth, and for the puts in this article it is 20% or 10%.
>
> Now repeat the trial, with the same p every time and with each trial **independent** of the others, meaning that how one turns out does not change the chances of any other. How many trials does it take until the thing first happens? That number is random, and the chances of its possible values make up the **geometric distribution**. The easiest chance to work out is that after j trials the thing has still not happened. All j of them must have failed, and since the chances of independent events multiply,
>
> P(not happened after j trials)  =  (1 − p)^j
>
> Each failed trial multiplies that chance by 1 − p, so it keeps shrinking but never reaches zero, and a wait much longer than usual is always possible. At p = 20% the chance is still 5.5% after thirteen trials, which is a quarter of a year of weekly puts. Two numbers summarize the wait. One is its average, written E[·] in this article. The other is its **median**, the smallest number of trials that is enough at least half of the time:
>
> E[number of trials]  =  1/p,   its median  =  ⌈ ln(1/2) / ln(1 − p) ⌉    {#eq:wait}
>
> The median is the first j at which (1 − p)^j has fallen to a half or below. The average follows from counting: at p = 20% the thing happens in one trial out of five over a long run, so it takes five trials on average from one time to the next. The average is the larger of the two, because a wait cannot be shorter than one trial but can be very long, and the few long waits pull the average up. One more property matters later: the wait is **memoryless**. Since the trials are independent, the failures so far say nothing about the next trial, and the wait still ahead has the same chances as it had at the start. A coin that has shown tails four times in a row is no more likely to show heads on the next toss than it was on the first.
>
> Any introductory probability text covers Bernoulli trials and the geometric distribution, for example [Ross's *A First Course in Probability*](#ref:ross-first-course).

Every put the operator sells is a Bernoulli trial. With a probability written p\*, the put is assigned and a new lot enters inventory; otherwise it expires worthless. Either way the operator keeps the premium, and the next put is sold on schedule. The probability p\* is the operator's own choice: they set the strike so that it comes out at the value they want, and [eq:kstar](#eq:kstar) below shows how.

The puts are also independent trials. That may seem doubtful, since they are all written on one stock, and a fall this week might be expected to make an assignment next week more likely. In the model it does not. The price's next move does not depend on its earlier ones, and **the strike floats**: each new put's strike is set from the price on the day it is sold, at the distance that makes the chance of assignment p\* again. Whatever the stock did before, the next put starts with the same chance.

On a real stock this is an assumption, and it can fail. How far away the strike must be depends on how large the stock's moves are, its volatility, which the model here holds constant. A real stock's volatility comes in spells, calm and turbulent. If the strike is not moved further out when a turbulent spell begins, puts are assigned more often than the operator intended, and several close together. [The depth section](#para:volatility-that-moves) lets the volatility move.

How long, then, until a put is assigned? By [eq:wait](#eq:wait) it takes 1/p\* puts on average. The running example sells one put a week with p\* = 20%, so **a new lot arrives every five weeks on average, and the median wait is four weeks.** That answers the first of this section's two questions. [The inventory section](#sec:inventory) counts the same rate in lots per year, to work out how many lots are held at once.[^eq-wait]

## Detour: the normal distribution and N(·)

> The model builds its price moves on the **normal distribution**, the familiar bell curve. A quantity Y that follows it is described by two numbers. Its mean **μ_Y** says where the curve is centred, and its standard deviation **σ_Y**, called its **spread** here, says how wide the curve is. The height of the curve at a value y is called the **density**:
>
> f_Y(y)  =  e^( −(y − μ_Y)² / (2·σ_Y²) ) / ( σ_Y·√(2π) )    {#eq:normal}
>
> The probability that Y lands between two values a and b is the area under the curve between them, ∫ₐᵇ f_Y(y) dy, and the whole area is one. The curve is highest at μ_Y and falls away equally on both sides, and quickly: a value more than three spreads from the mean comes about once in 370 times, and one more than five spreads away about once in 1.7 million.
>
> The average of Y comes from the same curve. Each value y is multiplied by its density, so that it counts in proportion to how likely it is, and the products are added up over the whole curve: E[Y] = ∫ y·f_Y(y) dy. This average is also called the **expectation** of Y. For the normal distribution it is μ_Y, the centre of the curve.
>
> **Every normal distribution has the same form; only the centre and the width differ.** To see it, measure a value y by how many spreads it lies from the mean: z = (y − μ_Y)/σ_Y, its **z-score**. With a mean of 10 and a spread of 2, for example, the value 13 has a z-score of 1.5. Measured this way, every normal quantity follows the same curve, centred at zero with a spread of one. It is called the **standard** normal distribution, and its density is written φ:
>
> φ(z)  =  e^(−z²/2)/√(2π),   so that   f_Y(y)  =  φ(z)/σ_Y   with   z = (y − μ_Y)/σ_Y    {#eq:phi}
>
> Dividing by σ_Y keeps the whole area at one: a curve stretched wider must also be lower.
>
> The areas under φ are written with a function of their own. N(z) is the area to the left of z, the probability that a **draw**, one value picked at random from the standard normal distribution, falls below z. It is called the **cumulative distribution function**. Its inverse N⁻¹ answers the opposite question: N⁻¹(p) is the value that a draw falls below with probability p. One draw in five, for example, falls below −0.84, so N(−0.84) = 20% and N⁻¹(20%) = −0.84. Neither function has a simple formula; both are computed numerically, and any spreadsheet can do it.
>
> [Ross's *A First Course in Probability*](#ref:ross-first-course) covers the normal distribution and the z-score.[^eq-normal]

## Detour: the lognormal price model and the Black–Scholes formula

> This article's price model is the **Black–Scholes model** ([1973](#ref:black-scholes-1973)). In it a stock's price drifts at a steady average rate, and on top of that it is knocked about by random shocks, whose size is set by the volatility σ. The shocks of one period do not depend on those of any other, and the changes they make in the *logarithm* of the price are normally distributed. Written out, a price that stands at S today stands after a time τ at
>
> S_τ  =  S · exp( (m − σ²/2)·τ  +  σ·√τ·Z ),   Z a single draw from the standard normal distribution    {#eq:lognormal}
>
> where m is the rate at which the price is expected to grow, and τ, m and σ are all measured per year or in years.
>
> Two things follow from this formula. First, the **logarithm** of the price is a **random walk**: a running total of independent random steps, all drawn from the same distribution. (A quantity whose logarithm is normal is called *lognormal*, hence the name of the price model.) The exponent has two parts. The first is the walk's **drift**, its steady average movement, which grows in proportion to the time τ. The second is the random part. Its spread, σ·√τ, grows only with the square root of time, because independent shocks partly cancel: after four weeks the drift is four times what it was after one, but the spread only twice. Over a short time the random part therefore dominates. In the running example one week's drift is 0.1%, and one week's spread is 2.8%.
>
> Second, the walk's drift is m − σ²/2, which is less than m. Both are growth rates of the price, but of different things: m is how fast the *average* price grows, and m − σ²/2 is how fast the *median* price does. The average grows faster because a price can rise without limit but cannot fall below zero, so a few very large rises pull it up. [The depth section](#sec:depth) returns to the gap of σ²/2 between the two. In the rest of this section, "the drift" means m, the drift of the price.
>
> The same model puts a price on an option. This article gives an option's price as a fraction of the share price, and its strike too, written k: a strike of k = 0.98 is 2% below today's price. A **European** put, which can be exercised only on its expiry date, is worth
>
> c_p  =  k·e^(−r·τ)·N(−d₂)  −  e^(−δ·τ)·N(−d₁),   d₁ = [ −ln k + (r − δ + σ²/2)·τ ] / (σ·√τ),   d₂ = d₁ − σ·√τ    {#eq:bs-put}
>
> where r is the risk-free rate and δ the dividend yield, both per year. A European call with the same strike is worth
>
> c_c  =  e^(−δ·τ)·N(d₁)  −  k·e^(−r·τ)·N(d₂)    {#eq:bs-call}
>
> A textbook gives both prices in dollars, so its formulas look different; [the derivation](#drv:bs-convention) shows that they are the same.
>
> The put's price has two terms, one for each thing that changes hands when the put is exercised. The first is the strike, which the holder receives: its value today, k·e^(−r·τ), times the probability of receiving it. That probability is N(−d₂), **the chance that the price ends below the strike** if it drifts at r − δ. It has this form because −d₂ is the strike's z-score: how many spreads σ·√τ the logarithm of the strike lies from the average log price at expiry. The second term is the share, which the holder hands over. The put is exercised only when the price is low, so the share handed over is worth less than an average one, and N(−d₁), which is smaller than N(−d₂), allows for that. The factor e^(−δ·τ) is there because a share delivered at expiry comes without the dividends paid before then. This version of the formula, with dividends, is [Merton's](#ref:merton-1973).
>
> The drift in this formula is r − δ. The return the stock is expected to earn, written μ, does not appear at all. The reason is that an option can be copied: a mixture of the stock and cash, adjusted continuously as the price moves, pays at expiry exactly what the option pays. Two things that pay the same must cost the same, so the option costs what the mixture costs, and that depends on r, δ and σ but not on how fast anyone expects the stock to grow. Two investors who agree on σ and disagree completely about μ must still agree on the option's price. Pricing an option as though the stock were expected to return only r is called **risk-neutral** valuation.
>
> The model leaves things out. A real stock's price can jump, its largest moves come more often than the normal distribution allows, and its volatility changes over time. This article keeps the simple model because its formulas show how the wheel works. [The depth section](#para:volatility-that-moves) then adds a second model that has all three, and from there on the results of the two stand side by side. [Hull's *Options, Futures, and Other Derivatives*](#ref:hull) covers the simple model and its formulas in full.

## Which probabilities? One drift, two worlds

The chance of assignment depends on the drift m, the rate at which the price is expected to grow. It can take two values, and they answer different questions.

- **What the stock will really do.** The stock is expected to return μ a year in all, dividends included. A dividend is paid out of the price, so the price itself grows more slowly, by the dividend yield δ. This gives the **real-world** drift, m = μ − δ.
- **What option prices imply.** An option is priced as though the stock returned only the risk-free rate r. Taking the dividend out again gives the **risk-neutral** drift, m = r − δ. It is not a forecast, and nobody has to believe in it. It holds because an option must cost the same as the mixture of stock and cash that copies it.

<a id="para:one-drift-two-readings"></a>
The model's formulas are written in terms of m, so the same formulas give either reading: put in **μ − δ** for what the stock will really do, or **r − δ** for what option prices imply. Within one reading the drift is the same from start to finish, and the two are never mixed. The real-world reading comes first, because it describes what happens to the operator's lots. The market's reading is given beside it wherever the two differ enough to matter.

The real-world reading needs one number that the market's does not: μ, the return the stock is expected to earn. Much depends on it. The drift μ − δ sets how fast a lot climbs back to its strike, and μ − r is what the stock earns above cash. It is also the hardest number in the model to know, and long histories give a range, not a value.

The years since 1900 give the top of the range. From 1900 to 2025 American shares returned 6.6% a year above inflation, dividends included, and Treasury bills 0.5% ([Dimson, Marsh and Staunton](#ref:dimson-marsh-staunton-2026-cfa)). These are compound rates, while μ is the growth of the average price, which is higher by σ²/2: about 2 points at those shares' volatility of 19.8%. That puts μ about **8 points above the bill rate**, and even 126 years of data leave this uncertain by nearly 2 points either way. The dividend aristocrats have kept pace with the broad market since 1990, where their index's history begins ([Watts et al.](#ref:watts-et-al-2025)).

But the twentieth century was unusually kind to shares. Over the nineteenth, American shares beat government bonds by between −0.6 and +1.6 points a year, depending on how the record is reconstructed, and experts at a recent symposium expected 0 to 5 points over bonds in the future ([Chambers et al.](#ref:chambers-et-al-2026)). Bills pay about a point less than bonds, and going from a compound rate to an average one adds about 2 more, so the experts' range is roughly 3 to 8 points above bills. The running example takes 5 points, near the middle. With the risk-free rate r at 5%, that makes **μ = 10%**. Where a result turns on μ − r, the article also gives it at the twentieth century's **μ ≈ 13%**.

Probabilities and premiums come from different places. A probability is **computed**: the model works it out from the drift and the stock's volatility σ. A premium is **observed**: it is a price in the market. Traders often quote it as a volatility, the **implied volatility** σ_IV, which is the one that [eq:bs-put](#eq:bs-put) needs in order to return that premium:

σ_IV:  the volatility for which  c_p( k, τ_p, σ_IV, r, δ )  equals the quoted premium    {#eq:iv}

In general there is no simple formula for σ_IV: [Gerhold](#ref:gerhold-2013) proved that it lies outside a large class of functions, one that includes many of the familiar ones. It is found numerically, by trying values until the price fits. Implied volatility is useful because it can be compared: two options with different strikes and expiries can have very different prices, but their implied volatilities are on one scale. Used this way, the Black–Scholes formula does not say what an option ought to cost. It only converts a price to that scale. And since μ is not in the formula, it plays no part in a premium, even where the probability beside it is computed at μ − δ.

The two volatilities, implied and actual, are not equal in real markets. On average, implied volatility is higher than the volatility that follows. [Bakshi and Kapadia](#ref:bakshi-kapadia-2003-jod) measured this gap on twenty-five large companies, and [Carr and Wu](#ref:carr-wu-2009) found it on stock indexes and, less evenly, on single companies. It is called the **volatility risk premium**, and studies of put selling and covered calls trace their extra return to it. Unless it says otherwise, this article assumes there is no gap, σ_IV = σ, so that the results show what the strategy does by itself. [The returns section](#sec:returns) then works out what each point of the gap would add.

## The strike dial

In this article the operator does not pick a strike directly. They pick p\*, how often they are willing to be assigned, and the strike follows from it: the lower p\* is, the further below today's price the strike must be. It works like a dial, so we call p\* the **strike dial**. Once the stock and the put's tenor are chosen, it is what sets the strike, and every strike quoted below comes from it. In the price model, the strike that is assigned with probability p\* is this fraction of today's price:

k\*  =  exp( N⁻¹(p\*) · σ·√τ_p  +  (m − σ²/2) · τ_p )    {#eq:kstar}

The first term is the distance down to the strike. σ·√τ_p is the spread of the price's move over the life of the put, and N⁻¹(p\*) says how many such spreads to go: −0.84 at p\* = 20%, where the minus sign means down. The second term is the small rise that the drift brings over the same time. [The derivation](#drv:kstar) gives the steps.

Two settings of that dial are carried throughout: **Standard**, p\* = 20%, which leads every worked example, and **Conservative**, p\* = 10%, the more cautious setting. Against the running example's market — weekly puts, σ = 20%, total return μ = 10%, δ = 2.5%, so m = 7.5% — the first gives k\* ≈ **0.9780**, a strike about 2.2% below the market, and the second k\* ≈ **0.9661**, about 3.4% below. Because p\* is defined in the real world, it *is* the rate at which puts assign: one put in five, or one in ten.

Standard leads because that market is a **stylized** one — a round volatility, a round return, a round rate — and p\* = 20% is the round, conventional number that belongs beside them, as well as the calibration practitioners quote to each other. [The live-account section](#sec:live) measures which setting a real book runs at; the examples here deliberately do not adopt that figure, because fitting the dial to a measurement while the volatility and the drift stayed round would claim more calibration than the example has.

What sets a strike's distance below the market is the size of one period's move, σ·√τ_p. Volatility scales it: the Conservative strike that sits 3.4% out on this stock sits 5.1% out on a 30%-volatility name — same dial, different strike, which is [eq:kstar](#eq:kstar) doing the job it exists for, since the operator picks a frequency and the market decides how far away that puts it. The tenor scales it the same way, and that is the half worth remembering: a week is not long enough for a 20%-volatility stock to travel far, which is why one chance in five sits only 2.2% away. This is the first appearance of a theme that runs through the whole article — **the cadence sets the scale of everything**. Both numbers this section produces, how far out of the money the strike sits and how deep an assignment lands when it comes, are multiples of that one-period move, so neither means anything until you know the cadence it was measured at.

Read the other way round — fixing that strike and asking the market what it thinks — the probability implied by option prices is

p_screen  =  N(−d₂),   d₂ = [ −ln(k) + (r − δ − σ²/2)·τ_p ] / (σ·√τ_p)    {#eq:p-screen}

which comes to **21.0%** at the Standard strike, a little higher than the 20% that will actually occur — higher because option prices behave as if the stock climbed at r − δ = 2.5% rather than the μ − δ = 7.5% it is actually expected to, and a stock that climbs more slowly finishes below any given strike more often. This is worth knowing because p_screen, not p\*, is the number practitioners quote to each other.

How far apart are the two worlds, then, and on what does the distance depend? The answer is short, and it is the *entire* difference between them: the drifts differ by μ − r and by nothing else, so over one tenor d₂ moves by the asset's **Sharpe ratio** — how much it returns above the risk-free rate for each unit of volatility, (μ − r)/σ, or 0.25 in the running example — times the square root of the tenor:

Δd₂  =  (μ − r)·√τ_p / σ  =  0.0347    {#eq:screen-gap}

It falls out of [eq:bs-put](#eq:bs-put) by subtraction. Write d₂ at each drift and, since this article prices at σ_IV = σ, everything but the drift is common to the two worlds and cancels. What is left is how much further the real world drifts over one tenor, (μ − r)·τ_p, divided by one period's move σ·√τ_p — the same units d₂ itself is measured in. d₁ shifts by exactly as much — the σ·√τ_p between them carries no drift — but it is d₂ that matters here, since p\* and p_screen are both N(−d₂), read at the two drifts.

The gap is given in d₂ units rather than in probability because in them it is the same at every strike, where the probability gap is not: converting depends on where on the bell curve the strike sits. −d₂ in the real world *is* N⁻¹(p\*), by construction of the dial, so the gap converts back directly:

Δp  =  N( N⁻¹(p\*) + Δd₂ )  −  p\*    {#eq:gap-prob}

For the running example that comes to **0.0098**, or 1.0 percentage point — exactly what p\* and p_screen delivered above, the distance from 20.0% to 21.0%, and about three and a half times smaller than the shift in d₂ it came from. *Why* it depends on the strike is easiest to see in the approximation φ(N⁻¹(p\*))·Δd₂: the factor is the height of the bell curve where the strike sits, 0.28 at Standard and 0.18 at Conservative. Both readings are small for short-dated options, and both shrink as √τ_p.

One clarification, because what a screen shows is not quite either number above. A broker displays the option's **delta** — how much its price moves for a one-point move in the stock, and equivalently how many shares it takes to replicate — which is ≈ 20.2% here, against the probability of finishing in the money, N(−d₂) ≈ 21.0%. They are different objects, a price sensitivity and a probability, built on d₁ and d₂ respectively, and the distance between them is about φ(N⁻¹(p\*))·σ·√τ_p: one period's move again. That comes to 0.8 of a percentage point at a weekly tenor, which is why traders call a strike a "20-delta put" and mean a one-in-five chance without anyone objecting. But it is a licence short tenors grant, not a fact about the two quantities — the gap grows as √τ_p, and by a one-year tenor it is several points wide. **This article always means a probability.**

That completes the dial: a probability in, a strike out, and the numbers a screen reports placed beside them. Every strike in this article is set this way, and everything the model does downstream begins with a lot acquired at one.

## How deep does assignment land?

Assignment tells us the stock finished below the strike; it does not say by how much, and that overshoot is what the lot must climb back out of. The quantity has a name here — the lot's **depth** — and its behaviour over time is the subject of everything that follows. At the moment of assignment,

x₀  =  ln( K_c / S )  >  0    {#eq:x0-def}

the log-distance from the price paid to the price the market is offering.

Why a logarithm, rather than the percentage drop most people would reach for? Partly because the logarithm is where the mathematics already lives: [eq:lognormal](#eq:lognormal) makes a price the *exponential* of a normal quantity, so a log ratio of two prices is normal and a percentage difference of them is not — the entry depth has a tidy distribution in logs and no tidy one in percentages. But the reason worth remembering is about the quantity rather than the algebra. Depth is what a lot must climb back out of, and in logs the fall in and the climb out are the **same number**: a lot that dropped by x needs a rise of x to get back to its strike. In percentages those are two different numbers, and they part company quickly — a lot 25% below its strike needs a 33% rise, not a 25% one. So x says both how far the lot fell and how far it has to travel to leave, where a percentage says only the first; and where a percentage is the more natural thing to quote, the article converts back, as [eq:d-mean](#eq:d-mean) does below. [The depth section](#sec:depth) adds a third reason once the lot starts moving, and makes this quantity the state variable of the whole model.

Assignment restricts the log price to one side of the strike, which makes the entry depth a **truncated normal**.[^eq-x0-def]

> **Detour: truncated distributions and conditional expectation.** Conditioning on an event needs no new machinery. It needs the two integrals of the detour above — the area under f_Y, which gives a probability, and the value-weighted area ∫ y·f_Y(y) dy, which gives the expectation E[Y] — taken over (a, ∞) instead of over the whole line, and then renormalized.
>
> Let Y be that detour's quantity, with density f_Y, and let the event be that Y came in above some point a, the **point of truncation**. Discard the probability density below a. The area under what remains no longer integrates to one, so what remains is not a probability density; it integrates instead to the probability of the event,
>
> P(Y > a)  =  ∫ₐ^∞ f_Y(y) dy
>
> the missing share having gone with the part that was cut away. Renormalizing it back to one — dividing through by that same P(Y > a) — repairs it, and the result is the **conditional density** of Y given the event:
>
> f_Y(y | Y > a)  =  f_Y(y) / P(Y > a),   y > a
>
> This is an ordinary probability density again, though one that now depends on a as well as on f_Y's own mean and spread, and ordinary questions can be asked of it in the ordinary way. Its mean is called the **conditional expectation** of Y given the event — the average of Y over the scenarios in which the event occurred:
>
> E[Y | Y > a]  =  ∫ₐ^∞ y·f_Y(y) dy / P(Y > a)
>
> That is the expectation of the detour above with both changes applied at once: the range cut at a, the result renormalized. For a normal distribution f_Y all three come out in closed form, built from the same N(·) used everywhere else — which is why what follows can be written down rather than simulated. [Hull](#ref:hull) computes one on the way to the Black–Scholes formula.

The assignment event means the stock finished below the strike that was set at a fraction k of the price when the put was sold: S_τ < k·S₀. Divide through by S₀ and take logs, and the same event reads R < ln k, where R = ln(S_τ/S₀) is the put's own log return — normal, with mean (m − σ²/2)·τ_p and spread σ·√τ_p, by [eq:lognormal](#eq:lognormal). A lot's call strike is frozen at what it cost, K_c = k·S₀, and the depth becomes x₀ = ln(k·S₀/S_τ) = ln k − R, conditioned on R < ln k, with density

f(x₀)  =  φ( (ln k − x₀ − (m − σ²/2)·τ_p) / (σ·√τ_p) ) / ( σ·√τ_p · p\* ),   x₀ > 0    {#eq:x0-law}

where φ is the standard normal bell curve and the division by p\* is the detour's renormalization: the event being conditioned on is x₀ > 0 — the put assigning — so the point of truncation is x₀ = 0, and the probability of that event is p\* by construction of the strike dial. [The derivation](#drv:x0-law) carries the bell curve through both steps, the change of variable and the conditioning, and shows which factor came from which. Its mean is the conditional expectation of the detour, and for this density it has a [closed form](#drv:x0-mean):

E[x₀]  =  σ·√τ_p · ( N⁻¹(p\*)  +  φ(N⁻¹(p\*)) / p\* )    {#eq:x0-mean}

one period's move, scaled by a factor that depends on nothing but the dial. Notice what is missing from it: the drift m. It has not left the problem, only this formula — it is inside k\*, which [eq:kstar](#eq:kstar) places wherever it must to hold p\* fixed whatever the drift is. And that is exactly why it cannot come back: the world with the higher drift needs its strike nearer the money to keep the same one-in-five chance, but moving the strike does not change how far, in logs, a lot overshoots it *given that it got there*. So the real world and the market's pricing world, which differ only in drift, do not merely agree closely on this number; they agree exactly. For the Standard regime **E[x₀] ≈ 0.0155**: the mean assignment lands about **1.6% below its own strike**, against a median of **1.2%** — the same one-period move times another factor the dial alone sets, N⁻¹(p\*) − N⁻¹(p\*/2). The mean is the deeper of the two because this is a bell curve's tail: most assignments are shallow, and the occasional deep one carries the average out past the middle. Conservative entries land slightly shallower, E[x₀] ≈ 0.0131 against a median of 0.0101 — the further out the strike, the thinner the bell curve beyond it.

The form practitioners usually think in is not the depth below the strike but **d**, the drop from S₀ — the price the stock stood at when the put was sold, a full tenor earlier. Its average is

E[d | assignment]  =  1 − e^(m·τ_p) · N(−d₁) / N(−d₂),   d₁ = d₂ + σ·√τ_p    {#eq:d-mean}

giving **3.7%** for Standard and **4.6%** for Conservative. d and x₀ measure one fall from two places, and the conversion is one line: the fall from S₀ is the strike's own distance out of the money, followed by the depth below it.

S_τ / S₀  =  k\* · e^(−x₀)    {#eq:fall-split}

Take expectations of that — of e^(−x₀) — and [eq:d-mean](#eq:d-mean) is what comes out; [the derivation](#drv:d-mean) is three lines, and turns on a single Gaussian integral that recurs throughout the article. The drift comes back with the first factor and only with it — k\* is where it was hiding, and d includes that step where x₀ does not. Under the market's drift the figures are 3.8% and 4.7%, a tenth of a point deeper, because the strike is the only thing that moves between the two worlds and over one week it barely moves.

<a id="para:entry-shallower-than-intuition"></a>
One thing about E[x₀] deserves emphasis: it is **much smaller than intuition suggests**. A weekly put assigned is not a disaster in progress; it is a lot bought about 1.6% under a strike the operator chose on purpose. Whether 1.6% is easy or hard to work off is the question the rest of Part II answers — and the answer is not the comfortable one, because it turns out to have almost nothing to do with the 1.6%.

<a id="para:no-room-for-jumps"></a>
One limit on all of this. A lognormal has no room for big jumps: it is a model of continuous drift and diffusion, so the depth it derives describes the assignment that *drifts* below the strike, not the one that gaps below it on an earnings miss or a profit warning. An operator sizing for the worst case should not take E[d | assignment] as the worst case. [A volatility that moves](#para:gap-at-assignment) gives the model room for the jumps, and with it how often the gap is large. [The live-account section](#sec:live) measures how much of the average that tail carries.

<a id="para:entry-depth-figures"></a>
So, how deep? About **1.6% below the strike the operator chose** (a log depth, 1.5% as a price) and **3.7% below S₀, the price at which they chose it** — one event, measured against a strike the drift places and against an S₀ it does not. Both are multiples of one period's move σ·√τ_p: the first exactly, scaled by a factor the dial alone sets, and the second with a small correction for the drift, which reaches it through the strike. Turning the dial down to Conservative makes the first number *smaller* and the second *larger* — 1.3% and 4.6% — because a strike further out of the money is a longer fall to reach and a shallower overshoot once reached. All four describe the ordinary assignment, not the worst one.

## A caveat on exercise style

The probabilities this section computes are **terminal**: p\* and p_screen both ask where the stock stands *at expiration* and say nothing about the path it took to get there, and so does the call-away probability [the depth section](#sec:depth) builds. Listed equity options are American and may be exercised early, so the model is using European mathematics on American contracts. That is a real simplification and it is worth saying what it costs, on each leg separately, because the two legs are not alike. The short version: on the call leg it costs almost nothing, for a structural reason; on the put leg early exercise is neither rare nor negligible, but the relief it gives other put writers is one the wheel cannot collect.

**On the call leg the early-exercise premium does not reach us, and the reason is structural.** [Bakshi and Kapadia](#ref:bakshi-kapadia-2003-jod) measure that premium and put it at about **two volatility points** — a figure to take seriously, since [the returns section](#sec:returns) ends up measuring this strategy's whole advantage in volatility points too. It does not apply here, because their figure is measured on calls *near the money and close to expiry*, and that is exactly the object this strategy never sells: a lot's call strike is frozen at what the operator paid, and a lot only still exists while it is below that strike. Every call written here is written out of the money.

The one channel that could bite on the call leg is a lot that rises above its strike *mid-period*, with a dividend falling due before the call expires — the classic case, where a call is exercised the day before the stock goes ex-dividend, and the only moment at which [Merton](#ref:merton-1973) showed that exercising a call early can pay. That pays only when the call's remaining time value has fallen below the dividend about to be collected — at the running parameters, one quarterly instalment of the 2.5% yield, or 0.625% of the share price. Writing D for that dividend, the condition is

c_c(k, τ)  −  (1 − k)  ≤  D,   D = δ/4    {#eq:early-exercise-call}

where c_c(k, τ) is the call's price from [eq:bs-call](#eq:bs-call) and (1 − k) is the option's **intrinsic value**, what its holder collects by exercising it now. The difference between them is the **time value**, which exercising throws away — so the condition weighs what is given up against the dividend collected instead. Solving it at each τ gives how far above the strike the stock has to sit, and figure [fig:early-exercise-call](#fig:early-exercise-call) draws it across a four-week call:

![How far above its strike the stock must stand before exercising a four-week call early, to collect a quarterly dividend, beats holding it — by days left to expiry.](../figures/early-exercise-call.svg){#fig:early-exercise-call}

**The threshold defeats itself from both ends.** Early in the period, where an exercise would genuinely shorten the wait, it asks for 5.5% — the whole of one call period's typical move, σ·√τ_c — and it asks for it starting from a lot that was *below* its strike when the period began, so the real requirement is that move plus whatever depth the lot started at. Late in the period the threshold collapses toward nothing, but so does the prize: being exercised three days early rather than at expiry changes almost nothing, because the lot was leaving either way. Early exercise on this leg accelerates departures that were already going to happen. Omitting it is conservative, and this is the size of what is omitted.

**On the put leg early exercise is real, and it is the tenor that saves us.** It is genuinely common once the stock has fallen far enough: over fourteen years of six-month contracts, [Merton, Scholes and Gladstein](#ref:merton-scholes-gladstein-1982) found **a quarter** of puts written 10% out of the money were exercised before expiry — not while they were out of the money, which would be irrational, but after the stock had dropped through the strike and far enough below it that the interest earned on the strike proceeds beat the time value left. Their timing makes the rest of the argument: almost none of those exercises fell in the first two months of the contract, and four fifths came in the last two. Their warning is aimed squarely at models like this one: any simulation assuming puts are held to expiration "will systematically… overstate the returns to the writers of puts."

What it is worth on a *weekly* put is something this article can settle for itself. Exercising collects the put's intrinsic value in cash — the strike less the spot — and forfeits whatever time value is left; what makes collecting it *early* worth anything is the interest those proceeds then earn. That interest enters differently from the call's dividend. It is not a payment on the side but the discounting already inside c_p, since a European put pays its strike only at expiry, and deep enough in the money that discount drives the formula's own price below intrinsic. So the condition is [eq:early-exercise-call](#eq:early-exercise-call) with the dividend set to zero:

c_p(k, τ_p)  ≤  k − 1    {#eq:early-exercise-put}

k being greater than one here, since the put is in the money, so k − 1 is again its intrinsic value. What drives a put to that line is the interest on the strike over the tenor, r·τ_p, and over one week that is **0.096%** — almost nothing with which to buy the time value out. So the stock has to sit **6.7% below the strike** before a weekly put is worth exercising early: **8.8%** below the price it was written at, or **3.3** of one week's moves. The chance of ever touching that inside one tenor is **0.080%** — a touching probability rather than a closing one, since the holder may act on any day. That is an overstatement, and deliberately so: where exercising early is genuinely optimal the American put is worth exactly its intrinsic value and never less than the European one, so a test written on the European price fires wherever exercise is optimal and across a margin beyond it. The true threshold is deeper than 6.7%, which leaves the approximation leaning the same way as on the call leg. Against the quarter of six-month puts Merton, Scholes and Gladstein found exercised early, it is the short tenor — not anything structural about the wheel — that lets us dismiss early exercise on this leg as insignificant.[^eq-bs-put]

One thing not to carry across, for a reader who knows that literature. For Merton, Scholes and Gladstein early exercise functions as a *stop-loss*: the position closes, the proceeds sit in cash for the rest of the period, and the loss is truncated. **The wheel has no such exit.** Assignment here does not end the exposure; it converts a short put into a lot that then rides its own price path to its own barrier, which is the subject of the rest of Part II. So the loss-truncation that gives their put strategies a friendlier tail does not carry over here — and the European treatment is the right model of what we do, for a reason that has nothing to do with the American premium being small, though on this tenor it is small too.

One consequence for anyone who would rather price the American feature than assume it away: the same authors found that valuing an American put by put–call parity understates it, badly in periods of high interest rates. This article does not take that shortcut — its put formula is a direct one — but it is the natural shortcut to reach for, and it is a worse approximation than the European assumption it would be trying to repair.

There is also a path-versus-endpoint distinction — the stock may cross a strike mid-period and come back, which a terminal probability never sees. [The holding-time section](#sec:holding) turns that from a caveat into a quantity, because on the call leg the same effect has a name and a measurable size.

## What this section produced

Two numbers and a convention. At p\* = 20% on a weekly cadence a lot arrives about every five weeks, and it arrives about 1.6% below the strike the operator chose — 3.7% below the price at which they chose it. Both come off the dial alone: p\* fixes the strike by [eq:kstar](#eq:kstar), the strike fixes how often assignment happens, and the same dial fixes how far the stock has fallen when it does. There is one control here rather than three, which is why the article turns p\* and nothing else.

The convention is that every probability is computed at a single drift m — μ − δ for what happens, r − δ for what option prices imply — while premiums are computed from neither, being quotes. [The notation section](#sec:notation) states it for the whole article; this is where it had to be settled, because the assignment probability is the first quantity whose value depends on which of the two worlds is being asked.

What the next section changes is that the depth stops standing still. x₀ is where a lot starts, not where it stays: the stock keeps moving and the strike it is measured against does not, so the distance between them is a quantity with a life of its own. [The depth section](#sec:depth) makes it the state variable of the whole model.

[^eq-normal]: The figures for [eq:normal](#eq:normal) are computed on this section's own log return, and four of them are checks rather than readings: the density integrated over the whole line must come to one, the same density weighted by y must integrate back to μ_Y, the probability below the strike must agree whether it is integrated directly or standardized and read off N, and N must invert N⁻¹.

[^eq-wait]: The simulated columns behind [eq:wait](#eq:wait) walk the price path and re-strike a put each period, so they check [eq:kstar](#eq:kstar) end to end rather than re-drawing the distribution the formula already describes. They do not test the independence assumed above, which no simulation of this model could.

[^eq-x0-def]: The median beside E[x₀] is σ·√τ_p·(N⁻¹(p\*) − N⁻¹(p\*/2)), printed at every case. Three of the lines computed here are checks rather than readings. [eq:x0-law](#eq:x0-law) integrated over x₀ > 0 must come to one, which is the detour's division by p\* and the only thing that tests it — the mean and the density readings all come from the same expression, so a wrong divisor would move them together and still look consistent. [eq:x0-mean](#eq:x0-mean), which carries no drift, is differenced against the same mean computed through the actual strike and the actual drift: that the two agree is what "exactly" above rests on. And [eq:fall-split](#eq:fall-split)'s depth factor is multiplied by k\* and differenced against [eq:d-mean](#eq:d-mean), which reaches the same quantity through d₁ and d₂ instead. That factor is printed to eight decimals because the two worlds return it identically — the drift is in k\*, and nowhere else in the fall.


[^eq-bs-put]: [The pricing script](#repro:entry-pricing) is the one to reach for when trying parameters of your own: it prints which volatility each line used, checks the put's delta against a numerical derivative of its own price rather than against another formula, and asserts put–call parity at every case. It also draws the early-exercise threshold of figure [fig:early-exercise-call](#fig:early-exercise-call), at whatever dividend, volatility and rate a reader passes rather than only at the article's.
