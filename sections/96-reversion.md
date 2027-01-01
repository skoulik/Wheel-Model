# The Third Model in Detail {#sec:reversion}

[The depth section](#para:price-partly-comes-back) describes a third model of the price, in which a part of each move comes back. This appendix holds what is needed to rebuild it.

## How a temporary part fades

Two things happen to a temporary part u at the same time. It is pulled back to zero, more strongly the further away it is, at a rate of ω a year. And random shocks push it, with a volatility of σ_u. Over a very short time dt it changes by

du  =  −ω·u·dt  +  σ_u·√dt·Z

where Z is a draw from the standard normal distribution. This is the **Ornstein–Uhlenbeck process**. Over a longer time t the two effects add up to

u(t)  =  e^(−ω·t)·u(0)  +  s(t)·Z,   s(t)²  =  σ_u² · (1 − e^(−2ω·t)) / (2ω)

([Glasserman](#ref:glasserman-2003)). The first term says how much is left of the value it started with: a share e^(−ω·t). Half is left after a time of ln 2/ω, the half-life. For the fast part this is 5 trading days, or ω_f = 34.9 a year, and for the slow part 63 days, or ω_s = 2.77 a year. After four weeks 7% of a move of the fast part is left, and 81% of a move of the slow one.

The second term is what the shocks add. Its spread s(t) grows with time, but not without limit: it settles at σ_u/√(2ω). This is how far from zero a temporary part typically stands. In the running example it is 0.76% of the price for the fast part and 2.7% for the slow one.
