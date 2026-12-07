# Returns and Capital {#sec:returns}

What does the wheel earn, and on how much money? All quantities below are per unit of the current share price, so "capital of 11.52" means eleven and a half times what one share costs today, and an income of 0.78 means just over three quarters of a share price per year.

## What comes in

Take the Standard regime at a thirty-year horizon, which by [the inventory section](#para:inventory-window-average) means 11.33 lots held on average. Cash arrives from four places:

    put premiums      0.1591 per year     one put a week, at 0.31% each
    call premiums     0.3716 per year     11.33 lots, each selling a call every four weeks
    dividends         0.2407 per year     δ_net on 11.33 lots at today's price
    interest          0.0114 per year     r on the put's collateral, and on each premium until its option expires
    ------------------------------------
    Track A income    0.7827 per year    {#eq:income}

Just over three quarters of a share price per year, in cash, realized. It is an impressive-looking number, and it is the number that makes this strategy popular. Note also what the composition says: **the calls out-earn the puts more than two to one**, and the dividends out-earn the puts as well. The strategy is named after selling puts, but by the time it is running at scale, put premium is the smallest of the three sources its trades produce. The fourth, interest, is the account's own cash at work: r on the collateral behind the live put, 0.0098 a year, and on the premiums waiting for their options to expire, 0.0016.

The number is also, on its own, meaningless. It says nothing until we ask what had to be tied up to earn it.

## What is tied up

Two different quantities can be called "the capital", and choosing between them decides the answer.

**Cost basis.** Each lot cost its strike, less the premium of the put that delivered it. That strike is the lot's frozen call strike K_c, and against today's price it is K_c/S = e^x by [eq:depth-def](#eq:depth-def): a lot at depth x cost e^x of today's share prices. Summed over the 11.33 lots, the bases come to 17.91 — 1.58 share prices a lot on average — and the margin on the live put brings the total to **18.10**. This is the number a spreadsheet of purchases produces, and it is what practitioners usually mean by "capital deployed".

<a id="para:capital-market-value"></a>
**Market value.** Those same shares would sell today for what the market pays, which is one share price a lot whatever the lot cost: 11.33 share prices. The same margin on the live put brings the total to **11.52**.

The margin is in both totals, so the gap between them — 6.6 share prices, or 0.58 a lot — belongs to the lots alone: it is the accumulated paper loss on the standing inventory. It is large because a lot's cost grows exponentially with its depth, which hands the deep lots most of it: those more than 50 log-points down are 28% of the book by [the inventory section](#para:census-thirty-years)'s census, and account for 73% of the gap.

The right choice for measuring *return* is market value, and the reason is worth stating carefully because the other choice is so tempting. Capital committed means capital that could otherwise be doing something else. A share bought at 100 and now worth 60 does not commit 100 to the strategy; it commits 60, because 60 is what selling it would release. The other 40 is gone — it is a loss that has already happened, not an ongoing commitment. Charging opportunity cost on it counts the same loss twice: once when the price fell, and again every year afterwards.

This is also what [the strategy section](#sec:strategy) promised — Track B was defined as capital at market prices — and it is the definition that survives the consistency test in [the verification section](#sec:verification), which the cost-basis version fails.

In symbols, the capital a return is measured against has two terms: γ_p·k, the margin standing behind the one live put — the broker's fraction γ_p of its strike k — and E[I], the inventory at one share price a lot:

E[Capital]  =  γ_p·k  +  E[I]    {#eq:capital}

At thirty years that is the 11.52 above, and it is the denominator of every return in this section. The next subsection turns to the numerator.

## What Track A leaves out

Track A, the cash ledger of [the strategy section](#para:track-a), books premiums, dividends and the interest its cash earns as income and treats buying and selling a lot as swapping cash for shares at the strike, so neither assignment nor call-away registers as a gain or a loss. It is what a brokerage statement shows, and its 0.78 is the obvious candidate for the numerator. A strategy built from short options is exactly where such a number should not be taken on trust. [Goetzmann and colleagues](#ref:goetzmann-et-al-2007) show that the standard summary statistics of investment performance can be *manufactured* by option-writing overlays of this kind — that a strategy can be built to score well on them without earning anything — and characterize the measures that cannot be gamed this way. A cash yield is cruder than any of those statistics, since it does not mark the position to market at all.

Cash accounting is internally consistent, but it is not a return, because two real economic events pass through it without leaving a trace.

**The mark loss at acquisition.** A lot is bought at the strike while the market offers less. That difference is a loss the moment it happens. Track A calls it "acquisition at the operator's chosen basis" and books nothing. Each arrival pays K for something worth S′, a loss of K − S′, and like every flow in this ledger it is measured against the money the trade started from: the price S the put was sold at. Since S′ = S·(1 − d), with d the fall from the sale price, the loss per unit of S is k\* − (1 − d), and at λ arrivals a year

L_acq  =  λ · E[ (K − S′) / S ]  =  λ · ( k\* − 1 + E[d] )  =  **0.1553** per year    {#eq:mark-loss}

the average fall E[d] being [eq:d-mean](#eq:d-mean)'s.

<a id="para:discount-priced"></a>
**This is the answer to the slogan [the introduction](#sec:introduction) declined to argue with.** *Assignment just means buying a good company at a discount* — and there is a discount: the strike is set 2.3% below the price on the day the put is sold, so the shares are bought for less than they cost when the trade was placed. What the slogan leaves out is when the purchase happens. A put is assigned only if the price has fallen below the strike by expiry, so on the day the operator buys, the strike is above the market — by 1.5% of the price the put was sold at, on average — and the number above is that overpayment, summed over every assignment and booked on the day it happens rather than deferred into a cost basis nobody marks. A sixth of a share price a year, on this book, is not a rounding on the way to owning something cheaply; it is comparable to the entire put premium the strategy collects. [Israelov and Nielsen](#ref:israelov-nielsen-2014) call the slogan a sleight of hand for the same reason: the put obliges its seller to buy "at a time when that price is unfavorable", and "the initial stock price is irrelevant." The strike was chosen; the price was not.

**The upside surrendered at call-away.** When a lot is called away, the shares are delivered at the strike while the market is *above* the strike — that is precisely why the call was exercised. The operator hands over something worth more than what they receive. Track A sees an exit at the same price as the entry and books nothing. A lot leaves once, at the first call expiry that finds the price at or above its strike — after J periods, in [the holding-time section](#sec:holding)'s notation — and stands then at a depth x_J ≤ 0: it delivers a share worth S_T, the price at that expiry, for its strike K. Measured against the price S the lot's last call was sold at, the upside it gives up is (S_T − K)/S, and at λ arrivals a year

L_call  =  λ · E[ (S_T − K) / S ]  =  **0.3891** per year    {#eq:giveaway}

The average runs over every way a lot's price can reach that one exit, and the model takes it a call period at a time: the chance a lot is still held at period j and called at its end, times what it gives up when it is, summed over j. To first order the cost is −x_J, the overshoot of [eq:wald-holding](#eq:wald-holding), how far past its strike a lot stands on the first day it is allowed to leave, so this is the call-grid tax again, paid in price rather than in time: 3.9% of a share price for each lot called away. That is more than twice the put premiums, and it will turn out to be the largest negative term in the whole ledger. That ranking is not peculiar to this model: [Hill and colleagues](#ref:hill-et-al-2006), decomposing the returns of a fixed-strike covered-call programme into its component parts, likewise found that *"the cost of exercise ate away the largest proportion of the excess returns."*

Against those, one real gain is also invisible to Track A: the **appreciation of shares held**, which is simply the inventory drifting at the price's own rate, E[I]·m — for 11.33 lots at m = 4.5%, **0.5097** a year.

Add all three, at the thirty-year horizon the section has used so far:

    appreciation of held shares    +0.5097
    mark loss at acquisition       −0.1553
    upside surrendered             −0.3891
    -------------------------------------
    net                            −0.0347

The gain Track A ignores and the two costs it ignores nearly cancel. That is a property of the horizon, not of the strategy, and figure [fig:hidden-terms](#fig:hidden-terms) shows it. The two costs arrive at almost their full rate within a few years — every lot takes its mark loss the day it is assigned, and the fast lots are called away within weeks — while the gain accrues on whatever is held, and so grows only as the book does. At five years the costs are twice the gain and the net is −0.27 a year; the curves meet at about thirty-seven years; by fifty the gain is ahead.

![What Track A does not see: the appreciation of held shares against the mark loss and the upside surrendered, each averaged over the first t years.](../figures/hidden-terms.svg){#fig:hidden-terms}

Only where the curves meet do the cash ledger and the economic one agree, so everywhere else the economic profit has to be assembled in full:

E[Π]  =  Track A income  +  E[I]·m  −  L_acq  −  L_call    {#eq:econ-pnl}

At thirty years that is Track A's 0.7827 less the 0.0347 above: 0.7481 a year. What remains is the comparison [the strategy section](#eq:excess-return) set up: charge the capital of [eq:capital](#eq:capital) the risk-free rate it could have earned elsewhere — Track C — and divide what is left by that capital.

**True excess return  =  ( E[Π] − r · E[Capital] ) / E[Capital]  =  (0.7481 − 0.05 × 11.522) / 11.522  =  +1.49% per year**    {#eq:excess}

The wheel earns 1.49 points a year more than the risk-free rate on the capital it ties up — at thirty years, for the figure depends on the horizon. Worked the same way it is 1.38% at five years, 1.43% at ten and 1.53% at a hundred: it rises as the book ages. A lot is a share with a call sold against it, and the call gives away part of what the share would earn — a large part while the price sits near the strike, almost none once the price has fallen well below it, where the call is unlikely ever to pay. A young book is mostly lots near their strikes; an old one holds more lots sunk deep, whose calls no longer offset their shares, so more of its capital earns what the stock earns. The benchmark subsection below makes that exact. Track A's reading moves the other way: at five years the three hidden terms take 0.27 a year off its 0.62, and its cash measured against market-value capital reports +6.1%, meeting the economic figure only near thirty-seven years. The next subsection sets the horizons side by side, together with what an operator's own records would show.

## The two ledgers, side by side

Two ledgers have now been built for the same book: the economic one, which marks every lot at today's price, and Track A's cash, which is what a brokerage statement adds up to. The table sets them side by side for both regimes at three horizons, each column an average over the first five, ten or thirty years, as in [the inventory section](#para:inventory-window-average). The top four rows are the book and what it ties up. The lots held are E[I] of [eq:little-finite](#eq:little-finite), averaged over the window. The capital they commit is counted two ways: at market value by [eq:capital](#eq:capital), and at cost basis, where each lot counts at what it cost, e^x of today's price by [eq:depth-def](#eq:depth-def). The equity the account must actually hold is γ_p·k + γ_s·E[I]. The bottom three rows are returns over the risk-free rate, each differing from the one above it in one respect: the economic one of [eq:excess](#eq:excess) on market value, Track A's income of [eq:income](#eq:income) on the same market value, and Track A's income on cost basis.

| | 5 y | 10 y | 30 y |
|---|---|---|---|
| *Standard regime, p\* = 20%* | | | |
| lots held | 5.38 | 7.35 | 11.33 |
| capital, market value | 5.58 | 7.55 | 11.52 |
| capital, cost basis | 6.66 | 9.77 | 18.10 |
| equity required, at portfolio margin | 1.54 | 2.03 | 3.03 |
| **true excess return** | **+1.38%** | **+1.43%** | **+1.49%** |
| cash income on market value | +6.15% | +4.02% | +1.79% |
| cash income on cost basis | +4.34% | +1.97% | −0.68% |
| *Conservative regime, p\* = 10%* | | | |
| lots held | 2.61 | 3.55 | 5.46 |
| capital, market value | 2.80 | 3.74 | 5.65 |
| capital, cost basis | 3.32 | 4.82 | 8.82 |
| equity required, at portfolio margin | 0.85 | 1.08 | 1.56 |
| **true excess return** | **+1.32%** | **+1.39%** | **+1.46%** |
| cash income on market value | +5.86% | +3.87% | +1.75% |
| cash income on cost basis | +4.15% | +1.89% | −0.68% |

The true excess return rises with the horizon in both regimes, for the reason the previous subsection gave: Standard's from 1.38% to 1.49%, Conservative's from 1.32% to 1.46%. What it should be measured against is the next subsection's question, and why Conservative trails Standard, by less the longer the book runs, is answered under the Conservative regime further down.

The cash-on-cost-basis line does something else entirely, and it is worth understanding because **it is what an operator's own records will show them**. Early on it is spectacular — a strategy apparently earning 4.3% over T-bills. Then it decays, crosses zero a little after year twenty, and keeps falling, while the economic return rises; figure [fig:two-ledgers](#fig:two-ledgers) draws all three lines. The cash-on-market-value row — the same cash, measured against market value instead of cost — separates the two things wrong with the cash-on-cost line. At five years nearly all of the error is in the numerator: cash on market value reads 6.1% against an economic 1.4%, for the reason the previous subsection gave, and cost basis takes back only 1.8 points of it. By thirty years the numerator has nearly come right — cash on market value reads 1.8% against an economic 1.5% — and most of the error is the denominator: cost basis has inflated to 1.57 times market value as deep lots accumulated, and dividing by it turns 1.8% into −0.7%. An operator watching this happen will conclude the strategy has stopped working. It has not; the measurement was wrong at both ends, too flattering at the start and too damning later, and for a different reason at each.

![The two-ledger table's three returns in the Standard regime, each averaged over the first t years: the economic return, and Track A's cash measured against market value and against cost basis.](../figures/two-ledgers.svg){#fig:two-ledgers}

**The equity row is not a rival to the two capital rows.** An operator does not have to *have* 11.52 in order to hold 11.52, because a broker will lend against held shares. At portfolio margin, γ_s = 0.25, the operator must keep a quarter of the shares' market value in the account, plus the whole margin behind the live put, which the broker does not lend against at all: **3.03** at thirty years in the Standard regime. Because the put's margin is posted in full, the equity required is a little over a quarter of the market-value capital — 26% of Standard's at thirty years, and up to 30% of Conservative's at five, where the same margin stands beside a smaller book. An operator who secures the put with its whole strike in cash rather than the broker's fifth of it commits more capital to the same trades: the extra cash earns r and is charged r, so the wheel makes the same dollars, spread over more capital — 1.21% rather than 1.38% at five years, 1.40% rather than 1.49% at thirty. It is a second ledger line rather than a third measure of capital: it answers "what must be *in* the account?", where the two capital rows answer "what is committed?". A return is not divided by it, because the resulting number is a fact about financing rather than about the strategy; the subsection on leverage below works out what happens to an operator who tries, and what the borrowing itself costs. How much of the wheel a given balance can run — the question the equity row does answer — is worked out in [the constrained section](#sec:constrained).

Of the table's three returns, then, only the first measures the strategy. The other two are what an operator's own records produce: cash on market value agrees with it only near thirty-seven years, and cash on cost basis is too flattering early and too damning late, for a different reason at each end. The equity row is not a return at all but the money the account must hold. What remains is one figure per regime and horizon — 1.49% a year over the risk-free rate at thirty years in the Standard regime, a little less in the Conservative and less again over shorter horizons — and whether that is a good result depends on what it is set against, which is the next subsection's question.

## The benchmark that matters

The 1.49% is measured against T-bills, and T-bills are the wrong comparison. This strategy keeps almost all of its capital in shares — 98% at the thirty-year mark — so the question an operator actually faces is not whether it beats cash but whether it beats putting the same money in **the stock**.

Buying and holding the same stock earns μ − r − w·δ = **+1.625%** over the risk-free rate: its 7% expected return, less the 5% risk-free rate and the withholding tax w = 15% takes from its 2.5% dividend. Not all of the wheel's capital is in shares, though — the rest is the margin standing behind the live put. Held in the same proportion, 96.5% in the stock at five years and 98.3% at thirty with the rest in cash earning r, buy-and-hold earns:

| Standard regime | 5 y | 10 y | 30 y |
|---|---|---|---|
| the wheel | +1.38% | +1.43% | +1.49% |
| the same capital in the stock | +1.57% | +1.58% | +1.60% |
| **difference** | **−0.19%** | **−0.15%** | **−0.11%** |

At fair option prices, then, the wheel earns less than the same money in the stock: a tenth of a point a year at thirty years, a fifth of a point at five. The options are not what costs it; the exposure is. A lot is a share with a call sold against it, and the call takes back part of the share's exposure to the stock — about half of it while the price sits near the strike, almost none once the price has fallen well below it. The one live put works the other way, adding a little exposure the shares do not carry. The book as a whole is therefore a smaller position in the stock than the shares it holds.

> **Detour: delta, and what an option is expected to earn.** An option's *delta* — the number [the entry section](#sec:entry) noted a broker's screen displays — is how far its price moves when the share's price moves by one: about a half for a call struck at the money, close to zero for one far out of the money, close to one for one deep in it ([Hull](#ref:hull)). For a call with τ left to run it is Δ = e^(−δ·τ)·N(d₁), with d₁ the argument of [eq:bs-call](#eq:bs-call) and δ the dividend yield. Delta is also how options are priced: Δ shares, with the rest of the option's value held in cash, move with the option over the next instant, so the option must earn what that mix earns, or one could be sold against the other for a riskless profit. Over that instant, then, an option's expected gain above the risk-free rate is its delta times the share's:
>
> E[dV] − r·V·dt  =  Δ · (μ − r) · S · dt    {#eq:delta-return}
>
> with V the option's value and μ the share's expected return, dividends included. A share with a call sold against it carries one share less the call's delta, and a short put carries the put's delta as a long position, so the sum over a book is the number of shares it behaves like. Delta does not stand still over an option's life, though: it moves with the price and with the time left. The exposure an option carries is its delta averaged over that life,
>
> Δ̄  =  (1/τ) · ∫₀^τ e^(r·(τ−t)) · E[ Δ_t · S_t ] dt  /  S₀    {#eq:life-delta}
>
> the factor e^(r·(τ−t)) carrying each moment's gain to expiry. Summing [eq:delta-return](#eq:delta-return) over the life, what the option earns above the risk-free rate is Δ̄·(μ − r)·τ of the price it was sold at. Delta is therefore the size of the stock position a book is equivalent to, as far as expected return goes; risk is another matter, taken up in the next subsection.

Counted by delta, each option's averaged over its life by [eq:life-delta](#eq:life-delta), the book carries less exposure than its capital. At five years 96.5% of the capital is in shares and the other 3.5% is the collateral behind the live put. The calls take 12.9 points of the shares' exposure away and the put adds 3.5 back, leaving **87.1%**. At thirty, 98.3% in shares less 6.9 plus 1.7 leaves **93.0%**. Against the stock scaled to that exposure instead, the shortfall of the first table — 0.19 points a year at five years, 0.11 at thirty — all but closes:

| Standard regime | 5 y | 10 y | 30 y |
|---|---|---|---|
| the stock, scaled to the book's delta | +1.42% | +1.46% | +1.51% |
| the wheel, minus it | −0.035% | −0.028% | −0.020% |

What is left is exactly the withholding tax on the dividends of the shares the book holds beyond the exposure it carries: 15% of the 2.5% dividend, on the 9.4 points of capital between them at five years — 3.5 basis points — and on 5.3 points at thirty, 2.0. The put's part of the exposure pays none, since it holds no shares. The usual shortcut takes each option's delta at the moment it is sold, the figure a broker's screen shows. It puts the book at 87.4% and 93.2%, a little higher, because a call's delta moves over its life — with the price and with the time left — and on this book averages slightly above its value at sale. Counted that way, the gap reads under half a basis point wider at five years and a quarter of one at thirty.

<a id="para:smaller-position-in-the-stock"></a>
**At fair option prices the wheel is economically a smaller position in the stock.** Per unit of the exposure it actually carries it earns what the stock earns, short only of the tax withheld on the dividends of the shares it holds beyond that exposure. Its calls sell part of the shares' exposure away at a fair price and its put buys a little back, also at a fair price, and the shortfall against the same capital in the stock is exactly the return on the exposure given up: 9.4 points of capital at the stock's full 2 points over the risk-free rate — the withholding on those shares is paid either way — which is 0.19 a year at five years, and 5.3 points, 0.11, at thirty.

No-arbitrage predicts the shape of this result before any of the machinery is built. Selling a fairly priced option is a fairly priced transaction; doing it repeatedly, in a loop, with inventory, is still a fairly priced transaction, so the book can earn only what the exposure it carries earns. What no-arbitrage cannot say is how much exposure that is. The 87% of the capital at five years and 93% at thirty come from the depth walk and its census, and they are what set the shortfall against the stock. **The 0.78 of a share price per year that Track A reports is not income the strategy generates. Most of it is the risk-free rate the capital would have earned anyway, and the rest is the stock's own premium on the exposure the book carries, relabelled — and while the book is young, part of it is the operator's own capital handed back in instalments.**

The per-lot accounts make the same point in miniature: over its lifetime a lot collects **3.73%** of a share price in call premiums, and 0.01% more in interest on them while each call runs, and surrenders **3.91%** in upside at call-away. The covered-call leg, the part that feels most like free income, costs a lot 0.16% of a share price over its life: exactly the stock's premium on the exposure its calls hand over, by [eq:delta-return](#eq:delta-return).

Nor is this only what the present model finds. [Israelov and Nielsen](#ref:israelov-nielsen-2014) arrive at the same conclusion by a decomposition close to the one above — splitting a covered call into an ordinary equity position plus a short-volatility position — and state it almost in these words. In their worked example, priced so that implied volatility matches the volatility that follows, *"even though the annual collected option premium is 22.1% of net asset value, there would be zero compensation for shorting volatility,"* leaving a programme *"no different from what would have been earned by simply reducing the index position size by 51%."* Their 51% is the call's delta on the day it is sold, the shortcut above; averaged over the call's month by [eq:life-delta](#eq:life-delta), it is 53%.[^in-life-delta] Different instrument, different accounting, different decade; same answer.

So the benchmark that matters gives a plain answer. At fair option prices the wheel trails the same money in the stock, by a fifth of a point a year at five years and a tenth at thirty, and the whole of the shortfall is the exposure its calls sell, net of what its put buys back. Per unit of the exposure it keeps it earns what the stock earns, less the withholding on the shares it holds beyond that exposure. No-arbitrage fixes that shape; the machinery supplies the size — the book's delta, 87% to 93% of its capital — and with it everything else that decides whether the strategy can be run: how much capital it needs, how long that capital stays committed, how large the inventory grows, and when the whole thing stops resolving. What the comparison leaves out is how that delta behaves. An average of 93% is not 93% in every market, and a smaller position in the stock need not be a smaller risk. The next subsection asks how the book's exposure moves when the price does.

## Less exposed on average, more exposed in a fall

How much of a move in the stock a position takes is its beta, and for this book the answer depends on which way the stock moves.

> **Beta, up and down.** A position's beta is how much of the market's move it takes: beta 1 means a 10% fall in the stock costs 10%, beta 0.5 means it costs 5%. It is measured as a slope: plot the position's return over each period against the stock's, one point per period, and fit the straight line that passes closest to the points in the least-squares sense. Its slope is Cov(R, R_S) / Var(R_S), with R_S the stock's return over a period and R the position's. The *variance* Var(R_S) is how widely the stock's return spreads: the average squared distance of R_S from its own average. The *covariance* Cov(R, R_S) is the average of the two returns' distances from their averages, multiplied together, and it is large when they move together. A single number assumes the position responds the same way in both directions, which is exactly what an option position does not do. Splitting it — fitting one line to the periods in which the stock rose and another to those in which it fell — is standard practice for option strategies:
>
> β_up  =  Cov(R, R_S | R_S > 0) / Var(R_S | R_S > 0)        β_down  =  Cov(R, R_S | R_S < 0) / Var(R_S | R_S < 0)    {#eq:split-beta}
>
> where "| R_S > 0" means that every average in the formula, the ones the distances are measured from included, is taken over the rising periods alone.

Measured by [eq:split-beta](#eq:split-beta) over one call period, with R a lot's return per unit of its market value — the share it holds, less what its call pays at expiry, plus the premium the call was sold for — and each depth weighted by the census, the shares the operator holds have an **up-beta of 0.83 and a down-beta of exactly 1.00**.

That second number is not a rounding. It is exact in every configuration of this model, for a reason visible in one line: a lot still in inventory is a lot below its call strike, and below its strike a covered call is *pure stock*. The call expires worthless, the share falls the whole way, and nothing about having sold the call changes it. **Covered calls do not provide downside protection.** The premium is a cushion, but it is one period's premium against the entire decline, and at one volatility it is the same however far the stock falls: it lifts the line [eq:split-beta](#eq:split-beta) fits without changing its slope. Downside protection is one of the eight myths [Israelov and Nielsen](#ref:israelov-nielsen-2014) take apart.

**And inventory is not the whole book.** The book is everything the account holds a position in: the lots, each with the call written against it, and the one live put, which is no lot because nothing has been bought yet. The operator is short that put, and it loses when the stock falls — so the total position is more than fully exposed on the downside. How far more is a question about the book's exposure, counted by delta as above: a lot is one share less its call's delta, the short put carries its own delta as a long position, and their sum divided by the capital is how much of the capital's worth of stock the book behaves like. Move the price instantly by a fraction s, every strike staying where it was frozen, and with prices in units of today's the book's exposure becomes

exposure(s)  =  [ E[I] · ∫ ρ(x; H) · ( 1 − e^(−δ·τ_c)·N(d₁) ) dx  +  e^(−δ·τ_p)·N(−d₁′) ]  /  E[Capital]    {#eq:book-exposure}

Here the E[I] lots, the capital of [eq:capital](#eq:capital) and the census ρ(x; H) of [eq:census-finite](#eq:census-finite), which spreads one unit of weight over depth, are all the book's averaged over its first H years. d₁ is [eq:bs-call](#eq:bs-call)'s with k = e^x/(1 + s) and τ = τ_c, the strike of a lot at depth x against the moved price; d₁′ is [eq:bs-put](#eq:bs-put)'s with k/(1 + s) in place of k. Each option is taken at its delta on the day it is sold, the shortcut described above, so the undisturbed book reads the 0.932 and 0.874 found above, at thirty years and at five:

![The book's exposure per unit of capital against an instantaneous change in the share price, every strike held where it was frozen, averaged over the first thirty years (solid) and the first five (dotted): the whole book, and the shares held with their calls. The gap between the two is the short put.](../figures/book-exposure.svg){#fig:book-exposure}

**The wheel is more exposed to a fall than the stock is, and less exposed to a rise.** After a fall every call is far out of the money, so the shares with their calls are plain stock again, 0.98 of the capital, the part of it in shares. Everything above one is the put, now deep in the money and carrying a share's exposure on its own. The young book is more lopsided both ways: its one put weighs more against a smaller capital, 1.14 after a 20% fall against 1.07, and its lots sit just under their strikes, so a rally takes their exposure away faster.

The slope of [fig:book-exposure](#fig:book-exposure) is the more interesting part: it is the position *changing character as prices move*. As the stock falls, every frozen call slides further out of the money and each lot reverts toward being plain stock; as it rises, the calls come alive and the exposure drains away. The strategy therefore buys exposure into declines and sheds it into rallies, automatically and without anyone deciding to. [Israelov and Nielsen](#ref:israelov-nielsen-2015) name this **equity reversal** and attribute about a quarter of a covered call's total risk to it, at a Sharpe ratio near 0.10 — a real risk that is paid almost nothing. The model pays it nothing at all, and says why: in the price process assumed here a share's next move does not depend on its last, so exposure added after a fall earns no more per unit than exposure held all along, and the book is paid only for its average exposure, the delta counted above. The timing is risk taken on for no reward, and not only in the model: [Israelov, Klein and Tummala](#ref:israelov-covering-the-world) split covered calls on eleven national equity indexes the same way and find the timing component's average return statistically indistinguishable from zero in all eleven, though it carries about a quarter of the risk.

Which lever controls the gap between the two betas? Not the strike dial: at the Conservative setting the up-beta moves from 0.828 to 0.823. It is **n**, the clock ratio: the number of put periods a call is written across.

| calls written every… | week (n = 1) | four weeks (n = 4) | quarter (n = 13) |
|---|---|---|---|
| up-beta | 0.93 | 0.83 | 0.68 |

That is [the holding-time section](#sec:holding)'s call-grid tax arriving a second time. There, freezing a strike for four weeks while puts are written weekly cost holding time; here the same freeze costs *upside*, and for the same reason — the longer a strike stays fixed, the further the stock can run away from it before anyone resets. One lever, two consequences. Higher volatility, counter-intuitively, *reduces* the asymmetry: at σ = 30% the up-beta rises to 0.87, because lots run deeper and their calls sit further out of the money.

## Published betas come from a world where volatility moves

A beta belongs to a position and to the period it is measured over. The 0.83 and 1.00 above are this book's: a lot's return across one call period, every lot weighted by the census, in a market whose volatility is the single σ this model assumes. A covered-call beta in the literature belongs to another position — an index that writes one call a month on the whole market — measured over other periods, in a market whose volatility rose and fell from month to month. Each of these differences moves the number.

The covered-call betas usually quoted are for the Cboe S&P 500 BuyWrite Index, BXM, which holds the S&P 500 and on each option expiration date writes against it a one-month at-the-money call, held until it expires. Over March 1996 to December 2014, with returns measured over 21-day windows and a new window starting every day, [Israelov and Nielsen](#ref:israelov-nielsen-2015) put its beta at **0.62**, its up-beta at **0.46** and its down-beta at **0.85**. These are not constants of the strategy. [The same authors' earlier paper](#ref:israelov-nielsen-2014) gives 0.67, 0.63 and 0.78 for July 1986 to December 2013, on a measurement period it does not state, and [Israelov, Klein and Tummala](#ref:israelov-covering-the-world), running the same construction on eleven national indexes to September 2015, find up-betas from 0.35 to 0.60 and down-betas from 0.81 to 0.95. In every one of them the up-beta sits well below the down-beta, and well below this book's 0.83.

Run BXM's construction through this model — the stock held, a one-month at-the-money call written on it every 21 trading days and held to expiry, at the running example's σ of 20% — and the gap opens at once. Measured as this section measures its book, over each option's life, the up-beta is **zero**, and exactly so: whatever the stock does above the strike belongs to the call's buyer, so every rise to expiry returns the same premium, and the line fitted on that side is flat. The down-beta is 1.025, a little above one because the return is on what the position cost, the share less the premium received. Measured as the published figures are, over 21-day windows starting every day, most windows begin partway through one call's life and end partway through the next, which blurs the kink at the strike: the up-beta rises to **0.17**, the down-beta falls to **0.83** and the plain beta is **0.47**. The down-beta now sits beside the published 0.85. The up-beta is not much more than a third of the published 0.46, and the constant-σ variants do not close the gap: a strike 2% above spot leaves a sliver of each rise unsold and reaches 0.29 while pushing the down-beta to 0.91, and pricing the calls at an implied volatility 20% above the realized one adds a hundredth.[^bxm-model]

The difference is the premium. Within one call's life it is a fixed amount, settled on the day of sale and received whatever happens next, so it lifts the line fitted to that call's outcomes without tilting it — which is why, at one volatility, the up-beta over a call's life is zero however many calls are pooled. In a market whose volatility moves, the premium changes from one call to the next. A call sold in a calm month fetches a small premium, and calm months bring small moves; a call sold in a turbulent month fetches a large one, and turbulent months bring large moves. Pool the months, and large moves arrive with large premiums. On the rising side that tilts the line upward, since the larger rises are, more often than not, the ones paid more; on the falling side the larger premium cushions the larger fall, and pulls the down-beta below one. And volatility tends to rise while the market falls and subside while it rises, which finance calls the *leverage effect* — a name unrelated to the borrowing of the next subsection. A large fall then often begins in a calm month, with a small premium already fixed, and a large rise in a turbulent one, with a large premium, so the pairing is strongest on the way up.

What closes most of the gap is volatility that moves as the market's does. The S&P 500's has moved a great deal. Measured month by month from [its daily closes since 1988](#ref:sp500tr), a typical month's volatility lies within a factor of 1.6 of its usual level, up or down; a turbulent month tends to be followed by another, one month's volatility correlating 0.64 with the next's; and volatility rises in falls, a month's return correlating −0.43 with that month's change in volatility. Give the model a volatility that moves the same way around the running example's 20%, and write each call at the volatility of the day it is sold. On 21-day windows the buy-write's up-beta becomes **0.38**, its down-beta **0.83** and its beta **0.60**, against the published 0.46, 0.85 and 0.62. More than half of that rise in the up-beta comes from the leverage effect: without it, the up-beta is 0.25. Pricing the calls with σ_IV 20% above σ, a volatility risk premium, takes the up-beta to 0.43 and the down-beta to 0.81. [The verification section](#sec:verification) repeats the comparison on the index's own history.[^sv-swings]

This book's own betas move too, and not as the buy-write's do. The analytic model holds σ fixed; a simulation need not, and with the average variance held at the running example's, so that the price's long-run drift and spread are unchanged, it measures the book under the S&P 500's swings. Without the leverage effect the up-beta falls, from 0.83 to 0.80; with it, it rises to 0.88. The premium does not decide which: leave it out of a lot's return and the up-beta is 0.78 and 0.86, so the pairing described above adds about 0.02 either way. The cap at the strike decides it. A lot gains only as far as its strike, so its up-beta depends on how far the rises reach. Without the leverage effect, moving volatility brings the occasional large rally in a turbulent month — the spread of a four-week rise grows from 0.036 to 0.041 — which carries far past the strikes and flattens the fitted line; with it, rallies come as volatility subsides, the spread shrinks to 0.034, and the line steepens. Moving volatility also leaves a larger share of the book just below its strikes, where a modest rise caps it — 9 to 10% of call periods begin within 2% of the strike, against 8% at one volatility — and that pulls the up-beta down whichever way the rises go. Without the leverage effect the share grows because lots enter shallower: volatility spends most of its time below its 20% average, and a lot lands only as far below its strike as the week's volatility carries the price. With it, the share grows because the book holds fewer lots in all. The fall that assigns a lot also raises volatility, by 30% on average, so the lot meets turbulent weeks from a depth set in a calmer one, and more leave at their first call expiry — 47% against 41% at one volatility.

The down-beta is no longer exactly one: 0.976 without the leverage effect, 0.988 with it. That is the premium again. At one volatility it was a level, lifting the fitted line without tilting it; with volatility moving it is larger in the turbulent periods that bring the large falls, and so cushions a large fall more than a small one. Below its strike a lot is still pure stock — leave the premium out of its return and the down-beta is exactly one whatever volatility does — and one period's premium against the whole decline is still no protection. The plain beta moves from 0.93 to 0.90 and 0.95.[^sv-book]

<a id="para:smaller-book-moving-volatility"></a>
The book is smaller, too. Over thirty years it holds 10.7 lots on average without the leverage effect and 9.9 with it, against 11.3 at one volatility in the same simulation, while half of all lots still leave within eight weeks: it is the long stays that shorten. With the leverage effect that is the early exits just described — fewer lots survive their first months to sink deeper. Without it, the first months barely change and the difference is at depth: the occasional large rally of a turbulent month lifts lots out from 10 to 35% below their strikes, where at one volatility a lot almost never leaves in a single period — from 15 to 22% below, one call period in two hundred ends in an exit, against one in a thousand.

Why keep σ fixed, when the market's is not? Because one σ is what lets the rest of this article be exact. With one σ, a lot's prospects depend on its depth alone, which is what made depth [the right variable](#sec:depth); with σ moving they depend on depth and on the current volatility, which every lot shares and which persists for months, so the walk gains a second dimension and a lot's successive steps stop being independent of one another. The closed-form results, the call-grid tax among them, are each exact for one σ; with σ moving each becomes an average over the volatility's path, to be computed rather than read off. And option prices then answer to volatility as well as to the price — a second risk, with its own premium — so the exact test this section leans on, [eq:delta-return](#eq:delta-return), would need a further term to stay exact. None of this touches the averages, which are linear and survive, nor a simulation, which carries moving volatility at no cost and is how this subsection measured its figures. What one σ cannot give is risk measured across periods of different volatility — which is what a published beta is.

## The leverage that survives barely pays for itself

Everything so far is an unlevered account, earning [eq:excess](#eq:excess)'s +1.49% on capital the operator owns outright. Borrowing changes the arithmetic in exactly one place. Equity earns the strategy's excess on every share it carries and pays the financing spread on the part that was borrowed — the risk-free leg of the carry is already what "excess" is measured against. That part is a little smaller than the shares bought beyond the equity, because the account's own cash — the collateral behind the live put and the premiums waiting for their options to expire, a share c of the capital — sits in one balance with the debit and pays part of it down. So for a book of leverage L financed at r_b:

net excess on equity  =  excess · L  −  (r_b − r) · (L − 1 − c·L)    {#eq:levered-excess}

Read as an equation in the spread, that gives the whole result at once. Without the cash, the two terms would cancel for **every** L at r_b − r = excess: borrowing would be exactly neutral, in whatever quantity, when the broker's spread equals the strategy's own excess return. The cash makes the debit smaller, by most where the debit is small, and so puts the break-even spread a little above the excess, at excess·(L − 1)/(L − 1 − c·L). At thirty years c is 2.0% of the capital, 1.7 points of it the put's collateral, and the break-even is **1.79%** at the leverage that survives (below) against an excess of 1.49%, falling to 1.53% at the broker's ceiling. Retail financing spreads of 1–3% straddle it, and above it leverage does not merely stop helping: it subtracts.

The tempting reading is the two-ledger table's equity row. An account holding the thirty-year book on the broker's minimum equity of 3.03 is levered **3.81 times**, and at no spread at all [eq:levered-excess](#eq:levered-excess) reports **+5.68%** — close to four times the excess return, which is exactly the appeal. Two things happen to it. Financing eats it: at a 1.5% spread it is **+1.58%**, nine basis points of extra return for nearly four times the exposure, and at 3% it is **−2.51%**. And nobody holds that book anyway, because [the constrained section](#sec:constrained)'s barrier sits **1.7% below today's price** at that leverage — the account is sold out on the first bad afternoon, with an eventual probability of **97.9%**. So the four-times number is not a return an operator collects. It is a return they are liquidated out of.

The number worth computing is therefore the one at leverage that survives, which [the constrained section](#sec:constrained) puts at L_max = **1.1349** at portfolio margin and a 10% eventual-liquidation tolerance. Across every account type:

| net excess on equity | fully paid | Reg T | portfolio margin | aggressive PM |
|---|---|---|---|---|
| survivable leverage L_max | 1.0000 | 1.0861 | 1.1349 | 1.1557 |
| financed at r (spread 0) | +1.49% | +1.62% | +1.69% | +1.72% |
| spread 1.5% | +1.49% | +1.52% | +1.52% | +1.53% |
| spread 3.0% | +1.49% | +1.43% | +1.36% | +1.33% |

**The borrowing that survives the liquidation constraint is too small to pay for itself by more than a few basis points at any retail financing rate.** At the keenest of them — a spread of 1.5% — the whole ladder collapses onto +1.52% to +1.53%, about three basis points above the unlevered +1.49%; at 3% every levered account earns *less* than the unlevered one. Even financed at the risk-free rate itself, the entire effect is 20 basis points at portfolio margin and 23 at the most aggressive margin available. And the real effect is smaller still, because an account does not sit at its ceiling: [the constrained section](#sec:constrained) measures the prudent account's realized leverage at **0.744** against a permitted 1.1349, a book refilled one lot a week being under its stopping rule most of the time. Most of the time there is no debit to pay a spread on, and no multiple to collect.

The same verdict arrives in the only currency an operator actually spends. [The constrained section](#sec:constrained) computes the largest draw compatible with a fixed liquidation risk, and it is **4.64% of equity unlevered against 4.59% at survivable leverage** — flat to a few basis points as far as the leverage that survives, then collapsing through zero beyond it. Borrowing that survives buys no drawing power either. Two cautions travel with that figure, both that section's: it holds the *liquidation risk* constant rather than the account, and the draw that keeps the *business* stationary is **2.05% of equity a year** — two numbers both called sustainable, a factor of two apart.

None of this touches the verdict of the benchmark subsection, and the reason is that [eq:levered-excess](#eq:levered-excess) does not know what the capital is invested in. The same loan, at the same spread and against the same barrier, is available to someone who buys the shares and sells no options at all and keeps the same share of the capital in cash, so both sides of the wheel-against-the-stock comparison are multiplied by the same L and charged the same spread. The spread cancels between them all but exactly — only the premiums held, 0.3% of the capital, are the wheel's alone, and they are worth about 0.3 basis points for every point of spread — and what is left is the unlevered gap multiplied by L: it *scales*, and does not change sides. Financed at r, it is 11.4 to 12.1 basis points at each account type's own survivable leverage, against 10.5 unlevered. **Leverage multiplies the wheel and the stock identically, so it cannot decide between them.**

(One reconciliation, for a reader who checks this against [the constrained section](#sec:constrained)'s own return-on-equity column, which reads +1.78% where the table above reads +1.69% at the same leverage. That section levers a different excess, 1.57% rather than this section's 1.49%: it leaves the put's collateral out of the account on both sides of the ledger, and it prices the stationary book rather than the first thirty years, and the excess rises as the book deepens.)

## So where could an edge come from?

Not from borrowing, then. Only from options being priced richer than fair. That is not a hypothetical: implied volatility exceeds subsequently realized volatility systematically, and this **volatility risk premium** is the documented source of return in every put-write and covered-call study.

But the size a reader is likely to have met is the wrong one for this strategy, and the gap between the two is worth stopping on. The premium is usually quoted at two to four volatility points, and those are *index* figures — measured on options on the S&P 500, which is where both the studies and the tradable benchmarks live. [Bakshi and Kapadia](#ref:bakshi-kapadia-2003-jod) measured index and single names side by side on the same footing and found 3.3 points on the index against **1.5 across twenty-five large individual companies** — 1.07 once the contracts with a dividend before expiry are set aside. This strategy writes options on one company at a time, so the single-name number is the one it is entitled to, and **the prize is about a point rather than three**.

The reason the two differ is not a quirk of measurement, and it is the more useful half. What option buyers are paying up for is protection against *the market* becoming more turbulent — and most of any one company's volatility is its own, which nobody needs insurance against because holding a few dozen names washes it out. That is exactly what the evidence shows: Bakshi and Kapadia found a firm's hedged option returns track market volatility and are unrelated to the firm's own, and [Carr and Wu](#ref:carr-wu-2009), measuring a different quantity over a later decade, found the premium a name earns is proportional to its exposure to market variance with nothing left over for a name that has none. An index option bundles in the one thing a single name cannot sell: the risk that everything falls together. Selling options on one company collects the smaller, unbundled half — which is [the portfolio section](#sec:portfolio)'s problem as much as this one's, because a book of single names is paid the single-name premium and still carries the market's risk when correlations rise.

None of which means the single-name premium is absent. Implied exceeded realized for twenty-three of Bakshi and Kapadia's twenty-five companies, so it is small and pervasive rather than large and concentrated. This article assumes it away anyway — σ_IV = σ throughout — and that assumption can now be priced instead of merely declared: it gives up about a point, in the direction that makes every headline result below a floor rather than a forecast.

The model can price exactly how much of it is needed. Holding everything else fixed and raising only the volatility at which premiums are quoted:

| σ_IV | premiums/yr | wheel | vs buy-and-hold |
|---|---|---|---|
| 20.0% (fair) | 0.5307 | +1.49% | −0.11% |
| 20.5% | 0.5565 | +1.72% | +0.12% |
| 21.0% | 0.5828 | +1.95% | +0.35% |
| 21.5% | 0.6095 | +2.18% | +0.58% |
| 22.0% | 0.6366 | +2.41% | +0.82% |

**The break-even is about a quarter of a point.** At fair prices the wheel trails the stock by the exposure its calls sell, and every volatility point of overpricing is worth about 45 basis points of excess return on top, so the first quarter of a point or so pays for that exposure and everything beyond it is edge. Against the single-name premium of roughly a point that the literature actually supports, that is **some 35 to 60 basis points a year** over the stock, the third and fourth rows of the table. That is a cleaner statement than it looks, and it is the no-arbitrage argument showing up as arithmetic — a fairly priced loop earns exactly what the exposure it carries earns, so whatever the strategy makes above that has to come from the options being sold dear.

The same table is also the clearest way to see what the familiar number would have bought. At the two to four points the index studies report, the wheel would clear 80 to 180 basis points over simply holding the stock. Nothing in the model differs between those two readings — only the input does, and reaching for the number everyone quotes would overstate the prize by nearly a factor of four.

The natural objection to *every point is worth about 45 basis points* is that surely something eats part of it on the way through — that a machine with this many moving parts must skim off some of any extra richness before it reaches the owner. It does not, and the claim does not rest on this model alone. Israelov and Nielsen's example, built at a quite different ratio of option notional to capital, likewise has the whole of the richness arriving rather than a fraction of it. And the experiment has been run on real prices: [Merton, Scholes and Gladstein](#ref:merton-scholes-gladstein-1978) simulated fourteen years of covered call writing across a hundred and thirty-six stocks, then re-ran the entire simulation with the premium received scaled from 70% to 130% of model value, and [repeated the exercise on puts four years later](#ref:merton-scholes-gladstein-1982). Their dial is percent-of-premium where this one is volatility points, but at the premium levels they report the two convert cleanly — ten percent of an at-the-money six-month premium is about three volatility points — and their measured slopes then come to roughly **50 basis points per volatility point per year on each leg**, against the 45 here. Two legs, a different era, real price paths.[^msg-slope]

They also report the other half of the claim, which is easy to overlook: across that whole 70%-to-130% range the standard deviation of the outcome is *"virtually unaffected"*. Richer options move the return and leave the risk where it was. That is what makes a volatility premium worth having rather than merely worth measuring, and it is the same statement this section's table makes one column at a time.

## The premium is real. It also does not arrive.

That table invites a straightforward conclusion — find a few points of overpricing and collect 45 basis points apiece — and the live account is the reason to resist it. Inverting the option premiums that account actually paid and comparing them with the volatility that actually followed, the puts it sold were indeed dear, by rather more than the single-name studies above would lead one to expect. That comparison is looser than it sounds, and [the live section](#sec:live) is where it is made properly: those studies measure options struck near the current price, while this operator sells well below it, and those are different places on the same volatility surface. Its option overlay nevertheless earned **nothing**: measured against simply holding the same shares over the same days, the entire apparatus of puts, assignments, calls and call-aways came to zero within the precision nineteen months can support.

The two facts are not in conflict, and the reconciliation is the most useful thing in this section. A rich put is rich because it is likely to be assigned into a falling stock, and the premium is collected in the same transaction that hands the operator a lot below water. Of every dollar of put premium the live account collected, the mark loss taken at assignment consumed about four fifths. And the fifth that survives on the put leg is more than given back on the call leg, which finished behind by about three fifths of the premium it collected. **The volatility risk premium is real, and it is very nearly the price of the inventory it creates.**

Two things follow for reading the table above. It is a *comparative static* — it holds the entry policy fixed and asks what a richer quote is worth — and so it correctly prices a spread that arrives without a matching change in assignment. It is not a promise that a measured spread converts at 45 basis points a point, because the spread that is easiest to measure is the one on far-out-of-the-money puts, and that one is quoted precisely because those puts are not as far out of the money as they look.

## What the single σ_IV leaves out

One number stands in for the entire volatility surface here, and the simplification should be named rather than left implicit, because a real surface is not flat in either direction that matters to this strategy.

**Across strikes.** The puts the operator sells carry a fatter implied volatility than the calls they sell — the skew of [the introduction](#sec:introduction)'s detour. So the edge concentrates in the put leg and in shallow lots, while deep lots, which are most of the inventory, contribute little regardless. In the live account the axis that matters turns out to be the strike rather than the leg. Measured over the trading days its contracts actually ran, options near the money were quoted within a fraction of a point of the volatility that followed — on both legs alike — and the spread widened the further out the strike sat, reaching about five points on puts 5–10% below spot against under one on calls the same distance above. The put leg looks dearer partly because the operator sells it further out; at matched distance it still runs three to five points above the call leg's, and that is the skew itself. Splitting σ_IV into two numbers would capture this and is a small change; it is not made here because it buys detail in a quantity the article has already deliberately set to zero.

**With depth.** The more interesting omission. A lot is deep because its stock fell, and a stock that has fallen is quoted at a higher implied volatility — so the model, holding σ_IV fixed, understates what deep lots earn on their calls. The live account confirms the direction: calls written against its deepest lots were quoted materially dearer than calls on its shallow ones. But most of that gap is not depth at all — deep lots sit on names that are volatile to begin with, and once each name is compared against its own typical level, the genuine depth effect is roughly a third. **That is why it is left out: a third more implied volatility on the smallest income term in the ledger, measured across a few dozen contracts, is not worth carrying a strike- and state-dependent volatility surface through every formula in this article.** It is recorded here as a known bias, and its sign is favourable — the model is, in this one respect, pessimistic about deep inventory.

**Across tenor.** A real surface is not flat in maturity either, and this is the axis the running example straddles: weekly puts written against four-week calls. Short-dated options are normally quoted *cheaper* in volatility terms than longer-dated ones — the shape a reader may recognize as the VIX term structure in contango, where the nine-day index sits below the thirty-day one. If that holds, a single σ_IV **flatters the put leg relative to the call leg**, and by more than either of the two axes above: the live account's own contracts, read on a trading-day clock, put its weekly puts near 30% implied against roughly 33% on its four-week calls. Some of that gap is moneyness rather than tenor, since the two legs sit at different distances from the money by construction. But the direction is the one the term structure predicts, and it falls on the leg the strategy leans on. **This is the omission with the best claim to being first-order**, and the next subsection is what makes it matter.

And a fourth, which no surface captures: the edge is paid on premium volume, which is largest exactly when inventory is shallow and smallest when it is deep.

## The one dial the model says is free

The three omissions above are all about *which* option is written. The remaining question is *how often*, and here the model returns an answer sharp enough to be uncomfortable. Holding the call period at four put periods and sweeping the absolute cadence over a thirteenfold range:

    cadence              weekly  biweekly  monthly  quarterly
    puts written / yr      52.0      26.0     12.0        4.0
    lots acquired / yr    10.40      5.20     2.40       0.80
    lots held             11.33      7.99     5.41       3.09
    capital (market)      11.52      8.19     5.60       3.28
    true excess          +1.49%    +1.44%   +1.35%     +1.15%
    vs buy-and-hold      −0.11%    −0.15%   −0.22%     −0.38%

**Thirty-four basis points across a thirteenfold change, and none of it edge.** Writing thirteen times as many contracts does not earn thirteen times as much, or twice as much: the weekly book earns 1.49% on its capital and the quarterly 1.15%, and the difference is how much of the stock each one holds. With the call period held at four put periods, a quarterly put's calls run a year, and a call written for a year sells far more of its share's exposure than one written for four weeks: the calls take 24 points of the quarterly book's exposure away against 7 of the weekly's, leaving it 75% exposed to the stock against 93%. That exposure is sold at a fair price, so per unit of what each book keeps every cadence earns what the stock earns, short only of the withholding on the shares it holds beyond it — 2 basis points weekly, 7 quarterly. What cadence really sets is **how much capital the position needs** — 11.52 share prices a name at weekly, 3.28 at quarterly — and how much of its exposure the calls sell. That is the same shape of conclusion the dividend sweep reached, and for a related reason: a faster clock does not create edge, it accumulates inventory faster. What it buys is on the other side of the ledger, and [the portfolio section](#sec:portfolio) is where it is spent — a given balance runs a few names quickly or many names slowly.

**The uncomfortable part is that the record disagrees, and the model cannot see why.** Cboe publishes both a monthly and a weekly at-the-money put-writing index on the same underlying, which is this sweep run for real. Over 2006–2018 the monthly programme compounded **5.97%** and the weekly **4.51%** — while the weekly collected **37.1%** of notional a year in premium against the monthly's **22.1%** ([Bondarenko](#ref:bondarenko-2019)). More premium, less money, and a gap of nearly a percentage and a half that this table puts at fourteen basis points with the sign reversed. At a *flat* volatility premium the model even tilts the wrong way, harvesting 45 basis points a point at weekly against 42 at monthly, because premium volume scales as one over the square root of tenor and a flat spread pays on volume.

The reconciliation is the axis named just above. Take the two indices' own premium collections: pure square-root scaling says the weekly programme should gather √(52/12) = 2.08 times the monthly's, and it gathered 1.68 — so it was selling at roughly **0.81 of the monthly's implied volatility**, three points lower at those levels. Three points, at this section's own 45 basis points a point, is the right order to account for the whole gap. [Bondarenko](#ref:bondarenko-2019) names both forces himself — weekly resets that "better capture the volatility risk-premium", which is the tilt above, and at-the-money implied volatilities "typically in contango" — and his two indices show which is the larger. **So cadence is not free; it is free in a model whose σ_IV does not depend on tenor.** Giving σ_IV a term structure is the smallest extension that would let this article speak to the question at all, and [the outlook](#sec:outlook) records it as the first thing a practitioner would ask for.

## Dividends, resolved

[The depth section](#sec:depth) left a trade-off open: dividend yield pays carry but slows the climb back to the strike, since at a fixed total return every point of yield comes out of price appreciation. Sweeping the yield with everything else held fixed:

    gross yield δ         0%      1%     2.5%      4%      6%
    ν                  +5.0%   +4.0%   +2.5%   +1.0%   −1.0%
    lots held            8.49    9.50   11.33   13.57   17.22
    capital (market)     8.68    9.69   11.52   13.76   17.41
    capital (cost)      12.02   14.04   18.10   23.84   35.26
    true excess        +1.81%  +1.69%  +1.49%  +1.29%  +1.02%

Yield is **mildly negative for the wheel, monotonically** — but the interesting part is where the damage falls. The return declines by 79 basis points across the sweep, which is less than the withholding tax on the larger dividend stream takes from the stock itself, 87. Measured against a buy-and-hold benchmark that suffers the same tax, the gap is the exposure the calls sell, and it narrows as the yield rises, from 14 basis points to 7: a higher yield sinks the book deeper, where its calls sell less of it, 4 points of its exposure at 6% against 9 at none. What yield really does is **double the inventory and nearly triple the cost-basis capital**. A high-yield name does not make the wheel much less profitable per unit of capital; it makes the wheel need far more capital, and take far longer to release it.

The δ = 6% row deserves its flag: ν has gone negative there, which by [the holding-time section](#para:when-lots-never-leave) means a fixed fraction of lots never come back at all. Its thirty-year figures are a snapshot of a system that does not converge. [The stability section](#sec:stability) takes that up.

(One convention note, since the conclusion depends on it. Total return is held fixed as yield varies — dividends are treated as a *route* for return, not extra return. Assume instead that a 2.5% yielder returns 2.5% more in total than a non-payer, and the sign flips. The equal-total-return assumption is the neutral one.)

## What if the dividend never falls?

[The depth section](#sec:depth) held δ constant on the grounds that an aristocrat's payout tracks the price trend, and flagged one residual: between raises the payout is fixed in dollars, so the realized yield moves inversely with the price — and since a yield is the *reciprocal* of a price, tracking the trend pins the middle of that yield rather than its average, which sits above δ. The sweep above is enough to price that, and the reason is worth seeing, because it is the whole answer.

δ reaches the model through exactly two channels — the drift ν = μ − δ − σ²/2 and the income δ_net·E[I] — so any story about the yield being effectively higher is a story about running the model at a larger δ. It is a *row of the table above*, not a new model. Writing y for the market's log deviation from the level at which it yielded δ, and taking dividend growth equal to the price's log drift, y is driftless with volatility σ, so a position of age t collects a yield inflated by e^(σ²·t/2) — [the Gaussian lemma](#drv:partial-expectation) again, with the cut-off removed and c = σ·√t. Averaging over held lot-time and solving the fixed point — a larger δ lowers ν, which ages the book, which inflates the yield again:

    horizon                      5 y      10 y      30 y
    inflation factor            1.020     1.039     1.113
    δ_eff                       2.55%     2.60%     2.78%
    true excess               +1.37%    +1.42%    +1.46%
    change from constant δ    −0.01pp   −0.01pp   −0.04pp
    gap vs buy-and-hold       −0.19pp   −0.15pp   −0.10pp

<a id="para:sticky-dividend-four-bp"></a>
**Four basis points at thirty years, and negative.** The extra carry is real and it is outweighed, by the same two mechanisms the sweep above already identified: a higher yield drags harder on the price, so the book deepens (inventory rises 3.4%, cost-basis capital 5.1%), and a larger share of the total return arrives in the one form that is taxed on the way in.

One warning about that inflation factor, since it is the kind of number a reader might reach for. It corrects a δ defined as the payout over the *trend* price — the yield at y = 0. A δ read off observed dividend yields is not that number: it is already an average taken over whatever deviations the period contained, so the inflation is inside it already. **Applied to a measured yield the factor corrects a number that was never wrong**, and it double-counts by precisely the quantity computed here.

The last line is the one that settles it. The article's verdict is not the wheel's excess return in isolation but its *gap* against owning the stock, and the sweep above showed that gap moving by about a basis point for each point of yield — here, at thirty years, from 10.5 basis points at δ to 10.1 at δ_eff. A sticky dividend moves the wheel and the benchmark together, so it cannot change the verdict — and if anything it favours the wheel, since a buy-and-hold position holds one anchor for the entire horizon and picks up a larger inflation factor for it (1.37 at thirty years, against the wheel's 1.11) while the wheel's lots turn over.

Two boundaries mark where this analysis stops.

The inflation factor **has no limit**. Held lot-time thins out like the holding-time tail, e^(−ν²·t/(2σ²)), at 0.8% a year, while the yield inflates at σ²/2 = 2% a year; the second wins, so the average has no stationary value and the correction above is only ever a finite-horizon statement. That divergence is not a numerical defect — it is the model reporting that a payout cannot be assumed fixed forever.

And there is a depth past which the assumption is self-defeating. Freeze the payout in dollars and a lot at depth x faces a yield of δ·e^x on the market value of its shares, so the drag grows with depth and the depth drift becomes ν − δ·(e^x − 1). That changes sign at x\* = ln(1 + ν/δ), and beyond it grows more negative — a runaway region rather than a slow one. At the running parameters x\* sits **50% below the strike**, with 16% of the thirty-year census already past it. It is the Gordon-model price at which a fixed payout stops being payable, which is to say it is the point where a company stops being an aristocrat and starts being [the outlook](#sec:outlook)'s permanent-impairment case. Under the market's pricing drift the boundary is far tighter — 17% below the strike, with 69% of the census beyond it — which is a sharp way of putting the limitation: **option prices are not consistent with a dividend that never falls.**

## The Conservative regime

Everything above, apart from the Conservative rows of the two-ledger table, used p\* = 20%. At p\* = 10% — [the entry section](#sec:entry)'s Conservative setting — with strikes 3.5% out of the money rather than 2.3%:

    lots held 5.46 · capital (market) 5.65 · capital (cost) 8.82
    Track A income 0.381/yr · true excess +1.46% · cash-on-cost −0.68%

Half the assignments, half the inventory, half the capital — and an excess return three basis points below Standard's, against a benchmark that is three basis points lower too, +1.57% against +1.60%. The two are the same three points, and they are the put's margin. γ_p·k is essentially the same 0.19 in both regimes — it is one put either way — but the inventory it stands beside is half the size, so the margin runs 3.4% of Conservative's capital against 1.7% of Standard's, and that cash earns the risk-free rate and nothing over it, in the wheel and in a benchmark holding the same share in cash alike. Against that benchmark the two regimes agree:

| difference vs buy-and-hold | 5 y | 10 y | 30 y |
|---|---|---|---|
| Standard | −0.19% | −0.15% | −0.11% |
| Conservative | −0.19% | −0.15% | −0.11% |
| Standard, against the stock scaled to its delta | −0.035% | −0.028% | −0.020% |
| Conservative, against the stock scaled to its delta | −0.035% | −0.028% | −0.020% |

They agree to a quarter of a basis point at every horizon, and the reason is that both parts of the book's exposure scale with p\*. The lots are half as many, but each is nearly the same object — it enters a little shallower, 1.3% below its strike against 1.6%, and then walks the same walk — so the census keeps its shape, and the calls sell nearly the same share of the book's exposure, 7.1 points of Conservative's capital at thirty years against 6.9 of Standard's. And the one live put, one put either way, carries a delta that follows its chance of assignment, 0.10 of a share at p\* = 10% against 0.19 at 20%, so it adds back the same 1.7 points to each.

That leaves the real result, which is the invariance. The choice of strike moves everything the operator experiences — how often they are assigned, how much capital they need, how large the book grows, how busy the account is — and moves the expected return by the three basis points its put's margin holds in cash, and the return against the stock not at all. It is the tidiest illustration in the article of what the model is for: the dial the operator actually turns is a dial over their own experience of the strategy, not over its returns.

## What this section produced

The section set out to price the strategy and found that at fair option prices there is nothing to price: the wheel is economically a smaller position in the stock, earning what the stock earns on the exposure it keeps and trailing the same money in the stock by the exposure its calls sell, a tenth of a point a year at thirty years. Its whole edge is the volatility risk premium, and the conversion is that **every point of overpricing is worth about 45 basis points of excess return, against a break-even of about a quarter of a point** — the price of the exposure sold, and no return available from the machinery itself. The 0.78 of a share price a year that Track A reports is the risk-free rate on the capital and the stock's premium on the exposure the book carries, relabelled, plus, while the book is young, the operator's own capital returned in instalments.

Three qualifications, none of them small. Earning the stock's return on a smaller exposure is not carrying a smaller risk: the book changes character as prices fall, because every frozen call slides further out of the money as the stock drops away from it. Leverage buys almost none of the missing return: the borrowing that survives is small, and the spread at which it turns neutral, **1.79%** at portfolio margin, lies inside the range of ordinary retail financing. And the strike dial moves everything the operator lives through while moving what they earn against the stock not at all.

One question goes unasked here, and it is the one that decides whether any of these numbers exist. Every figure above is an expectation, and an expectation is a number only while the integral behind it converges — which for this strategy it does not always do. [The stability section](#sec:stability) asks when it does.





[^in-life-delta]: Checked in `code/verify_examples.py` under section 09, at their example's figures: a one-month call at the money, 16% volatility both quoted and realised, no interest or dividends, and the index earning 6% over cash. Its delta is 0.509 on the day of sale and 0.532 averaged over the month; the second is confirmed independently, from the call's expected payoff.

[^bxm-model]: Measured by `python code/bxm_beta.py`, 200 paths of 40 years at a fixed seed, which marks the position to Black–Scholes every trading day; the figures are pinned in `code/verify_examples.py` under section 09.

[^sv-swings]: The model's log-volatility reverts to its mean with a standard deviation of 0.50 and a half-life of 1.9 months, and moves with the price at a daily correlation of −0.9. Measured on its own paths exactly as on the index, it gives 0.49, 0.69 and −0.34 against the index's 0.48, 0.64 and −0.43, so its leverage effect is a little weaker than the index's. The index's figures come from `python code/bxm_real.py` and the model's from `python code/bxm_beta.py`; both are pinned in `code/verify_examples.py` under section 09.

[^sv-book]: From `python code/wheel_sim.py --scenario stochvol --paths 1280`: the Standard regime over thirty years, 1,280 paths a run at a fixed seed, with standard errors of 0.003 on the up-beta and under 0.001 on the down-beta; its constant-volatility run reproduces the model's 0.828 and 1.000. The same run prints the up-beta with the premium left out, the spread of a rise, the share of call periods begun within 2% of the strike, the volatility at each assignment against that at its put's sale, and the share of lots leaving at their first call expiry. Pinned in `code/verify_examples.py` under section 09.

[^msg-slope]: The conversion is checked in `code/verify_examples.py` under section 09. Inverting their reported at-the-money six-month call price of 10% of spot gives an implied volatility of 33.6%, from which one volatility point is worth about 3.2% of the premium; their reported slopes of 100 and 80 basis points of semiannual return per 10% of premium then annualize to 55 and 52 basis points per point. The short rate is the one input not read off the papers, and the answer is insensitive to it across the whole plausible 1963–77 range; 6% is the internally consistent reading, being where their observed put/call price ratio reproduces put-call parity.
