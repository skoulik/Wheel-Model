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

The first part never waits for the second. A new put is sold every period *regardless* of how many lots are already held, so new lots keep arriving while the calls work off the old ones. That makes the wheel a queue, not a single loop, and it is why the money it needs is a real question: in a falling market, lots can pile up faster than they leave. Selling "regardless" assumes unlimited capital. A real account may at some point be unable to pay for another assignment, and must then skip the put. [The constrained section](#sec:constrained) is about that account. Until then, the article assumes one large enough never to skip a put.

Step 4 is where the second of the two judgments comes in, and the model replaces it with a rule: the call's strike is **frozen at the price the lot was bought at**, and stays there for as long as the lot is held. A real operator may do otherwise. When a lot is stuck far below its strike, they can sell the next call at a lower one, which makes an exit more likely but takes a loss if the call is exercised. When to do that is a decision, not part of the mechanics, so the model leaves it out. The rule also keeps the model simple. With the strike fixed, one number describes a lot, how far the price stands below that strike, and [the depth section](#sec:depth) builds on that number. [The outlook](#sec:outlook) returns to the question of moving strikes.

## Three clocks

Three lengths of time govern the strategy. All are measured in years, so a week is 1/52.

- **The cadence T** is the time from one put sale to the next.
- **The tenor τ_p** is how long each put runs. It is never longer than T, so each put has expired by the time the next one is sold.
- **The call period τ_c** is how long each covered call runs. In this article it is never shorter than the tenor.

Most descriptions of the wheel merge the first two, as if a put were always open: sell one for a month, let it expire, sell the next. The examples in this article do the same and set T = τ_p. For a weekly put that is close to practice. One sold on Monday and expiring on Friday is open for five of the week's seven days, and misses only the weekend, when news can arrive while the market is closed. The two lengths still have separate symbols, because they control different things. The tenor decides what a put pays, and the cadence decides how often a lot can arrive. Shorten the tenor alone, and the operator collects less premium for the same number of chances of assignment.

The examples need one more number, the ratio of the last two:

n = τ_c / τ_p ≥ 1    {#eq:n}

With T = τ_p, n is the number of puts sold during the life of one call. Unless it says otherwise, every example in this article follows the rhythm of the real account behind it: **a put sold every week, T = τ_p = 1/52, and calls written for four weeks, so n = 4** and τ_c = 1/13. Why let calls run longer than puts? A short put lets the operator choose a new strike every week, as the price moves. A call's strike is frozen, so there is nothing to choose again, and longer calls mean fewer trades. They also have a cost. A lot can leave only when its call expires, so longer calls give it fewer chances to go. [The holding-time section](#sec:holding) measures that cost.

## Three accounting tracks

What the wheel earns depends on what you count. This article keeps three separate counts, called *tracks*, and each answers its own question: how much cash came in, how much money the position ties up, and what that money would have earned elsewhere.

<a id="para:track-a"></a>
**Track A: realized cash.** This track adds up the premiums received, the dividends on the shares held, and the interest on the account's cash. Buying a lot is not a loss here, and having it called away is not a gain: cash is exchanged for shares at the strike, and later the shares for cash at the same strike. An operator who wanted the stock at that price thinks of it the same way, and it is what the payments on a brokerage statement add up to. What Track A never looks at is the market price of the shares.

<a id="para:track-b"></a>
**Track B: capital committed, at market value.** This track adds up the money the position ties up today. For the shares, that is their **market value**, not what was paid for them: if the price has fallen since, that loss has already happened and is no longer money at work. An open put is different, because it has bought nothing yet. It ties up only the cash the broker holds as security, which in this article's examples is 20% of the strike. Track B also ignores any money the broker might lend against the shares. Borrowing changes who pays for the position, not how large it is, and [the returns section](#sec:returns) prices it separately, so counting it here would count it twice. Track B is what the strategy's return is measured against.

**Track C: opportunity cost.** The money in Track B could have earned the risk-free rate r with no effort, for example in short-term US government bills. Track C charges the strategy that rate on all of it. If the wheel earns 6% while the bills pay 5%, choosing the wheel has added only 1%. The put's collateral is charged like the rest, but it is cash that earns r at the broker, and Track A counts that interest as income, so for the collateral the two cancel.

The three tracks come together in one number, the **true excess return**:

(economic profit − Track C) / Track B, annualized    {#eq:excess-return}

The economic profit starts from Track A's cash and corrects it for the shares' market price, which Track A never looks at. There are three corrections. The shares gain or lose value while they are held. On the day a lot is bought, its shares are already worth less than the strike paid for them, which is a loss. And on the day it is called away, they are worth more than the strike received, which is a loss too. [The returns section](#sec:returns) puts a figure on each.

Two rules keep the count consistent. Each gain or loss is measured against the price at the start of its period, as any investment's return is: what a call costs when it is exercised, for example, is set against the price on the day the call was sold. And an option's premium is always counted in the same period as the payout it was paid for. Until the option expires, the premium is cash in the account and earns interest.

This article keeps the tracks apart because they are easy to mix. The common way to state the wheel's return, the cash received divided by what the shares cost, does exactly that. Both numbers are in the operator's own records, but neither one says what the shares are worth now. [The returns section](#sec:returns) sets that figure beside the true excess return. First, though, the lots have to arrive, and [the next section](#sec:entry) works out how often a put is assigned and how far the price has fallen when it is.

[^aristocrat-index]: Measured by `python code/market_regime.py`, which prints each reference basket's trailing twelve-month yield and realised volatility beside the traded universe's. At the live account's window the Dividend Aristocrats index reads a 1.94% yield at 14.5% volatility, against the S&P 500's 1.03% at 17.9%. These are measurements of public indices rather than of the model, so they carry no entry in [the reproduction appendix](#sec:reproduction), which covers the formulas.
