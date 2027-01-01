# The Third Model in Detail {#sec:reversion}

[The depth section](#para:price-partly-comes-back) describes a third model of the price, in which a part of each move comes back. This appendix holds what is needed to rebuild it.

## How a temporary part fades

Two things happen to a temporary part u at the same time. It is pulled back to zero, more strongly the further away it is, at a rate of ω a year. And random shocks push it, with a volatility of σ_u. Over a very short time dt it changes by

du  =  −ω·u·dt  +  σ_u·√dt·Z

where Z is a draw from the standard normal distribution. This is the **Ornstein–Uhlenbeck process**. Over a longer time t the two effects add up to

u(t)  =  e^(−ω·t)·u(0)  +  s(t)·Z,   s(t)²  =  σ_u² · (1 − e^(−2ω·t)) / (2ω)

([Glasserman](#ref:glasserman-2003)). The first term says how much is left of the value it started with: a share e^(−ω·t). Half is left after a time of ln 2/ω, the half-life. For the fast part this is 5 trading days, or ω_f = 34.9 a year, and for the slow part 63 days, or ω_s = 2.77 a year. After four weeks 7% of a move of the fast part is left, and 81% of a move of the slow one.

The second term is what the shocks add. Its spread s(t) grows with time, but not without limit: it settles at σ_u/√(2ω). This is how far from zero a temporary part typically stands. In the running example it is 0.76% of the price for the fast part and 2.7% for the slow one.

## How the parameters were measured

The data are the daily returns of the 68 Dividend Aristocrats used in [the volatility appendix](#sec:volatility), from 2005 to November 2026. Three things are taken out of them:

- **The market's part.** From each share's return we subtract its beta times the average return of all the shares on that day.
- **Quarterly results.** The returns on the day of the results and on the day after it are set to zero.
- **Two crises,** June 2008 to December 2009 and February to December 2020. Their swings are so large that they would decide the result alone.

On what is left we measure the variance ratio over q days, as [Lo and MacKinlay](#ref:lo-mackinlay-1988) do, for each share, and take the average. The model predicts this ratio. If a temporary part i makes up a share θ_i of one day's variance, and keeps a share φ_i of itself from one day to the next, then

VR(q)  =  1 − θ_f − θ_s  +  θ_f·(1 − φ_f^q)/(q·(1 − φ_f))  +  θ_s·(1 − φ_s^q)/(q·(1 − φ_s))

The closest fit has θ_f = 14% with a half-life of 5 days and θ_s = 15% with a half-life of 63:

| days | 2 | 5 | 10 | 21 | 42 | 63 | 126 | 252 |
|---|---|---|---|---|---|---|---|---|
| measured | 0.989 | 0.962 | 0.935 | 0.895 | 0.856 | 0.829 | 0.801 | 0.762 |
| fitted | 0.990 | 0.965 | 0.934 | 0.893 | 0.856 | 0.836 | 0.800 | 0.765 |

These shares are of the 68% of σ² that is the share's own. They are also measured over whole days, and a part that fades within days shows a little less of itself in a day than in an instant. With both allowed for, each temporary part has a tenth of σ², and σ_P is 17.8% when σ is 20%.

**How certain this is.** The fast part is known better than the slow one. Over long periods the method reads too low, even on a random walk, and the correction used for the table removes only part of that. Fully corrected, the ratio for a year is 0.80 instead of 0.76, and the closest fit is 12% with a half-life of 5 days and 10% with one of 20. Up to a quarter both fits give nearly the same ratios. For the wheel the difference is not small: with the second fit, the lead over the stock that [the returns section](#para:edge-from-reversion) finds over thirty years falls from 0.8 points a year to 0.55.

`python code/reversion.py` measures all this from the price data.

## How the program runs the model

The program follows a lot from one call to the next. It keeps track of the two temporary parts and of the lot's depth measured against the permanent part of the price, y = x + u_f + u_s. That depth is an ordinary random walk, as in the first model, with the drift m − σ_P²/2 and the volatility σ_P. The temporary parts move by the formula at the start of this appendix, on grids like those of [the volatility appendix](#sec:volatility). The lot leaves when its depth against the real price, x = y − u_f − u_s, is zero or less on the day a call expires. Every step has a formula, so nothing is simulated.

The strike of a put is set from the week's return averaged over all positions of the temporary parts. So p\* is exactly the share of puts that are assigned in the long run.

**How it was checked.** Both of the exact tests that the article relies on hold to the last digits a computer keeps. In the real-world one an option's expected return is now its delta times μ_t − r at each moment, [eq:delta-return](#eq:delta-return) with μ_t in place of μ. And `python code/wheel_sim.py --scenario temporary` simulates the same price on random paths with a program of its own. The two agree within the simulation's standard error at one, five and thirty years.
