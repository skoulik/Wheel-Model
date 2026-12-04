# The Strategy and Its Accounting {#sec:strategy}

## Mechanics

The wheel this article models is the **mechanical wheel**: one run by rule, with the operator's judgment taken out. Judgment enters a real wheel at two points — which stock to buy and when, and whether to cut a stuck position loose rather than keep waiting for it to recover — and the model removes both, selling a put every cadence period whatever the price is doing and leaving every call strike where it was first struck. Both exclusions are deliberate, and each is taken up below where it arises.

The strategy operates on assets considered fundamentally sound — large, dividend-paying companies unlikely to collapse permanently, and that raise their dividend rather than cutting it — and entered at an attractive price, a discount to what the asset is worth. The two halves of that requirement play different roles here. The price half we leave to the operator: what counts as "attractive" is the discipline of valuation, and out of scope here. The soundness half is a load-bearing assumption. Everything that follows about recovery presumes an asset whose deep drawdowns are eventually bought back up. The model does not apply to speculative names, and [the depth section](#sec:depth) turns "fundamentally sound" from a slogan into a specific inequality — while [the stability section](#sec:stability) shows that the strategy's survival, not merely its profitability, is what rests on it.

The price half is the first of those exclusions, and what excluding it costs is larger than an aside deserves. The model sells a put every cadence period no matter what the price is doing; a real operator waits, and sells only when the price is worth entering at. That waiting is not a refinement — measured on the live account behind this article, choosing *which* names to enter and *when* contributed more than everything else in this article combined, while the option machinery contributed nothing distinguishable from zero. [The live-account section](#sec:live) reports the measurement. The reader should carry the consequence from here: what follows prices the machine, not the judgment applied to it, and a verdict that the machine is worth nothing is not a verdict that the strategy is.

The dividend clause inside that qualifier is a restriction of its own. The model's asset is a **dividend aristocrat**: a company whose payout rises year after year and never falls. This is a premise, not a finding — the article does not test which names qualify — and it is what licenses the constant dividend yield of [the depth section](#sec:depth), where the consequences are spelled out. A company that does cut is a different object, and it belongs with the permanent impairment that [the outlook](#sec:outlook) records as outside the model.

The name comes from an index, which makes the premise something a reader can check. S&P Dow Jones publishes a **Dividend Aristocrats** index: those members of the S&P 500 that have raised their dividend in every one of the past twenty-five consecutive years, held in equal weight and refreshed quarterly. Index funds track the list, so the class of company this article is about can be looked at rather than imagined. It also anchors the payout assumption: the index's trailing dividend yield runs around **2%**,[^aristocrat-index] which is the order of the constant yield [the depth section](#sec:depth) settles on, and roughly what this class of company actually pays. [The live-account section](#sec:live) measures how closely the real account behind this article keeps to that basket.

Two cautions come with the name, and the first is a trap. **The index's volatility is not the asset's.** A basket of several dozen names is far steadier than any one of them, because diversification cancels whatever its members do not share. But the volatility this model runs on belongs to a *single lot* — it is what carries one name's price away from one frozen strike — and it stays a single name's however many lots an account holds at once, which is [the portfolio section](#sec:portfolio)'s subject rather than an exception to it. Reading a basket's figure in its place would understate every entry depth, every holding time, and both stability boundaries. A dividend yield does survive averaging, being a weighted mean of its members'; a volatility does not. The second caution is that the rule is **backward-looking**: twenty-five years of increases is a claim about the past, and a company that cuts its dividend leaves the index after the cut rather than before it. The list records what has held, not what will — which is the premise doing its work, and also its limit.

One full turn of the wheel:

1. **Sell a put.** Choose a strike below the current price and sell a put expiring in τ_p years. Collect the premium c_p (expressed, like all premiums here, as a fraction of the stock price).
2. **If the put expires worthless** (the stock stayed above the strike), keep the premium and go to step 1.
3. **If the put is assigned** (the stock fell below the strike), buy the shares at the strike. This lot of stock enters *inventory*.
4. **Sell a covered call** against the lot, expiring in τ_c years, struck at the same level you paid — the put's strike. Collect the premium c_c.
5. **If the call expires worthless** (the stock has not recovered to the strike), keep the premium and go to step 4 — sell another call on the same lot.
6. **If the call is exercised** (the stock recovered), deliver the shares at the strike. The lot leaves inventory. Go to step 1.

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

[^aristocrat-index]: Measured by `python code/market_regime.py`, which prints each reference basket's trailing twelve-month yield and realised volatility beside the traded universe's. At the live account's window the Dividend Aristocrats index reads a 1.98% yield at 14.3% volatility, against the S&P 500's 1.00% at 17.0%. These are measurements of public indices rather than of the model, so they carry no entry in [the reproduction appendix](#sec:reproduction), which covers the formulas.
