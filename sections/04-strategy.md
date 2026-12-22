# The Strategy and Its Accounting {#sec:strategy}

## Mechanics

This section sets out the rules of the wheel as the model runs it, and then how its money is counted. The wheel modeled here is a **mechanical wheel**: it follows fixed rules, with the operator's judgment left out. In a real wheel, judgment enters at two points. The first is which stock to buy, and when. The second is what to do with a lot stuck below its strike: keep waiting for it to recover, or take the loss and free the money. The model makes neither choice. It sells a put on a fixed schedule whatever the price is doing, and every call on a lot keeps the strike the lot was bought at. Both choices come up again below, beside the rule each one concerns.

The strategy asks one thing of a stock that the model cannot do without: it must be fundamentally sound. That means a large, dividend-paying company that is unlikely to collapse for good, and that raises its dividend rather than cutting it. Everything that follows about recovery rests on this. A lot leaves only when its stock climbs back to the strike, so the model applies to stocks whose deep falls are eventually recovered, and not to speculative names. Nor does "sound" stay a matter of opinion: [the depth section](#sec:depth) reads it as an expected return, and [the stability section](#sec:stability) works out how large that return must be.

The first of the two judgments is which stock to buy, and when. The model sells a put on schedule no matter what the price is doing; a real operator waits for a price worth entering at. That judgment can matter more than the option machinery itself, as it did in the live account behind this article, and [the live-account section](#sec:live) measures both. What follows therefore judges the machine, not the judgment applied to it.

The requirement on dividends does work of its own. The model's stock is a **dividend aristocrat**: a company whose payout rises year after year and never falls. The article assumes this and does not test which companies qualify. The assumption matters in [the depth section](#sec:depth). A payout that grows along with the price keeps the dividend yield, the ratio of the two, roughly level, so the model can treat the yield as one constant number. A company that cuts its dividend breaks the assumption, and [the outlook](#sec:outlook) lists that, beside permanent collapse, among the things the model leaves out.

The name comes from an index, so a reader can check who qualifies. S&P Dow Jones publishes the **Dividend Aristocrats** index ([S&P Dow Jones Indices](#ref:spdji-aristocrats-methodology)): the members of the S&P 500 that have raised their dividend every year for at least twenty-five years, held in equal weight, with new names added once a year. Funds track the index and publish what they hold, so the companies this article has in mind can be looked up by name. The index also gives the dividend yield a scale. Its own runs around **2%** a year,[^aristocrat-index] a little below the 2.5% this article's examples use.

Two cautions come with the index. **First, its volatility is not a stock's.** A basket of several dozen names is steadier than its typical member, because their separate ups and downs partly cancel. Since 1990 the index's volatility has been about 14% a year ([Watts and colleagues](#ref:watts-et-al-2025)), while this article's examples use 20% for a single stock. The model follows one lot at a time, and what carries a lot away from its strike is the price of its own stock. So σ here is always a single stock's volatility, however many lots an account holds; [the portfolio section](#sec:portfolio) takes up what holding many of them changes. Using the index's figure instead would make entries look shallower, holding times shorter, and both stability boundaries further away than they are. The dividend yield has no such problem, since a basket's yield is simply an average of its members'. **Second, the list looks backward.** Twenty-five years of increases say what a company has done, not what it will do, and a company that cuts its dividend leaves the index after the cut, not before it.

The wheel has two parts, and they run side by side. The first runs on a schedule:

1. **Sell a put.** Choose a strike below the current price, sell a put that expires in τ_p years, and collect the premium c_p. (Premiums in this article are always given as a fraction of the stock's price.)
2. **If the put expires worthless**, because the stock stayed above the strike, keep the premium.
3. **If the put is assigned**, because the stock fell below the strike, buy the shares at the strike. They enter *inventory* as a new lot.

Either way, the next put is sold on schedule. The second part runs for every lot in inventory:

4. **Sell a covered call** on the lot, expiring in τ_c years, at the put's strike, which is the price you paid. Collect the premium c_c, and the shares' dividends for as long as you hold them.
5. **If the call expires worthless**, because the stock is still below the strike, keep the premium and go back to step 4.
6. **If the call is exercised**, because the stock is back above the strike, deliver the shares at the strike. The lot leaves inventory.

Crucially, step 1 does not wait for steps 4–6 to finish. A new put is sold every cadence period *regardless* of how much inventory is currently held. Puts keep arriving; calls keep working off the backlog. This is what makes the system a queue rather than a single loop, and it is also what makes the capital question nontrivial: in a falling market, inventory can pile up faster than it unwinds. The "regardless" is an idealization of unlimited capital, and it is worth flagging as one — an account with a finite balance eventually cannot fund the next assignment and must skip the put, which is [the constrained section](#sec:constrained)'s subject. Everything up to that section is the unconstrained limit, recovered exactly when the balance is large enough that no put sale is ever skipped.

One rule in step 4 does a great deal of work and should be flagged as a modelling choice rather than a law of nature: the call strike is **frozen at the price the lot was bought at**, and stays there for as long as the lot is held. Real operators do sometimes move a call strike down to force an exit from a stuck position, accepting a realized loss to release the capital. That lever is deliberately outside this model — it is a policy question, and answering it well would require modelling the operator's judgment rather than the strategy. It is the second of the two, and where the results are unflattering, the possibility that active strike management improves them stays open.

## Three clocks

Three period lengths govern the strategy, and keeping them separate matters more than it first appears.

- **The cadence T** — how often a new put is sold.
- **The tenor τ_p ≤ T** — how long each put runs. Premium is collected once per cadence period, but priced off the tenor.
- **The call period τ_c ≥ τ_p** — how long each covered call runs.

Most descriptions of the wheel collapse the first two, assuming a put is always live: sell a monthly put, it expires, sell another. Every example in Parts II and III does the same, setting T = τ_p — the always-covered case — and for the Monday-to-Friday weekly pattern it is close to the truth: such a put is live five of the week's seven days. What it misses is the weekend, which is also the stretch most likely to open on a gap. The two clocks are still separate symbols because they drive different quantities: what a put pays is set by the tenor it runs for, while how often assignment can arise is set by the cadence. Shorten the tenor without touching the cadence and the operator collects less premium for the same number of chances at assignment. [The live-account section](#sec:live) is where the two come apart.

For the put and call clocks the ratio

n = τ_c / τ_p ≥ 1    {#eq:n}

is the natural bookkeeping unit. Every worked example in this article uses the rhythm of the live account behind it: **a put sold every week, T = τ_p = 1/52, and calls written for four weeks, so n = 4** and τ_c = 1/13 of a year. Why would an operator choose τ_c > τ_p at all? One reason needs nothing from the model: shorter puts let the operator re-price the entry strike more often as conditions change. The premium reason is not the obvious one — a longer call collects more per contract, but whether it collects more per unit of *time* depends on how far the lot has fallen, and [the depth section](#sec:depth) is where that is settled. Neither is what decides the choice: the call period also fixes how often a lot can leave at all, and [the holding-time section](#sec:holding) is where that is priced.

## Three accounting tracks

Throughout, three parallel accounting tracks are maintained. They answer three different questions, and much confusion about strategies like this one comes from mixing them.

<a id="para:track-a"></a>
**Track A — realized cash flows.** Premiums received, dividends collected on held inventory, interest on the account's cash, and the cash exchanged when lots are bought and sold. Under Track A, assignment is *inventory acquisition, not a loss*: buying stock at the strike is recorded as an exchange of cash for an asset. This is the operator's philosophy of the strategy, it is internally consistent, and it is what a brokerage statement shows — but it is only one lens, and [the returns section](#sec:returns) shows it is not a return.

<a id="para:track-b"></a>
**Track B — capital committed, valued at market.** Whatever the operator's philosophy, capital committed means capital that could otherwise be doing something else, and what a position ties up is what the market prices it at today. Track B records margin held against the open short put plus the **market value** of the shares held — not what was paid for them. The two legs are measured differently because they are different things: shares have been bought, so what is tied up is what they are worth, while a short put has bought nothing and ties up only the collateral standing behind it. The share leg deliberately ignores what a broker would lend against those shares, because leverage is priced once, in [the returns section](#sec:returns), and taking the haircut here as well would count the financing twice. Track B is the quantity against which both the strategy's size and its survival are measured.

**Track C — opportunity cost.** Money committed to this strategy could be earning the risk-free rate elsewhere. Track C charges r against the capital in Track B. Part of that capital earns r anyway: the put's collateral is cash at the broker, its interest is Track A income, and on the collateral the charge and the credit cancel. A strategy that earns 6% while T-bills pay 5% on the same capital has earned 1%, not 6%.

The number that ultimately matters is the **true excess return**:

(economic profit − Track C) / Track B, annualized    {#eq:excess-return}

where the economic profit is Track A's cash *plus* the three things cash accounting cannot see: the shares' change in value, the mark loss taken at the moment of assignment, and the upside surrendered when a lot is called away. Every flow is measured against the money tied up when the period it belongs to began — a call's payout against the price the call was sold at, not the price on the day it is exercised — because that is how any investment's return is measured: what it made over a period, against what was invested at the start of it. Each flow is also booked on the day it happens. A premium is cash in the account from the day the option is sold, earning interest until the option expires, and the payout it pays for is booked on the day it is made — so a premium and its payout always fall in the same period. [The returns section](#sec:returns) assembles it precisely.

Keeping the tracks separate is a discipline enforced on every formula in this article, because the most natural-looking formula for this strategy's return mixes the income of one track with the capital of another, and the resulting number is both far too flattering in the early years and far too damning later.

[^aristocrat-index]: Measured by `python code/market_regime.py`, which prints each reference basket's trailing twelve-month yield and realised volatility beside the traded universe's. At the live account's window the Dividend Aristocrats index reads a 1.94% yield at 14.5% volatility, against the S&P 500's 1.03% at 17.9%. These are measurements of public indices rather than of the model, so they carry no entry in [the reproduction appendix](#sec:reproduction), which covers the formulas.
