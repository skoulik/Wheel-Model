# TODO

Open work only. Everything finished, resolved or deliberately descoped lives in
[`DONE.md`](DONE.md), which also carries the map from the old flat numbering (#1–#25) to the
per-part numbering used here. Items are tagged `(was #n)` where a predecessor existed, so the
citations in `drafts/` stay traceable.

**Nothing resolved is kept in this file.** When an item closes its write-up goes to `DONE.md`, and
any figure a still-open item needs is folded into that item rather than left behind as a
hand-forward block. So every entry below is work someone still has to do. Numbers are never
recycled or closed up: the gaps — I-3, I-5, **II-1 to II-30**, IV-5, IV-6, IV-7, INF-1, INF-6 —
mean those items are in `DONE.md`. (IV-6 and IV-7 were added to this list on 2026-08-01, when IV-8 was
numbered around them; they closed on 2026-07-28 and had been missing from it since. IV-5 closed
2026-08-05.)

Sections reference items as "TODO I-1", "TODO IV-2" — at present **no section body carries such a
flag** (checked 2026-08-05), and that is the intended steady state: an in-text flag is a promise to
a reader and should be added only when the text genuinely defers something. Twenty-one live in
`sections/98-bibliography.md`, in the internal field after an entry's anchor, which is stripped at
assembly and so never reaches a reader; they mark the sources that may be cited for their
existence only, and the entries the readings of 2026-08-04 and 2026-08-05 left owing something to
I-7, III-3, IV-3 or IV-9. (Until 2026-08-05 they also marked one unread download; it is read.)

**The bibliography stands at 45 entries** — **20 [F]**, 9 [A], 13 [P] and 3 [R] textbooks — of
which **30 are cited, from 10 sections**. None carries `[cite unverified]` (since 2026-11-17, see
I-7), and every [A] entry still cited — Santa-Clara & Saretto alone — has had its claim checked
against a draft. Those counts move
most weeks and are printed by `python -m examples --references`, so **read them off the checker
rather than from here**; what is recorded here is only the shape, which is that the uncited
remainder is almost entirely §03's.

## Where things stand

Thirteen of the seventeen planned section files exist, plus two appendices: the bibliography
(`sections/98-bibliography.md`, hand-maintained, the only file that may declare a `{#ref:}`
anchor) and the generated reproduction table (`sections/99-reproduction.md`, produced by
`python -m examples --appendix`, never edited by hand). A third, the volatility process's
estimation (`sections/95-volatility.md`), was written on 2026-11-24 and awaits its review
(II-42). A fourth, the third model's (`sections/96-reversion.md`), was begun on 2027-01-01 in II-44's
re-read. Part I is written bar two stubs; **Part II is closed bar II-38 to II-42** —
thirty-six of its items are in `DONE.md`, the latest II-32, II-34 and II-35 on 2026-11-24 — and
since 2026-12-08 it carries a second variant beside the constant-σ spine, the temporary
components of a price that partly comes back (III-1, written into §06, §07, §09 and §10 in
`4e88859`); **Part III and Part IV are unwritten**, and between
them they are still the bulk of what is left besides those stubs and the assembly work.

| part | files | state |
|---|---|---|
| I. Setup | 00 notation · 01 abstract · 02 introduction · 03 prior-work · 04 strategy | written, except 01 and 03 (stubs) |
| II. One asset | 05 entry · 06 depth-process · 07 holding-time · 08 inventory · 09 returns · 10 stability · 11 constrained | **written**; open: II-38 and II-39, the follow-ups to §09's published betas, now steps of II-40's plan; II-40, changing volatility and jumps in the model, now carried by `model.py` with the sections to revise (`drafts/2026-11-21-moving-volatility-plan.md`, `drafts/2026-11-22-model-moving-volatility-plan.md`); II-41, the index's removals from S&P's own record, for II-40's step 2. The temporary components (`Config.temp`, III-1) are written in; their live comparison is §14's (IV-1). Every section carries its citations; §09 went from none to eight on 2026-08-05 |
| III. Many assets | 12 portfolio · 13 correlation | **do not exist** |
| IV. Reality | 14 verification · 15 live-account · 16 outlook | **14 and 15 do not exist**; the outlook is a stub, on disk as `15-outlook.md` |

**This file uses the final numbering** — portfolio §12, correlation §13, verification §14, the
live account §15, the outlook §16 — as of 2026-07-30. It previously used the pre-§11 numbering
with a note saying so, which collided with the constrained section that actually occupies §11 on
disk: "write §11, the portfolio section" was an instruction to overwrite a finished section. The
*file* renames are still deferred to when Part III drafts — `15-outlook.md` becomes
`16-outlook.md` then — and nothing breaks in the meantime because anchors are name-based.

Links into the missing files are registered as **promises** in `sections/claims.tsv`, so
`python -m examples --claims` counts them rather than this paragraph, and each falls due — fails the
check, to be read against the section — the day its anchor appears. Those cross-references are
broken until Parts III and IV land, and that is the assembly-time deadline. `sec:correlation` has no link yet; §02's portfolio
item promises it in words, registered through that item's anchor.

The two missing Part IV sections are **no longer only writing tasks** (2026-12-09). §14 owes
measurements first: Little's law on the ledger, W(H) at the
live window, the model's median at the account's parameters, the cost-basis ledger's residual
in the pricing world, the single-name distribution of I, and the temporary components against
the live lots. They are listed in IV-1 and planned in
`drafts/2026-12-09-verification-section-plan.md`, whose decisions A–F are open. The live figures
come from the scripts in `drafts/tranche-record.md`'s command list (`prices.py`,
`market_regime.py`, `analyze_statement.py`, `live_ledger.py`, `model_vs_live.py`,
`selection_fit.py`, `iv_panel.py`, `per_name_spine.py`), rerun at every tranche.
`drafts/2026-07-27-discrepancy-catalogue.md` is history now, its figures six tranches old.

---

## Part I — Setup

**I-1. Prior work is a stub — the reading is done, the section is not.** The literature pass this
item asked for happened on 2026-07-31 and is written up in
`drafts/2026-07-31-prior-work-literature-pass.md`:
six strands, a twenty-row cross-check of our findings against theirs, eleven harvest items and a
reading list. Nothing in `sections/` was changed by it. Downloaded PDFs are in `literature/`,
which is gitignored — reference copies, not ours to redistribute.

**Read levels bind.** Every source in that list carries **[F]** (full text read), **[P]**
(partial) or **[A]** (abstract or secondary description only). *Do not quote a number from an
`[A]` source without opening the paper.* Merton–Scholes–Gladstein was the live case and **the
prohibition is lifted**: both papers were read in full on 2026-08-01 and the secondary summaries
were wrong, in the direction that helps — [`DONE.md`](DONE.md) records what they actually
concluded. They are the reason the rule exists, and the rule stands for everything else.

**What §03 owes them, stated carefully.** These are the earliest large-scale simulations of
these strategies and a reader may raise them, so §03 should cite them — but **not** as "option
writing underperforms". 1978 has fully covered call writing below the underlying in all eight
strike-by-universe comparisons; 1982 has *uncovered put writing above covered call writing in
all six*, and above the DJ stock portfolio outright at E/S = 1.1 (5.1% against 4.6% semiannual,
at less than half the standard deviation). What both papers actually support is contribution 4:
at model prices these strategies trade expected return for risk, and whether they beat the
underlying ex post depends on the underlying's realised run — which is what MSG say each time,
in almost those words. Two further things §03 can use. Their **insurance framing** (1982 §VI:
the uncovered put writer "is supplying the service of providing insurance … he expects to be
compensated for this service, and the form of the compensation is an expected return in excess
of the return on riskless fixed-income securities") is the clearest general-audience statement
of why a volatility risk premium should exist at all, and it is by Merton and Scholes. And 1982
**restates the 1978 call results over the full 14 years** unchanged — Table 5's covered-call
columns against 1978's Table 7 — so the 1978 conclusion is not an artefact of its window. The
premium-sensitivity half of both papers was **II-27**, which closed on 2026-08-05 and put it in
§09 — both papers are now cited there for the slope, converted to volatility points. **So §03
inherits them already cited**, and its job is the pedigree: what the two simulations were, why
they are the earliest of their kind, and the insurance framing above. Do not restate §09's
conversion or its ~50 bp.

**A second prohibition, and it is likelier to bite than the first** (added 2026-08-01). **Kuang &
Lin (2025)**, arXiv:2512.01123 **[P]**, is the *only* recent academic item on the wheel by name,
so whoever writes §03 will find it and will want to use it — the section needs something to say
about prior work on its own subject. It reports **15.3% annualised, Sharpe 1.08 against 0.62, a
−8.2% maximum drawdown, and a 0% assignment rate** maintained "through strategic option rolling"
over 18.75 years. **Do not cite any of those numbers as evidence.** A short-put programme that
never takes assignment across 2008 and 2020 has not avoided the loss, it has rolled it forward; a
−8.2% maximum drawdown on a short-put book spanning those years is not credible on its face; and
the backtest is in-sample with respect to the dataset its LLM selects from. §03 may cite it **as
existence** — that two arXiv papers name the wheel and neither builds a structural model, which is
N1's evidence — and for nothing else. Svozil (2026), arXiv:2604.13334 **[P]**, is the other; it is
qualitative, contributes no machinery, and is consistent with our regime caveat.

**The one unread download is read, and it settles the choice this item was offering** (read
2026-08-05). [Israelov, Klein & Tummala (2018)](#ref:israelov-covering-the-world) **[F]** was the
global evidence §03's subsection 2 needed, that subsection being otherwise entirely US index data
(BXM, PUT/WPUT, CMBO). The item said: read it, **or** state there that the record cited is US-only
and why. **Take the first branch — the record is global and it says the same thing.** Eleven
indexes, 2006–2015: covered calls returned 6.6% against their underlyings' 7.2%, at 14.8%
volatility against 21.2%, Sharpe 0.45 against 0.33, worst drawdown −45% against −63% — and
*higher* compounded returns, 5.4% against 4.5%, purely through lower volatility drag. That last is
the sentence subsection 2 wants, because it is the honest form of "equity-like returns with less
risk". Their reference list also points at Londono (2011) for the volatility risk premium measured
across eight global indexes, if §03 wants the premium itself shown to be non-US.

**The reading list now has a live counterpart, and §03 writes into it rather than beside it**
(added 2026-08-01). `sections/98-bibliography.md` is the live list — the pass's entries plus the
textbook and foundational sources the sections were already leaning on informally — each with a
`{#ref:...}` anchor, its read level and its local filename. The draft's §8 is the *historical*
list; keep read levels current in the bibliography, not there. Prose cites by anchor and never by
number (see §00's citation convention).

**The readiness measure for this item is the uncited count**, which `python -m examples
--references` prints every run: **an entry §03 never cites should be deleted from the bibliography
rather than shipped.** Read the number off the checker rather than from here — it has fallen
steadily as Part II landed its own citations, and what is left uncited is now almost exactly §03's
own working set.

What remains is writing `sections/03-prior-work.md`, for which §6 of the draft proposes a
six-subsection skeleton. Two things it must carry:

- **The novelty claim is now verified, and it survives narrowed in three places.** No published
  index or academic study tracks the wheel — CBOE's CMBO is the nearest and is *not* it, holding
  a short put and a short call simultaneously and permanently where the wheel alternates and the
  share count is the state variable. But **the ingredients are all standard and §03 should say
  so**: the barrier shift is Broadie–Glasserman–Kou, the tail exponent is the Lundberg
  adjustment coefficient, the first-passage machinery is Siegmund's, grid-monitored knockouts are
  the autocallable literature's daily business. And **"Little's law applied to a portfolio of
  positions" cannot be claimed at all** — Little's own 50th-anniversary paper offers "the dollar
  rate of return on the ith asset in a portfolio of assets" as the canonical illustration of the
  generalised law. What is ours is the *assembly*: the depth process that supplies W, and the
  census that supplies the weighting function.

  **Checked against the copy on 2026-08-04, and it is worse than recorded — which is the good
  news.** [Little (2011)](#ref:little-2011) §3.2.2 does not merely offer a portfolio as an
  illustration of the weighting; it names the entire four-quantity assembly this article is built
  out of: in the financial-assets example "we would know not only the time average dollar return H
  and average dollar return per asset G, but also the average number of assets L and the average
  time of holding an asset, W". That is §08 and §09 in one sentence, published in 2011. His
  closing section then leaves it unclaimed — H = λG "seems full of potential … The applications
  await someone's imagination" (§4.3.2).

  **So §03 writes this as leverage, not as a concession.** The prohibition stands and is
  unchanged: no novelty may be claimed for the identity, and §08 must not imply otherwise. **§08
  already complies as of 2026-08-04** — its H = λG detour closes by conceding that Little's own
  illustration of a weighting is a portfolio of assets, and that what the article supplies is the
  holding time and the census to put into it. §03 must not contradict its own Part II. But the tone that follows from these two quotes is not defensive. The article
  is carrying out an application the field's own authority proposed and left open, on machinery
  fifty years of queueing theory has already stress-tested — which is *why* the results can be
  trusted without a new limit theorem behind them, and is a better sentence than any claim of
  priority would have been. What the article supplies is what Little could not: the specific W
  (a depth process and a first passage) and the specific weighting (the census). **Both quotes are
  short enough to use verbatim** and they are the cleanest way to make the point.
- **Its subsection 4 is the citation half of II-18**, the index/single-name volatility-premium gap.
  **II-18 closed on 2026-08-05 and §09 now carries that gap in prose**, with two citations of its
  own — [Bakshi & Kapadia](#ref:bakshi-kapadia-2003-jod) for the 3.3-against-1.5 measurement and
  [Carr & Wu](#ref:carr-wu-2009) for the mechanism, both **[F]**. So this subsection is no longer
  establishing the fact; it is supplying the pedigree behind a claim the reader has already met,
  which is the division of labour II-23 states. **Do not re-argue it and do not restate the
  numbers.** What §03 owes here is the shape of the literature — that the familiar 2-to-4-point
  figure is an index measurement, that the single-name work is thinner and later, and that
  [Driessen, Maenhout & Vilkov](#ref:driessen-maenhout-vilkov-2009) named the correlation mechanism
  §09 describes without naming. That last is **[A]**, so §03 may cite it for the result's existence
  and must quote no number from it.

The pass's findings finished converting on 2026-08-01, so nothing further is expected to land
here from that document. **This item cannot close until §03 is written.** The citation-graph pass
that would strengthen the novelty claim is **I-6** and deliberately does *not* block this item.

**I-2. The abstract is written last.** `sections/01-abstract.md` is a stub by design; it cannot
be honest until Parts III and IV fix what the article concludes.

**I-4. §02 promises things Parts III and IV must actually deliver.** The list at the head of §02
commits the article to three results that do not yet exist anywhere:

- diversification leaves expected return and expected capital **completely unchanged** while
  removing only the noise around them (item 7 → III-1);
- correlations rising toward one in a crisis is **the mechanism the strategy is most exposed
  to**, not a tail scenario (item 7 → III-2);
- the spine **survives the live account link by link**, and several standard parameter
  conventions do not (item 8 → IV-1).

Either the sections deliver these or §02 is rewritten. Check the list against the finished
Parts III and IV before assembly. **This is now a check, not a rewrite**: II-16 made the other
editing pass over §02 on 2026-07-31, which added the finite account as contribution 6 and pushed
portfolios to 7 and the live comparison to 8 — hence the numbering above. Items 1 through 6 are
delivered and were re-read for stale figures in that pass; only 7 and 8 are still promises.

**Restated 2026-08-06, when R-02-1 rewrote the list** (see [`DONE.md`](DONE.md)). Two things
changed and neither moves what this item checks. The heading is now **"What the article answers"**
and the items are a roadmap rather than a results list, so the word *contribution* survives only in
this file's cross-references — the numbering is unchanged and item n is still item n. And **every
model-output figure left §02**, which retires the third bullet's numeric half: it used to read
"entry law to within a percent, the depth census to within five", which was itself stale — §02 had
said *two* percent and *seven* since the tranche of 2026-07-24, and this item was never updated
with it. The claim §14 must now honour is the qualitative one, "link by link", with the figures
owed to IV-1 rather than to §02. Item 7 was deliberately left untouched, because III-3 and III-4
quote its wording verbatim as the promise Part III has to keep.

**Two of the five promises were withdrawn rather than restated, in the same pass**, when item 8 was
cut back to the account's existence and one clause of verdict — it now says only that the spine
survives link by link, that several standard parameter conventions do not, and that what the
account says about its own success is uncomfortable. What §02 no longer promises:

- the account's advantage came entirely from the excluded lever while the option machinery earned
  nothing distinguishable from zero (was item 8 → IV-2);
- the article shows **which of the model's predictions a career-length track record has no power to
  test** (was item 8 → IV-1).

**Neither withdrawal is an instruction to Part IV.** Both findings are real and measured, and §15
is still the place for the first; what changed is that the introduction no longer spends them
before the reader can hold them. The second is the more consequential, because this item recorded
that *nothing currently delivers it* — so a debt the article had taken on without a payer is now
simply not owed. Whether §14 delivers it anyway is IV-1's call, and it is worth making
deliberately: it is the one promise that was pure liability.

**I-6. A citation-graph pass on the novelty claim, before release.** (From §4's own caveat and
the second-pass list of the literature pass (`drafts/2026-07-31-prior-work-literature-pass.md`);
converted 2026-08-01. **Deliberately not folded into I-1** — see below.)

The novelty claim rests on **negative results from web search**, which is weak evidence, and the
pass says so about itself. It searched for the wheel by name, for covered-call and put-write
holding-time models, for queueing and inventory-theoretic treatments of option positions, for
infinite-server applications in finance, and for averaging-down and accumulation models, across
arXiv, SSRN and the major publishers. That is reasonable coverage of what is *findable* by
keyword; it is not a systematic review, and keyword search is exactly the method that misses a
paper which builds our object under someone else's vocabulary.

**The stronger test is a citation-graph pass** — forward citations outward from the three
anchors, Whaley (2002), Israelov & Nielsen (2014) and Broadie–Glasserman–Kou (1997), on the
reasoning that a prior structural model of the wheel would almost certainly cite at least one of
them and might well match none of our search terms.

**Why it is separate from I-1.** I-1 closes when §03 is written, which is an assembly-time
deadline; this is a **release** gate, and the pass recommends it "before publication, not before
assembly". Folding it in would hold a section that is otherwise ready to close behind a search
that can happen at any time before release. §03 can be written on the evidence in hand provided
it is phrased as N2 requires — the ingredients are standard, the assembly is not — which is a
claim a later pass can only strengthen.

**If it finds something**, the repair is confined to §03's subsection 6. No result in the article
depends on being first, and that is worth saying inside §03 rather than only here.

**I-7. Bibliography entries carrying details nobody has checked against a copy — none tagged, not yet closed.**
(From building `sections/98-bibliography.md`, 2026-08-01. The count moves whenever an entry is
cleared; `python -m examples --references` prints it, and that is the number to trust.)

Every entry the pass supplied came with its bibliographic details; the ones added to cover what
the sections were already citing informally did not, and were reconstructed rather than read off
a copy. Ten were tagged **[cite unverified]**, and `python -m examples --references` lists
whatever carries the tag every run.

**Eight are cleared**, by obtaining copies and reading the details off them: black-scholes-1973,
hull (2021 → **2022**, and it is the Global Edition), little-1961, merton-1973, ross-first-course
(**2018**, 10th ed.), ross-probability-models (**2010**, 10th ed.), chang-peres-1997 and
chernoff-1965. The last two were both cleared on 2026-08-04 and **both had a wrong title and
nothing else wrong** — which is the strongest evidence this item has produced for its own closing
sentence. Chang & Peres carried a serial comma the paper does not have ("Gaussian Random Walks,
and the Riemann"); authors, year, volume, issue and pages were all correct. Chernoff was carried as
"Sequential **Test** for the Mean…", singular, against the printed "Sequential **Tests** for the
Mean of a Normal Distribution IV (Discrete Case)"; journal and pages read off the scan agree, and
volume and year are settled from inside the copy by his own reference [4] — part III of the same
series, *Ann. Math. Statist.* **36** 28–54, 1965, the article immediately preceding this one in the
same volume.

**None is open: both Siegmund entries cleared on 2026-11-17**, the book off its title and
copyright pages and the 1979 paper off its published pages — see their bullets below. **A tag
count of zero does not close this item**: its own conclusion, further down, is that the tag list
was never the risk surface, and that before assembly every entry needs a copy or a named
corroborating source, tagged or not. Until 2026-11-17 the residue after a run of clearings was
two, both Siegmund's:
janssen-vanleeuwaarden-2007 closed with II-29 on 2026-08-04, li-linetsky and
israelov-covering-the-world on 2026-08-05. **Every entry that a *read* could clear is now cleared.**
What is left is blocked on copies rather than on effort: the 1979 paper wants its published
version, since the preprint cannot supply a journal, and the 1985 entry is a **book**, which is why
it is the hardest of all to source.

- **israelov-covering-the-world is cleared** (2026-08-05, `d8a960a`), by the read **I-1** owed.
  It was the most incomplete entry in the bibliography and nearly every field was wrong: carried
  as "Israelov, R. et al. … AQR" with no year, volume, pages or DOI, it is Israelov, Klein &
  Tummala, *Journal of Risk* 21(1):61–89, 2018, doi:10.21314/JOR.2018.394 — every field now off
  the journal's own header, and the level [F].
- **li-linetsky is cleared** (2026-08-05, `8eeef79`; the anchor was `li-zhang`). The read for
  II-23 fixed a *guessed author* — the second author is **Linetsky**, not Zhang, so the anchor had
  been naming someone not on the paper — and put the title and affiliations on a copy, but could
  not fix the venue: the first copy is a bare MiKTeX typescript with no journal header, DOI or
  identifier, so the tag stayed and the year rested on the file's own timestamps (last written
  2014-06-18). **A second copy of the same typescript, carrying an SSRN footer, supplied the one
  missing field** — working paper 2519015 — and the tag came off. The entry cites the working
  paper and does not claim a journal version. This is the second instance of the Janssen pattern
  (a full read that cannot clear a citation), and the first where the *anchor itself* was wrong,
  which is worse than a wrong field: an anchor is what prose cites by.
- **siegmund-1985 is cleared** (2026-11-17), off Sergei's Google Books captures of the title and
  copyright pages: Springer-Verlag New York, © 1985, first printing, ISBN 0-387-96134-8, Springer
  Series in Statistics. **Nothing was wrong** — title, subtitle, publisher, city and year all
  stood as Chang & Peres's list had them — so the book that was "the hardest to source" cleared
  by *confirming* every field, the title included. The preview stops
  after Chapter III; Springer's free front matter supplied the contents, which put the overshoot
  constant at X.4, pp. 224–228. The level stays [A].
- **siegmund-1979** was **never tagged, and was wrong in exactly the way this item says matters
  most**: the title had been silently truncated to "Corrected Diffusion Approximations" for
  "Corrected diffusion approximations in certain random walk problems". Completed, with pages
  701–719, from Chang & Peres's reference list — and then *tagged*, because that is not a copy
  either.

  **A copy arrived on 2026-08-05 (Sergei) and settled the field that mattered.** It is the Stanford
  Technical Report No. 4 of August 1978 — the preprint — and its cover reads "Corrected Diffusion
  Approximations in Certain Random Walk Problems". So the title is now off a source rather than a
  reference list, and it **adjudicates the transposition**: Chang & Peres had it right and
  **Janssen & van Leeuwaarden's list is the one that swapped this title with the 1985 book's**.
  That is the first time two disagreeing reference lists have been settled by a copy, and it went
  the way the *usage* pointed, as this item predicted it would. **The tag stays, narrowed**: a
  technical report cannot supply the journal, volume, issue, pages or the 1979 date, all of which
  are still Chang & Peres's. The level stays **[A]** — cover and front matter only — and §07 quotes
  no number from it.

  **Cleared 2026-11-17, off the published article** (Sergei's captures of pp. 701–719, now one
  PDF in `literature/`). Page 701's header prints *Adv. Appl. Prob.* **11**, 701–719 (1979); the
  issue, 4, is not printed on the pages and comes from the publisher's record on Cambridge Core,
  with DOI 10.2307/1426855. **Every field Chang & Peres supplied was right.** The title is in
  capitals on both copies, so its casing is the one thing no copy fixes, and the entry keeps
  title case. It was then read in full the same day, and is [F].

**janssen-vanleeuwaarden-2007 was the fifth, and it was tagged and cleared within one day** — a
whole life cycle of this item, worth keeping as its worked example. It was tagged 2026-08-04 **by
having been read in full**: the copy is the authors' own typescript (`paperGRWdiffstyleFinal.dvi`,
dvips, March 2007) with no journal header, no volume, no pages and no DOI, so "*Annals of Applied
Probability* 17(2)" came from the pass and the page range was never there at all. **That is the
item's sharpest instance: reading a source cover to cover does not verify its citation, and can be
the thing that reveals the citation was never verified.** It was then cleared the same day, when
II-29 put one of its figures in §07 — and cleared by **the publisher**, since a second typescript
(January 2006) turned out to carry no journal header either. **So neither reading nor re-reading
could have closed it**, which is the strongest statement of the two-independent-checks point this
item has produced. Full details in [`DONE.md`](DONE.md).

The printed count has gone 10 → 3 → 5 → 6 → 5 → 4 → 3 → 2 → 1 → **0**. Every rise was this item working
rather than regressing, and every fall is an entry it has *closed*.

**One entry was born clear**, and it is the standard every entry is held to:
`glynn-whitt-1989-extensions` was added on 2026-08-04 *after* its copy had been obtained and read,
with every field taken off the JSTOR cover page and the article header. It is the first entry in
the bibliography that never needed the tag, and the first added in that order. It cost this item
nothing, which is the argument for obtaining a copy before writing an entry rather than after —
and `carr-wu-2009` and `bakshi-kapadia-2003-rfs` repeated the pattern on 2026-08-05, both clean in
every field on being read.

**A fourth reference list, and it is wrong about the one paper we now hold.** (2026-08-04, from
[Glynn & Whitt (1989)](#ref:glynn-whitt-1989-extensions), read in full the same day.) Their list gives
Little's paper as "A Proof **of** the **Queueing** Formula: L = λW" — two departures from the copy
in front of us, which prints "A PROOF FOR THE QUEUING FORMULA". Everything else in their list that
we can check is right, including Brumelle and Heyman & Stidham, whose details agree with Little's
own list field for field. This instance is the cleanest of the four sampled lists, because we hold
the disputed paper and can simply look. Little's own list, by contrast, was right about Glynn &
Whitt on every field: title, journal, volume, issue and pages.

**Correction, the same day: "volumes have never been wrong" lasted about an hour.** This item
carried, until the Whitt and Glynn–Whitt copies arrived, the generalisation that across the
sampled lists *titles* keep being wrong while volumes, issues and page ranges never had been.
**Glynn & Whitt's list breaks it**, and in the least forgivable place: their citation of *their own
earlier paper* gives "Queueing Syst. Theory Appl. **1**, 191-215", where the copy's page header
reads **Queueing Systems 2 (1986) 191–215**. Pages right, volume wrong, in a self-citation. So the
tally is now five lists, with **titles wrong in three and a volume wrong in one**, and the
generalisation that survives is only the weak one this item started with: *a reference list is a
source with its own error rate, and no field is exempt*. Authors are not more reliable about their
own work — [Little's](#ref:little-1961) own 2011 list is so far the only one with nothing wrong in
it, and that is a sample of one.

**The converse of the Janssen instance arrived the same day, and the count did not move for it.**
Both Little papers were read in full on 2026-08-04. `little-1961` was already among the eight
cleared and had never been tagged; the read confirmed it from inside the copy — title and pages
off the printed article, the journal off its own INFORMS copyright page — and identified the one
field that is *not* from a copy: volume and issue, 9(3), which come from Little's own 2011
reference list. That is the best corroboration this item will ever be offered, an author citing
his own paper, and it is still a reference list. `little-2011` was never tagged either, and needed
nothing: every field is printed on its p. 536 along with the DOI. **So the two independent checks
can pass in either order.** Janssen showed a full read revealing that the citation had never been
verified; Little shows a citation cleared *before* the read and confirmed by it. Neither implies
the other, which is the whole of what this item is about.

**A second reference list is not a second opinion.** Janssen & van Leeuwaarden's list was read on
2026-08-04 and it corroborated chernoff-1965 outright (journal, volume, pages) — but it
**transposes the titles of siegmund-1979 and siegmund-1985**, giving the 1979 *Adv. Appl. Prob.*
paper the book's title and the 1985 Springer book the paper's, while its own body text cites the
two correctly. Both entries above are unchanged, because Chang & Peres and Janssen & van
Leeuwaarden's *usage* agree and only the latter's list dissents. The lesson for the remaining
clearing work: a reference list is a source with its own error rate, and two of them agreeing on
details while disagreeing on which title belongs to which work is exactly the failure a copy
would settle in one look.

**And the copy, obtained the same day, settled it in one look — the other way.** Both lists were
right about chernoff-1965 on every field they carried, and the entry was wrong anyway, on the one
field neither list had been asked about because it had been *paraphrased* rather than copied. So
the two failure modes are independent: corroborating lists catch a field taken from the wrong
place, and only a copy catches a field taken from the right place and mistyped. **Two lists
agreeing is evidence about the fields they agree on and about nothing else.**

**The lesson is that the tag list was not the risk surface.** The one entry actually misleading a
reader carried no tag, because it came from the pass rather than from memory and so was never
suspected. Before assembly every entry needs a copy or a named corroborating source, tagged or
not.

**Titles are the part to check first, and five for five now says so.** Every entry whose details
were put against a source on 2026-08-04 — chang-peres-1997 and chernoff-1965 against copies,
siegmund-1979 against two reference lists, janssen-vanleeuwaarden-2007 against the publisher —
turned out wrong in its title and right in everything else. Four different corruptions of the same
field: a truncation, a spurious comma, a singular for a plural, and a title-casing of a journal
that prints sentence case. Numbers get copied because they look like data; titles get retyped
because they look like prose.

**The fifth arrived on 2026-08-05 and it is a fifth distinct corruption: a dropped subtitle.**
`bakshi-kapadia-2003-jod` was carried as "Volatility Risk Premiums Embedded in Individual Equity
Options"; the copy reads "…**: Some New Insights**". The entry was **never tagged**, like
siegmund-1979 before it, and for the same reason — it came from the pass rather than from memory.
It also gained pages 45–54 off the copy, and its **volume and issue 11(1) remain uncopied**: they
are not printed on the article's pages and come from [Carr & Wu](#ref:carr-wu-2009)'s reference
list — which, in the same line, has the title wrong the other way, printing "Premium" singular
where the copy is plural. **A sixth reference list, and it is wrong about the paper we hold, in
the field this item says always goes first.** The two entries read that day and checked field by
field, `carr-wu-2009` and `bakshi-kapadia-2003-rfs`, were both **clean in every field** — the first
two [A]→[F] promotions to cost this item nothing.

**And a sixth check, later the same day, was the first to *confirm* a title rather than correct
one** — which is the outcome this item wants and had not yet seen. Sergei's copy of siegmund-1979
(the 1978 Stanford technical report) reads "Corrected Diffusion Approximations in Certain Random
Walk Problems", exactly the correction Chang & Peres's list had already supplied on 2026-08-04.
That is not a sixth corruption; it is the first *verification* of one, and it does a second job
besides: it **adjudicates between two disagreeing reference lists**, confirming Chang & Peres and
convicting Janssen & van Leeuwaarden of the transposition. The lesson is the one this item has been
circling — when two lists disagree, the one whose *usage* matches its list is the one to believe,
and a copy is what proves it.

**And the read-level rule caught a figure this item could never have seen** (2026-08-05). §09's
BXM detour quoted "up and down betas of roughly **0.63 and 0.78**" — carried from the literature
pass through II-21 into live prose, **with no citation attached at all**. A citation-based scan
misses that by construction: there is no anchor in the sentence to check a read level against. The
figures were pulled on read-level grounds (their source, [Whaley](#ref:whaley-2002), is **[A]** and
paywalled), and reading [Israelov & Nielsen (2015)](#ref:israelov-nielsen-2015) an hour later
showed **they were also wrong**: BXM's published split is **0.46 up and 0.85 down**, an asymmetry
of 0.39 against the recorded 0.15. **So the worst case is not an unverified entry — it is a number
with no entry at all**, and the check that would catch it is not a bibliography check but a scan
for digits in prose that no source is named for. Worth building before assembly.

**This is still a smaller worry than the read-level rule and a different one.** The entries that
stayed tagged longest were pointers for further reading, and the article quoted no figure from any
of them while they were. The one number
that looked like an exception — β = 0.5826, attributed in §07 to siegmund-1979 — now rests on
**two [F] sources**: chang-peres-1997 prints it to seven digits, and chernoff-1965 supplies an
independent representation, Corollary 1(b)'s Wiener–Hopf integral, which evaluates to the same
−0.5825972. (The value *printed* beside that integral is −0.5824; the discrepancy is his
arithmetic, and §07 says so.) Broadie–Glasserman–Kou carries the constant too. A reader
following a wrong page range loses nothing but time; a reader following a wrong *title* is being
misled.

**And the one entry that *was* on a section's critical path is closed.** §07 now quotes
janssen-vanleeuwaarden-2007's 0.033838 zero-depth limit of [eq:trapped](#eq:trapped), and its tag
was cleared as II-29 was written rather than after — as this item asked, and it is the fourth
entry in the tally above.

**Deadline is assembly**, not §03: a bibliography goes out with the article, and this is the last
thing that should be discovered in proof. Clearing an entry means deleting its `[cite unverified]`
tag, which drops the count the checker prints.

## Part II — One asset

**Closed.** Part II closed on 2026-07-31, was reopened the same day by the literature pass, and was
reopened repeatedly through 2026-08-04 and 2026-08-05 as the sources that pass had only listed were
actually read. It is now closed again with every item written up in [`DONE.md`](DONE.md), and this
time the reopening mechanism is spent: **there are no unread sources left that Part II depends on.**

What the reopening was worth, since the file should record it once rather than leave it in thirty
entries. Four of its items rested on figures computed outside the model and recorded in this file;
**three of those four were wrong** — II-18's count of Carr & Wu, II-25's early-exercise threshold,
and the estimator behind II-20's betas, which turned out right only once its definition was
identified. (2026-12-25: II-25's threshold was right after all, and its correction was the error;
see `DONE.md`, *American vs. European exercise*.) Two sources listed at [A] said something other than what was recorded, one of them
close to the opposite. **The one item whose numbers were checked and confirmed unchanged was
II-19's**, and it was checked because the other three were not. The rule that caught all of it is
the read-level rule, and the pattern worth carrying into Parts III and IV is simpler than the rule:
*a number that has never been recomputed since it was first written down is not evidence, whoever
wrote it.*

One item was opened here after that and is no longer in this part. **II-31**, opened 2026-08-21
against §07's reading of the live account's above-strike lot-time, moved to **IV-10** on
2026-08-26: §07's live paragraph was cut, the text parked under IV-1, and the claim is now §14's
to make or qualify, so the constraint belongs with the section that will carry it; IV-10 closed
on 2026-12-09 (`DONE.md`). Nothing else
reopened Part II until the §09 review of 2026-10-23 opened II-32, which is numerical, moved no
conclusion and closed on 2026-11-24, and II-33, a citation to check, which closed on 2026-11-14.

**II-38. The volatility's swing structure, checked on single stocks and on the index.**
(Opened 2026-11-20, Sergei, II-37's decision 2.) `wheel_sim.py --scenario stochvol` and
`bxm_beta.py` borrow the S&P 500's measured swings — standard deviation of log monthly
volatility 0.50, half-life about two months, a month's return correlating about −0.4 with its
change — for a single stock at σ = 20%, and run the leverage correlation at zero and near the
index's. Measure the same three statistics on representative stocks from NOBL's holdings (the
S&P 500 Dividend Aristocrats) and on the index itself, and say in §09 whether the borrowing
holds. Widened on 2026-11-21 into step 4 of II-40's plan, which measures these on what is left
once earnings days and jumps are taken out, with two terms more.

**The answer is measured; §09 is still to say it.** The borrowing does not hold for a single stock. On the
process fitted to the Aristocrats, at μ = 10% and thirty years, the book's up-beta is **0.79** and its
down-beta **0.99** (`model.py` 0.786 and 0.992; `wheel_sim.py --scenario fittedvol` 0.783 ± 0.005 and 0.992,
2026-12-23), where §09 quotes 0.85 and 0.986 under the index's swings, and 0.76 and 1.00 at one σ.
Conservative: 0.78 and 0.99.

**II-39. The true excess return under changing volatility.** (Opened 2026-11-20, II-37's
decision 3.) Step 1 of II-37 measures the betas, the inventory and the time in the window with
volatility moving, but not the excess return: Black–Scholes at the day's volatility misprices an
option when the volatility moves (a fair price uses the volatility expected over its life, plus
a convexity term), so the ledger would book mispricing as return. It needs proper pricing, and
the exact test excess = Δ̄·(μ − r) − leak gains a vega term. The pricing is step 5 of II-40's
plan, which settles what "fair" means (its decision 4).

**II-40. Changing volatility in the analytic model — in `model.py`; the sections next.** (Opened 2026-11-20,
Sergei: "Perhaps we still need to incorporate sigma change with the stock movement into the base
model … This would involve reviewing all previous results but might be worth doing to better
model the reality.") The simulator shows what the constant σ hides: with the S&P 500's swings
and leverage effect the book holds 13% fewer lots over thirty years (9.9 against 11.3), for 0.97
years in the window against 1.09, and its up-beta reads 0.88 against 0.83 (II-37's plan, step
1's results). What carrying it into `model.py` would take is in that plan's section on the
model's assumptions: a second state variable, the current volatility, shared by every lot and
persistent — a two-dimensional walk and a joint census; the closed forms (the call-grid tax and
its √n law, the two stability boundaries, the ~45bp a vol point) turned into averages over the
volatility's path; and a second priced risk, so a volatility risk premium as a free parameter and
a vega term in the exact test. The expectations are linear and would survive on a 2-D grid.

The representation was agreed on 2026-11-21 and is in
`drafts/2026-11-21-moving-volatility-plan.md`: one
volatility state drives the price and σ_IV is derived from it; jumps up and down, and earnings
as scheduled jumps; fair prices only the stock's own diffusive risk; takeovers not modelled.
Its sequence calibrated the process and measured in the simulator which results move; on those
measurements Sergei chose (2026-11-22) to revise Part II, carrying the fitted process's figures
beside the constant-σ model's, and to extend `model.py` rather than quote the simulator. That is
done (`drafts/2026-11-22-model-moving-volatility-plan.md`):
`Config.vol` runs the walk on a lattice of depth, both volatility factors and the earnings week
(`code/lattice.py`), the sale and the first call period simulated exactly, and agrees with the
simulator within both models' errors on everything Part II quotes, once three shortcomings of the
simulator's own are allowed for: its fair-price tables' grid, its direct estimate of the book's
delta, through both channels, and the order of its same-day events (the plan's *The three
divergences, traced*, 2026-11-23). All three are fixed: the event order and the delta's units
the same day, the grid and the volatility channel's sampling at Sergei's word (`377c87d`,
`640e67e`). What remains: the section revisions with both models side by side — the plan's
*Part II side by side* is their material, the constant column now on the extrapolated near grid
(II-32, in `DONE.md`) — the estimation appendix (`95-volatility.md`), the formula fixes the plan's
owed list names, three sources to fetch, and a full re-read of every section.

**II-41. The index's removals, from S&P's own record.** (Opened 2026-11-21, Sergei: "let's go
with the simpler option (lower bound) for now and write a todo item to download the full data
later".) Step 2 of II-40's plan needs two counts that S&P Dow Jones Indices publishes only as
announcements: the S&P 500 Dividend Aristocrats' takeover exits, for the rate the article quotes
where it introduces jumps, and the members that left on a dividend cut, for the plan's
survivorship decision. For now the rate is a lower bound: the six takeover exits Wikipedia's
table names for 2009–2025, against about 950 member-years from S&P's own counts — at least 0.6%
a year (the plan's step 2). To close it, Sergei saves the January rebalance announcements and the
mid-year "Constituent Change Announced for the S&P 500 Dividend Aristocrats" notices for
2005–2026 from S&P's announcements search into `literature/` (the site refuses automated
fetches); every deletion is then classified by reason, the rate restated as a count, and the
dividend-cut leavers listed for the decision whether they join the calibration for their member
years.

**II-42. Review the volatility appendix, `sections/95-volatility.md`.** (Opened 2026-11-24,
Sergei: "Please move the appendix into place and commit it as is and add a todo item to review
it.") Written the same day on the outline he agreed ("The structure is sound"; every borrowed
idea credited with its bibliography link; the data described by its fundamentals, the scripts
as one current way to rebuild it), and committed **unreviewed**. To do:
- **The review**, paragraph by paragraph, as §09's was.
- **Where its figures come from**, for checking: the data's statistics, jumps and earnings law
  re-run from the cache on 2026-11-24 (`python code/jumps.py`, `earnings.py`,
  `earnmoves.py --recover --feedback`, from the repository root); the fit's parameters, errors
  and distance from `data/aristocrats/volfit-final.json` and `volfit-final-se.json`; the jump
  sizes in local sd at the median state from a scratch simulation of the pinned process
  (median H 0.824, 5% 0.32, 95% 1.59); the model comparisons, identification, group fits, the
  S&P fit, the weights' checks, the block lengths, the clustering table, the earnings term's
  wheel run and the tables' accuracy from the records of those runs in
  `drafts/2026-11-21-moving-volatility-plan.md`.
- **A correction it makes to that plan**: the plan read the jump sizes a↑ = 1.77 and a↓ = 2.02
  as local sd ("averaging two local sd"). They are in units of σ̄·e^(βH), and the fitted
  model's typical H is 0.82, so a down jump averages 1.4 local sd beyond the day's ordinary
  move at the median state.
- **Before it is final**: pin its data-side figures in `verify_examples.py`, skipped without
  `data/aristocrats/` as `bxm_real.py`'s are; decide which displays carry `{#eq:}` anchors,
  each then needing an example script; time a fresh fetch for "Rebuilding the data"; decide
  whether the standard errors are quoted at two-year blocks with the note that they move by up
  to a fifth (as drafted) or at the larger one-year blocks; and whether the fair-prices
  subsection's link to §09's eq:delta-return is acceptable in an appendix meant to stand alone
  on §00's notation. Then §06's structure subsection, which cites it.
- **Its symbols against §00** (found 2026-11-27, writing §06's "A volatility that moves", which
  registers ℓ_f, ℓ_s, σ_t, σ̄, η, κ, z̃ and ξ there): the appendix writes the log volatility H
  (§00's horizon and weighted-law H), the move's push θ (§00's tail exponent), the jumps' growth
  β (the overshoot constant), the jump rates λ↑, λ↓ (the arrival rate), the jump J (call
  periods lived), the persistence φ (the normal density), the shares w (the withholding
  fraction) and the fit's distance D (§11's debit balance). Align it with §06's ℓ, η, κ and ξ,
  and give the rest symbols §00 does not hold.

**II-44. The running example's μ = 7%, to reconsider.** (Opened 2026-12-09, Sergei, on IV-10's
census read on one clock: "As to the articles 7% drift, perhaps we'll need to reconsider this
ballpark number and pick a more realistic one. We'll have to decide on this later.") Read
daily, the live census sits nearer the model at the window's realised drift than at μ = 7% on
every tranche row (IV-1). Two things to weigh before choosing:
- **The realised drift is not the stocks'.** +41.9% is what the held lots earned over their held
  days in a rally window, against −7.5% for the same names over the window (III-1): it is the
  operator's timing, which the temporary components carry. μ stands for the names' own
  long-run expected return.
- **Every Part II figure moves with it**: §07's 2.1-year mean, §10's margins (μ − δ against σ²
  and σ²/2), §09's excess, and the sweeps.

**Measure first, on a longer horizon and a broader universe** (Sergei, the same day). μ is an
arithmetic drift, total return before the dividend is withheld, so a measured mean log return
needs σ²/2 added back. A first look at the series on disk, `data/market/SP500TR.csv`
(1988-01-04 to 2026-11-20, 38.9 years): log total return 10.6% a year at σ 17.9%, so an
arithmetic drift of 12.2%, **with a standard error of 2.9 points**. That error is the crux: a
broader universe of names shares the market's path and barely shrinks it, so only a longer
history does, and nearly four decades still leave μ uncertain by ±3 points. To weigh:
- a century-long series for the level, from a published long-run dataset Sergei fetches;
- whether the article's names, dividend growers, differ from the index, which needs their own
  long histories corrected for survivorship (II-41's leavers), since `data/aristocrats/` holds
  only today's members.

**A published figure for the aristocrats is already held** (Sergei asked for published numbers,
for the aristocrats and for single stocks; read 2026-12-09).
[Watts et al. (2025)](#ref:watts-et-al-2025), Exhibit 9c, p. 9: the S&P 500 Dividend
Aristocrats returned **11.6% a year** in total return from 29 December 1989 to 28 February 2025,
at a volatility of 14.0%, against 10.6% and 14.8% for the S&P 500. Over the last 20 years, nearly
all of them after the index's launch in May 2005 and so free of the back-test's hindsight
(p. 16), it returned 10.4% against 10.5%. Three conversions before any of it becomes μ:
- **The index is equal-weighted** (the methodology, p. 5), and an equal-weighted portfolio's
  drift is its members' average drift. So the index gives the average single stock's μ
  directly: its log growth plus σ²/2 at the index's own σ, ln 1.116 + 0.140²/2 ≈ 12.0% since
  1990, ≈ 10.9% over the 20 years. What a single stock does not share is the index's
  compounding: at σ = 20% its median growth, μ − σ²/2, sits a point below the index's.
- **What the wheel earns depends on μ − r, not on μ** (§09). The 3-month bill averaged 2.68%
  over the first window and 1.61% over the second (`data/market/DTB3.csv`), so both windows
  give a premium near 9 points; the running example's 7% against r = 5% assumes 2.
- **35 years still leave about ±2.4 points** (14.0%/√35). A century-long equity premium, from a
  published long-run study Sergei fetches, is the check on the level.

**Decided 2026-12-11 (Sergei): μ = 10% at r = 5%, a premium of 5 points** — "the forward looking
compromise figure"; "Where needed in the article we could note that it used to be higher
throughout the 20th century and show what that implied." The long-run evidence, read the same
day, each figure as the article's μ − r (log growth plus σ²/2, less the bill's log rate):
- **The 20th century:** [Dimson, Marsh & Staunton](#ref:dimson-marsh-staunton-2026-cfa), US
  1900–2025, 7.6 to 7.9 points ±1.8 (real equities 6.6% geometric, 8.6% arithmetic, sd 19.8%;
  real bills 0.5%), the world about 6.2; [Bessembinder](#ref:bessembinder-2018), every CRSP
  stock-month 1926–2016, equal-weighted, about 9; the aristocrats above, about 9.
- **Two centuries:** the US premium over bonds was −0.6 to +1.6 points over 1800–1899 against
  5.1 to 6.5 over 1900–1999, and 2.3 to 3.8 over 1800–2025
  ([Chambers et al.](#ref:chambers-et-al-2026), geometric); [Taylor](#ref:taylor-2026)'s global
  premium over bills, 2.3 points over 1789–1914 against 6.1 since. Bills ran about a point below
  bonds, and the arithmetic figure adds about σ²/2, 2 points, so the 1800–2025 premium reads
  about 5 to 7 in the article's terms (rough: the 1800s' σ is not given).
- **Forward:** experts' prospective equity–bond premium 0 to 5% (Chambers et al., p. 300), about
  3 to 8 in the article's terms; their advice is a number between the lucky 1900s and the
  disappointing 1800s. Five sits in the middle of that range and between the two centuries.

**Open until it closes:** μ = 10% carried through `Config`, the caches (every lattice and
temporary-components walk is keyed by it), the checks, the figures and the prose —
a plan to agree first — with the 20th century's ≈ 8 shown where a result turns on μ − r.

**The model step is done** (`99bf3bc`, 2026-12-11): constants, caches, checks, appendix and
figures at μ = 10%, every check passing; the prose lags, flagged above each moved `CASES` list.
Where the prose must change its argument and not only its figures:
- §07: the mean holding time is 0.97 y under both volatility models, so the bracket goes; the
  trapped example at σ = 40% sits just past the moved boundary (38.7%), with 0.9% trapped and
  the closed form 34% low, and wants a higher σ.
- §09: cash on cost basis no longer falls through zero (+1.36% at thirty years); the wheel
  trails the same capital in the stock by 0.36 points, and break-even is about 0.6 vol points;
  the dividend sweep's 6% yielder is no longer past the count boundary.
- §10: at g = r_b the account now survives (ν 5.5% against 5%); the σ = 28% example sits
  inside the temporary components' capital boundary (30.7%).
- §11 (revised 2026-12-12): the account at the 30-year capital (8.23) exceeds A* (6.81) and
  never fills on the averages, yet is refused a put on 98.5% of simulated paths; the draw ladder
  is read by leverage alone (one ladder for every account the rule binds on) and turns negative
  past L ≈ 2.19, so only accounts below 4.6 settle there; the ratchet is a factor of three, and
  from an empty book the survivable rule is sold out on 14% of paths by thirty years. Two
  choices of Sergei's: thinning and the census are measured on an added unlevered account of the
  same size, since the levered one is sold out on 37% of paths by sixty years and a sold-out path
  leaves only one side of the comparison (there it read −8.4% on inventory and a shallower book,
  against +2.3% and 4% deeper unlevered); and the debt's tail sits at half the book
  (`wheel_sim.DEBT_TAIL` 0.50), the old quarter having fallen inside the rule's third.
- §15 (revised 2026-12-12): x\* sits 69% below the strike, 1.4% of the thirty-year book past it.

**II-45. Kaplan and Meier's paper, to be found.** (Opened 2027-01-01, Sergei, who looks for the copy.)
Kaplan, E. L. & Meier, P. (1958), *Nonparametric Estimation from Incomplete Observations*, JASA
53(282):457–481, doi 10.1080/01621459.1958.10501452. §07 cites it at [eq:kaplan-meier](#eq:kaplan-meier)
as the estimator's origin, and nobody here has read it. When the copy is in `literature/`:

- read it, and raise its entry in §98 from [A];
- check the title, the issue and the pages off the copy, and remove **[cite unverified]**;
- check what §07 takes from it: the product of the shares that stayed, and the assumption that the
  lots bought recently behave like the older ones, which the abstract, as quoted online, states as
  independence of the lifetime and the time at which an observation is cut off.

## Part III — Many assets

Neither file exists. This is Stage 3 of the restructure and the largest single block of
remaining work. Both sections have their inputs already measured or already derived; what is
missing is the derivation and the prose. **III-3 is not a third section** — it is a constraint on
how the other two are written, and it is recorded now precisely because it must bind before they
are drafted rather than be discovered afterwards.

**III-1. Write §12, the portfolio section** (`{#sec:portfolio}`). It owes five things:

- **A pointer §04 now makes, added 2026-09-07.** §04 names the Dividend Aristocrats index and
  warns the reader not to read its volatility as the asset's, on the ground that the model follows
  one lot at a time and what carries a lot away from its strike is its own stock's price, so σ is
  "always a single stock's, however many lots an account holds; [the portfolio
  section](#sec:portfolio) takes up what holding many of them changes" (wording of 2026-12-22).
  §12 must actually say that: diversification averages *across* lots
  and never enters the per-lot depth walk. It is one sentence and it is load-bearing, because
  without it §04's caution and §12's diversification result look like they contradict each other.
  Measured sizes for the contrast are in `python code/market_regime.py` — the aristocrat index at
  **14.4%** and the live account's own hundred-name basket at **14.6%**, against the article's
  single-name 20%.

- **The diversification result** §02 promises: expected return and expected capital are
  unchanged by diversification, which removes only the variance around them. Little's law needs
  no independence assumption and so carries over directly; the statement to be careful with is
  what *does* change. **III-3 names one thing that does, and the literature quantifies it**: the
  premium, which is a single-name price and not an index one.
- **The distributional claims the single-name analysis handed forward** (was #1). The article
  states that ±√I\* and e^(−I\*) belong to a diversified portfolio of independent wheels, not to
  one name — on one name the inventory is nothing like Poisson (at μ = 10%, over thirty years from
  empty: Var/Mean ≈ 6.7, P(I = 0) ≈ 11% against Poisson's 0.2%; `wheel_sim.py --scenario base`,
  2,000 paths). §12 is where that promise is redeemed.

  **§12 carries the figure, and §08 no longer sketches the shape in words** (Sergei,
  2026-09-18). §08's closing subsection used to assert the distribution — "heavily skewed,
  with long empty stretches punctuated by deep pile-ups, and its variance runs several times
  its mean" — which is a blurred quotation of this bullet's own numbers, checked by nothing
  and stated three sections before the machinery for it exists. A graph there was considered
  and declined on the same ground: a picture of the single-name histogram would redeem this
  promise in §08, more persuasively than the prose and on no more machinery, and §08 is
  analytic throughout while the only source is `wheel_sim.py`'s Monte Carlo. §08 now keeps
  only what it owns — the mechanism (one price path, so the book empties on recoveries and
  piles up on falls) and the two failed hypotheses — and hands shape, numbers and picture
  here together.

  **The figure is cheap once §12 is written.** `wheel_sim.py` already accumulates the full
  histogram of I as `agg.inv_hist`, and already prints both contrasts against it — `P(I=0)`
  beside Poisson's e^(−mean), and `Var(I)/Mean(I)` beside 1.00. The figure this bullet wants
  is that histogram drawn against a Poisson at the same mean. It would be the article's first
  figure fed by the simulator rather than by `model.py`, so it needs an example module of its
  own to hold the frozen case and the `FIGURES` entry.

  **Do not redeem it with the distributional Little's law.** (Added 2026-08-04; the statement is
  in [`DONE.md`](DONE.md) under II-30, and §08 now names the result and why it does not apply.) There *is* a distributional form — N distributed as Λ(W) — and it looks like exactly
  the tool for this bullet, which is why it is worth naming the reason it is not: it requires
  **FIFO departures**, and a wheel violates that on one name and on a book, since lots leave by
  depth and never by seniority. The Poisson result §12 owes comes from the infinite-server
  structure with independent arrival streams, which is a different argument with different
  hypotheses, and the derivation has to be that one.

  **Two leads, and the review settles both without the paywalled original** (2026-08-04).
  **Brumelle, S. L. (1972). A Generalization of L = λW to Moments of Queue Length and Waiting
  Times. *Opns. Res.* 20:1127–1136** is, by its title, the second-moment extension — the object
  this bullet needs, since §12 must produce a variance and not a mean. It is paywalled and nobody
  has opened it, and **it does not need opening**: [Whitt (1991)](#ref:whitt-1991) §6(4) **[F]**
  describes it as relating "the higher moments of the time-stationary number in queue **in a
  G/G/s model** to the higher moments of the customer-stationary waiting time". That description
  is enough to close the lead rather than pursue it — the moment relation is a *model-specific*
  application, not an assumption-free identity like H = λG, and the wheel is not G/G/s. Cite
  Whitt for the existence of the result if §12 wants to note that moments have been done; do not
  reach for it as machinery. The same paragraph gives Brumelle's better-known product, the
  workload formula EV = λ[E(SW) + E(S²)/2].

  And **Glynn & Whitt's §5 CLT** is worth knowing exists but is **not** this bullet's tool either:
  it describes the fluctuation of long-run *averages* around their limits, not the marginal
  distribution of I at a point in time. Confusing the two would produce a confident wrong answer.
  Whitt §8(4) also pins down the distributional version precisely — Q′(0) =<sup>d</sup> Π(λW₀) for
  a rate-one Poisson process Π independent of W₀ — and says it "seems most useful when the arrival
  process is a Poisson process", with FCFS required for the underlying equivalence. So the
  distributional law delivers a *mixed* Poisson under conditions the wheel fails, while the
  infinite-server argument delivers a plain Poisson under conditions it can meet. Two different
  results; §12 needs the second.
- **Position sizing** (was #6). The model sells exactly one put per period regardless of
  capital. A practitioner-facing subsection on sizing against total capital belongs here, and
  the warning it must carry is that capital demand is bursty and heavy-tailed, so **sizing
  against mean capital is precisely the mistake**.

  **Quantified 2026-07-29 (II-7), and the warning has a second half that is worse than the
  first.** The mistake is not only that demand is bursty *around* its mean: the mean itself is a
  near-singular function of two parameters nobody knows exactly. At μ = 10% (TODO II-44, §11) A\*
  runs **3.31 / 6.81 / 13.41 / 26.58** across σ = 15/20/25/30% and diverges at 38.7%, a local
  elasticity of **2.8** rising to a 3.0 secant by σ = 25% — a 1% relative error in the volatility
  estimate is a 2.8% error in the equity required, and the sensitivity worsens as volatility
  rises — while the dials the operator actually chooses (p\*, the cadence, n) move it
  proportionally and predictably. Sized for the running example and run on a σ = 25% stock, an
  account retains **51% throughput**. Both halves belong in this subsection: the distribution
  around the mean, and the fragility of the mean — and §11 found the first already biting on one
  name, an account above A\* refused puts on 98.5% of simulated paths. Anything quoting the
  elasticity must say which of 2.8 and 3.0 it means.

  **Cadence is the third sizing dial, handed here by II-19** (measured 2026-07-31, recorded in
  this item 2026-08-01 so the figures sit where the work is; at μ = 10% since TODO II-44). Capital
  per name is **8.23** share prices at weekly cadence against **2.52** at quarterly, at 4.15% and
  3.06% over the risk-free rate, the difference being the exposure the calls sell — so a
  100-share-price account carries **12.2 names doing 126 lots/yr, or 39.7 names doing 31.7
  lots/yr**. **Cadence buys names by giving up throughput.** It is *not* a capital-efficiency gain:
  capital per lot of throughput **rises 4.0×** as cadence slows, from 0.79 to 3.15. §09 states the
  invariance and points here; this subsection owns what an operator does with it. **The sizing
  argument may not assume the extra names reduce variance** — that is the distributional claim two
  bullets up, which §12 has to *derive* before sizing is allowed to spend it. II-19 stated the
  same prohibition from §09's side, where the answer is simply not available.

  **II-19 closed on 2026-08-05 and §09 now makes the handoff explicitly**, so this bullet inherits
  a promise rather than an opportunity: the section's new cadence subsection states the invariance,
  gives the capital figures, and says in as many words that a given balance "runs a few names
  quickly or many names slowly, at the same return", pointing here for what an operator does with
  it. **All four rows are now frozen cases** in `returns_benchmark.py` and `returns_capital.py`
  rather than figures measured once outside the harness — and they were re-derived through the
  fixed harness (INF-6) and reproduce the table above exactly, so the numbers in this bullet are
  confirmed rather than merely inherited.
- **The live book's width** (was #24, figures restated 2026-07-27, re-measured 2027-01-02). The
  account sells puts across **114 names while holding inventory in 42**, so put margin is
  **25.8% of Track B capital** against the single-name model's 1.6%. The share has drifted down
  from 31% because Track B capital rose on the inventory mark, not because the book narrowed —
  the inventory-name count held at 34 for three refreshes, reached 37 only with the fifth
  tranche's assignments, 41 with the seventh's and 42 with the eighth's, while the put book kept
  widening. No script prints the two counts.
  Premium is generated across a far wider book
  than the inventory it creates. This is the structural difference that most damages
  comparability: **any direct comparison of Track A yields between model and live account is
  meaningless without it**, which makes it §12's business and a caveat §14 must reference.
- **The pooled comparison's misfit is the drift, not σ: the held lots earn a drift their names do
  not have** (added 2026-08-21 as a σ-pooling hypothesis; tested 2026-12-08 by
  `code/per_name_spine.py`, figures at the seventh tranche). `model_vs_live.py` fits one σ and one
  drift across **110 names**, and the model exits lots too fast and holds them too shallow. The
  hypothesis here was that pooling σ causes it, since inventory self-sorts onto the volatile names
  (σ 30.1% at the median put write, 35.5% over the lots held). **The experiment refutes it.**
  Evaluating each lot at its own name's σ and mixing over the lots held moves survival by about a
  point and mean depth from 0.097 to 0.107:

  | 69 lots, 41 names | S(30d) | S(60d) | S(90d) | S(180d) | S(365d) | mean depth | gap below K |
  |---|---|---|---|---|---|---|---|
  | live | 70.0% | 51.3% | 34.0% | 11.3% | 11.3% | 0.158 | 0.033 |
  | pooled σ, pooled drift | 47.3% | 31.7% | 23.7% | 11.2% | 4.4% | 0.097 | 0.017 |
  | each name's σ, pooled drift | 46.5% | 30.8% | 22.9% | 10.8% | 4.5% | 0.107 | 0.017 |
  | each name's σ and window drift | 59.2% | 46.5% | 40.0% | 28.9% | 22.1% | 0.209 | 0.017 |
  | each name's σ, μ = 7% | 57.8% | 44.6% | 37.7% | 25.9% | 18.2% | 0.179 | 0.017 |

  **The depth column sets a book read every day against a model read once a period** (found
  2026-12-09 under IV-10). `per_name_spine.py` mixes `depth_census`, which holds each lot at its
  depth when its call is written; read daily, as `model_vs_live.py`'s T3 now reads it, the
  pooled row's 0.097 is 0.129. Moving this script to `model.daily_census` is owed before §14
  quotes the table; the mixing weights need its below-strike lot-days per arrival, which it
  does not yet return.

  **No constant drift fits.** At the drift measured over held days the model empties the book too
  fast and keeps it too shallow; at the names' own drift, or the article's, it holds lots too long
  and too deep. The live book does both: half its lots gone by 60 days, then a tail flat at 11.3%
  from 180 d.

  **Because the held lots earn a drift their names do not have.** On the same lot-days, held lots
  rose at **+41.9%/yr**, while the same names over the whole window fell at −7.5% (−6.3% on the
  days neither held nor in the month before an entry), after falling at −146%/yr in the month
  before each entry. Under the model's walk the held days are a window set by stopping times —
  assignment, then call-away or the window's end — and earn the name's drift in expectation. The
  gap, **+49.4 points**, is reversion after entry: bootstrapped 90% CI +38.4 .. +66.0 clustered by
  name and +14.0 .. +84.1 clustered by calendar month, P(gap ≤ 0) 0.0% and 1.1%. It is the
  spine's view of what the ledger calls entry timing (+39.3% on IV-2's ladder): one phenomenon, the
  operator buying falls that revert, which a constant-drift walk excludes by construction.

  **What survives of the old bullet:** E[W], E[I] and the census are per-name quantities, so a
  book is a weighted sum and no formula changes — but σ was not what needed it. **The gap at
  assignment is the jump tail, not aggregation**: the model's gap below the strike is 1.7% under
  every variant, at the live median (1.5%) and half the live mean (3.3%), which is the tail P5
  tracks. (Until 2026-12-08 `model_vs_live.py`'s T2 set the live gap below the strike against the
  model's drop from the spot the put was sold at, 6.1%, and read the model as landing assignments
  twice too deep. The first version of this bullet repeated it. On the spot's side the account
  lands deeper too, 9.2% against 6.1%, partly because its strikes sit further out: k 0.938 against
  the model's 0.955 at p\* 9%.)

  **The excess has a profile, and it is not a fading bounce** (`per_name_spine.py`, by days since
  entry, excess over the name's own drift, 90% CI by name):

  | days since entry | −30..−1 | 0..6 | 7..13 | 14..29 | 30..59 | 60..89 | 90..179 | 180+ |
  |---|---|---|---|---|---|---|---|---|
  | lots | 69 | 69 | 55 | 51 | 45 | 33 | 21 | 7 |
  | excess, per year | −145% | +103% | +2% | +47% | +40% | +69% | +67% | +24% |
  | 90% CI | −169 .. −123 | +32 .. +183 | −53 .. +58 | +15 .. +79 | +7 .. +75 | +24 .. +119 | +32 .. +99 | +2 .. +65 |

  A week's jump — about +2% — then a quiet week, then an excess of roughly +40% to +70% a year
  that persists while a lot is held; cumulatively +4% by day 30, +8% by 60, +13% by 90 and +27% by
  180. A lot still held on day k has not been called away, but under the walk its next returns
  are unbiased all the same, so each bin is a fair test; the later ones hold the slower lots.
  **The puzzle it leaves:** lots rising this fast should exit *faster* than the model's walk at
  the pooled drift, and they exit slower. Coverage does not explain it — held lots have a call
  open on 96.3% of weekdays after the delivery day, 70% of them struck at the basis, 21% above
  and 9% below (`model_vs_live.py`'s T3, IV-10) — so the
  call strikes above the basis, the first call's lag after assignment (a median 3 d) and the
  survival comparison's clock (S(30 d) against the model's first 25-day period) are the
  candidates, and any post-entry drift has to be fitted with them in place.

  **Open: whether the article models the post-entry drift.** Either a lot's drift as a function
  of time since entry, fitted to this gap and set beside the constant-drift spine, or the gap
  reported in §14 as the live finding, with the model kept as the no-predictability benchmark
  against which the timing edge is measured. P8 is the regime test of the same thing: the
  reversion is what a sustained drawdown would remove.

  **Before any fit, read `drafts/2026-12-08-post-entry-drift-sweep.md`** (Sergei asked for the
  phenomenon understood first). The +49 is a mixture:
  - **A first-week reversal** with a literature and a mechanism behind it — the return to
    liquidity provision after large falls, larger when volatility is high.
  - **A multi-month excess** the literature does not lead one to expect. Against the traded
    universe on the same days it is +27 (90% CI +15 .. +44); lots entered in 2026 carry +69
    against 2025's +26.

  Rules 4 and 6 point the right way and cannot be separated at 69 lots. Fitting one drift to the
  whole would bake a regime in as structure. **The excluded names are not part of this**
  (Sergei, 2026-12-08): they are a different universe from the one modelled, so their lots are
  never counted back in. Survivorship is a concern only if a name in the current universe stops
  being an aristocrat; watch for that at each tranche.

  **News splits the multi-month part** (2026-12-08, the same note). Lots with an earnings date in
  the month before entry are 30; lots without are 34. Five NVO and TRI lots are left out, since
  those names file no 8-Ks. After the first week, the no-news lots run +69%/yr above their names'
  drift and the earnings lots +34%. The difference is −36 points (90% CI −62 .. −7), which is
  Chan's (2003) no-news reversal. The first-week bounce is larger after earnings, but not
  distinguishably so.

  **The aristocrat index takes most of the multi-month part** (2026-12-08, the same note). Each
  lot's beta comes from the year before entry. Against SPY or NOBL, the market's share of the fall
  into assignment is about zero at the median, so few assignments here come from market-wide
  falls. There are three plunge episodes: March 2026 (both), September 2026 (NOBL alone) and
  November 2026 (SPY alone). Lots entered in one rebound hardest, mostly with the index, and they
  are two or three V-shaped episodes rather than ten draws. Net of beta × NOBL, the excess after
  the first week is **+18 points (90% CI +4 .. +35)**, against +45 over the names' own drift and
  +27 net of SPY. Much of the multi-month part is the aristocrat style recovering from its own
  dips, twice in 2026. That is the regime, and a model cannot assume it. Every plunge in the
  sample came back; P8 and III-2 wait for one that does not.

  **Net of the index, news decides what is left** (2026-12-08). After the first week, lots that
  fell on earnings carry +8% [−10 .. +32] above beta × NOBL. Lots that fell without news carry
  **+46% [+26 .. +69]**, a difference of −38 (P 96%); net of SPY it is −41. A fall on news looks
  permanent and a fall without news transient, which is the shape of a price with a permanent
  and a temporary component. The first-week bounce leans to the earnings lots (+82%, borderline).
  Sergei wants both effects placed in the model by theory rather than fitted to the lots.

  **By kind of news** (2026-12-16, IV-12). Counting any Item 2.02 8-K as earnings, not only the
  picked date, moves one lot of 63, and no figure moves more than a few points. The no-news lots
  split by whether another material 8-K was filed in the month before entry. Net of beta × NOBL,
  after the first week: earnings +9% (31 lots), another 8-K +25% [−4 .. +61] (15), nothing filed
  **+69% [+54 .. +91]** (17). Falls on other filings sit between, as in the universe. In the
  wider universe of 212 the no-news drift reversion of step 1 below does not appear; IV-12 holds
  the figures and the open question it raises for the slow component.

  **Step 1, from returns alone** (2026-12-08, `drafts/2026-12-08-transient-component.md`). The
  calibration universe is 68 aristocrats from 2005, with no wheel lots. Net of their own
  equal-weight index:
  - **No-earnings drifts down revert, slowly.** A 20-session drift down without earnings gives
    back about 11–12% of itself over two to three months (90% CI +4 .. +22% at 63 sessions, the
    2008–09 and 2020 crises excluded).
  - **Earnings drifts and single-day shocks do not.**
  - **The temporary share is sizeable.** The residual variance ratio is about 0.78 at six months.

  That is the temporary component the theory needs, with the sign of the news split. Its size
  accounts for perhaps a fifth of the live no-news excess, a rough figure not matched lot by
  lot. Nothing in the universe reverts within a week, so the live first-week bounce needs
  another mechanism; price pressure at option expiry is the untested candidate. The theory's
  literature is catalogued in the bibliography as [P] reads: Fama & French (1988), Poterba &
  Summers (1987), Lo & MacKinlay (1988), Campbell, Grossman & Wang (1993) and Llorente et al.
  (2002).

  **Step 2, the theory's prediction for the wheel** (same note). The universe's variance ratios
  fit two temporary components, beside a permanent random walk:
  - **fast:** 14% of daily residual variance, half-life 5 sessions;
  - **slow:** 15%, half-life 63 sessions.

  A Kalman filter on each live lot's own pre-entry price path then predicts the post-entry
  excess. Earnings windows count as permanent, and nothing is taken from the lots. In log terms,
  net of beta × NOBL:
  - **First week:** predicted +11 .. +14%/yr, realised +20 .. +52%.
  - **Afterwards, earnings lots:** predicted +3%, realised +5%, which is close.
  - **Afterwards, no-news lots:** predicted +4%, realised **+39%**, ten times as much.

  So the theory places both effects, short and long, with the right shape. The no-news excess
  beyond it is the operator's selection or the window's regime, and stays a measured number
  beside the model. On the universe's own 20-session drifts the Gaussian filter gives back about
  half of what the event study measures, likely because it treats large smooth drifts as no more
  transient than small ones.

  **Fat-tailed permanent shocks do not close it** (2026-12-08, same note). The refined filter is
  a two-regime Kalman with jump days at 11.7%, fitted to the universe's tails, and it moves the
  predictions by a point or two of the fall. Checked event by event on the universe:
  - **No-news drifts:** the theory has the size of the reversal roughly right, about a tenth
    over three to six months, but not its timing. The data give back almost nothing in month one
    and most in months two and three. That delayed reversal is a shape no sum of AR(1)
    components can make.
  - **Earnings drifts continue:** −10% of the fall at 42 sessions, which is underreaction to
    news. The live earnings lots show no such continuation.

  The live no-news gap, ten times the theory, is untouched.

  **Expiry price pressure is not the first-week bounce** (2026-12-08, same note). On the
  universe, a large one-day fall on a monthly-expiry Friday gives back about 9% the next session
  (90% CI +4 .. +14%), and nothing lasts the week. Week-long falls into any Friday do not revert,
  and the ordinary Fridays where most weekly puts expire show nothing. The bounce needs no extra
  mechanism. Net of beta × NOBL the live first week is +57% (90% CI −9 .. +125), which is
  consistent with the theory's fast component at about +13%. The raw first week's +103% is
  mostly the index's own rebound.

  **Where the two effects sit:**
  - **Short:** the fast temporary component, plus the index's rebound.
  - **Long:** the slow component, plus a no-news excess the theory does not reach, which is the
    operator's selection or the regime.

  **The plan to carry them in the model is agreed** (2026-12-08,
  `drafts/2026-12-08-model-temporary-components-plan.md`): `Config.temp`, a variant beside the
  constant-σ model.
  - **Price process:** the name-specific part of σ² carries the two temporary components, both
    carried exactly (the fold of decision B was withdrawn; see below).
  - **Strike:** set from the unconditional law, so p* stays the long-run assignment rate.
  - **Scope:** kept separate from the moving volatility.
  - **Article:** in Part II, with no second stream of brackets.

  Following Lo & Wang (1995), σ is the diffusion coefficient, so the premiums stay fair; the
  real-world exact test generalises to the book delta times the stock's conditional excess
  return.

  **Built so far** (2026-12-08): `Config.temp` and its walk, at zero share the constant model to
  floating point; both exact tests, the real-world one as `model.temp_delta_excess`, holding to
  about 1e-15 at every horizon; and `wheel_sim.py --scenario temporary`, the independent
  simulation, both components exact.
  - **The simulation rejected the fold** (decision B), and both components are now carried
    exactly, as two node dimensions. Folded, the walk held 1.6% more lots at 30 years and read
    the excess 15bp low (13 standard errors). The folded increments' variance piled up period on
    period where the true ones telescope, and the fold lost the repeated selection: a lot still
    held at a call date is one whose fast component sat low, which comes back.
  - **Carried exactly, the excess agrees with the simulation within one standard error** at 1,
    5 and 30 years in both regimes. The short-horizon gaps left in single components (lots
    held −1.5%, premiums +3.6% at one year) are the same at constant σ: how the two treat the
    window's edges, which cancels in the excess.
  - **The running example side by side** (`drafts/2026-12-08-temp-side-by-side.md`). The wheel's
    excess is its delta times μ − r, the same delta times the ledger's convexity (s₁² + s₂²)/2,
    and the covariance between delta and the conditional drift, which is the selection:
    +95bp a year at 30 years and +219 at one (Standard).
    - **Against the stock in the same model the wheel now leads**, +76bp at 30 years, where at
      constant σ it trails by 13. Its break-even volatility spread turns negative (−1.4 points).
    - **Mean holding** falls from 2.03 to 1.51 years, the median staying at eight weeks.
    - **Halving the shares** still leaves the wheel 30bp ahead at 30 years.
  - **The capital boundary** (`model.temp_boundaries`): the components' increments telescope, so
    e^(−α(u_f + u_s)) is an exact eigenvector of the tilted step and both boundaries take σ_P² in
    σ²'s place, with no Jensen term. The walk agrees: a cohort's capital at σ = 28% grows at
    +1.73% a year in its hundredth year against σ_P² − m = +1.74%.
  - **In the article** (decisions F–H of the plan, Sergei, 2026-12-08): §06's "A price that
    partly comes back" (the process, its parameters from `code/reversion.py`, the 0.41%
    convexity); §07's paragraph on holding; §09's "A second answer: falls that come back", the
    selection against the same capital in the stock, its closing made conditional on one σ;
    §10's boundaries in permanent variance.
  - **Open:** step 7, §14's live comparison, now carried by IV-1 (2026-12-09) with the rest of
    §14, whose plan it is part of.

  **This is additive to `DONE.md` #9, not a reopening of it.** That decision — no mixture
  parameterization is needed, since depth dependence plus the common path generates the fast,
  metastable and trapped regimes from a single q(x) — is about the *shape* of the holding-time
  distribution on one name and still stands. This bullet is about the *level* of a pooled
  cross-name comparison, which #9 did not address and had no evidence bearing on.

  **The live inventory sits astride §10's first boundary, and which side it falls on depends on
  which drift is used** (added 2026-08-21). At the article's μ = 7% and δ = 2.5% that boundary is
  σ below **30%** ([eq:count-criterion](#eq:count-criterion)), and the book's
  σ averaged over its lots is **35.5%** — past it, ν negative, and
  [eq:trapped](#eq:trapped) predicting a positive permanently-trapped fraction.
  At the window's realised drift the same names are comfortably inside it, and on their own
  whole-window drifts 24 of the 41 held names sit past it, which is why that row of the table
  above still holds 22% of lots at a year. So the drift ambiguity
  IV-1 already flags for the census — model mean depth 0.211 at the article's μ against 0.129 at
  the realised one, both read daily as the live book is — decides something qualitatively larger
  for holding time: **whether the
  model's answer for the deep live lots is "slow" or "never"**, which is a regime change and not a
  shift in a number. Every refresh has moved that fork, and the drift is what swings: measured
  lot by lot it has run +25.5% → +30.7% → +41.6% → +29.4% → +37.1% → +41.9% over the six rows,
  while σ stayed within 34.4–35.9%. 35.5% is still well past 30% and +41.9% far inside, so the
  choice between the two readings matters as much as when this was written. (Weighted by lot
  value, as until 2026-12-08, the drift read 13 to 15 points higher on every row.)
  This is a second reason the aggregation has to be per name: 35.5% is itself a
  pooled figure, and a real book will straddle the boundary with some names each side, which no
  single σ can represent. Compute the trapped fraction from [eq:trapped](#eq:trapped)
  per name rather than estimating it — the closed form runs about 8% low and inherits β's problem,
  so §07's own guidance is to run the walk.

**III-2. Write §13, the correlation section** (`{#sec:correlation}`). Two results:

- **Common-shock arrivals** (was #11). Assignments across a portfolio of wheels cluster on
  market-wide drawdown dates. Exits diversify across names; **arrivals do not**. A
  portfolio-level model needs a systematic component in p, and the sting is the timing: bursts
  arrive exactly when capital is scarcest. Clustering is measured in the live book and waiting
  to be used.
- **Correlation → 1 in a crisis**, framed as §02 promises it: the mechanism the strategy is
  most exposed to, not a tail scenario. Every diversification benefit claimed in §12 is a
  benefit that fails in exactly the state that matters — **and the premium never paid for it**,
  which is III-3 and is the sentence that joins this section to §12.

**III-3. §12 and §13 are the same fact seen twice, and Part III has to be written that way.**
(Divergence D6 of the literature pass (`drafts/2026-07-31-prior-work-literature-pass.md`);
converted **speculatively** on 2026-07-31, before either section exists, because it constrains how
they are written — recording it afterwards would be recording it too late.)

**The promise.** §02's contribution 7: diversification "leave[s] the expected return and expected
capital *completely unchanged* while removing only the noise around them — and … correlations
rising toward one in a crisis is not a tail scenario but the mechanism the strategy is most
exposed to." One sentence, two clauses, currently reading as two topics.

**The quantity side is safe.** Little's law is additive across streams and needs no independence
assumption, so E[I] = λ·E[W] carries to a book of N names directly, and H = λG with it. Nothing
about the expectation half of contribution 7 is in danger.

**And it is a named corollary, not an appeal to linearity** (added 2026-08-04 from
[Little (2011)](#ref:little-2011) **[F]**, §2.2.3 Corollary (3); the 1961 paper has the same
result for priority classes on p. 387). For mutually exclusive classes k — one per name, for us —
L<sub>k</sub> = λ<sub>k</sub>W<sub>k</sub> holds class by class, and the aggregates are
λ = Σλ<sub>k</sub>, L = ΣL<sub>k</sub>, **W = Σ(λ<sub>k</sub>/λ)·W<sub>k</sub>**. Two things §12
should take from that. The book-level law is a *theorem* about a decomposition rather than a
restatement of "expectations add, so it must be fine" — worth a clause where the diversification
claim is first made. And **the book's mean holding time is the arrival-weighted average of the
names', not the plain average**: a book that runs a fast name at high cadence and a slow one at
low cadence has a book-level W nearer the fast name's. §12 does not currently quote such a number,
and this is the rule if it starts to — including in §11's capacity formula, where E[W] is the
denominator and a mis-weighted book average would propagate straight into λ_eff.

**The price side is not, and the literature names the mechanism.** Driessen, Maenhout & Vilkov
(2009): the index variance risk premium is substantially a **correlation** risk premium, and the
components do not carry it. II-18 supplies the magnitudes — SPX **3.3 points** against
**1.07–1.5** for single names — and **that gap is the correlation premium**. So a diversified book
of single-name wheels collects the **single-name** premium, the small one, while in a crisis, as
correlations rise toward one, it carries **index-like** risk.

**This section's anchor is no longer an abstract** (2026-08-05). The paragraph above rested on DMV,
which is **[A]** and must stay that way, with the magnitudes borrowed from elsewhere — a weak
footing for Part III's central claim. [Carr & Wu (2009)](#ref:carr-wu-2009) is now **[F]** and
carries the same structure independently: index variance risk premiums are strongly negative and
highly significant on every index they measure (S&P 500, S&P 100, Dow), single-name premiums are
much smaller and far noisier, and the cross-section is organised by each name's **market-variance
beta** with an intercept indistinguishable from zero. They conclude there is "a systematic variance
risk factor in the stock market that asks for a highly negative risk premium" which individual
names carry only in proportion to their exposure to it. **That is "index-like risk, single-name
pay" derived rather than asserted**, and §13 can now make the argument from an [F] source and use
DMV only for the name of the mechanism. Their measured Sharpe ratios on shorting index variance —
**0.98 / 0.85 / 0.87** — are also the right order-of-magnitude counterweight to any suggestion that
the book should simply write index options instead, alongside DMV's frictions point below.

**Index-like risk, single-name pay.** That is one sentence and it is both halves of Part III.
§12's benefit and §13's vulnerability are not two subjects; they are one quantity with opposite
signs, and it is the same quantity II-18 corrected §09 for.

**§09 already says half of it, so Part III inherits a set-up rather than a blank page** (2026-08-05,
when II-18 closed). Its new premium subsection explains that an index option bundles in "the one
thing a single name cannot sell: the risk that everything falls together", and forwards explicitly
to [the portfolio section](#sec:portfolio) — *a book of single names is paid the single-name premium
and still carries the market's risk when correlations rise*. That forward reference is a promise
§12 and §13 now have to keep, and it fixes the framing: the reader meets the mechanism in Part II
as a fact about **pricing** and should meet it again in Part III as a fact about **risk**. Do not
re-derive it; extend it.

**One counterweight the section must carry, or the argument misleads.** DMV also find the
correlation premium **cannot be harvested once realistic frictions are imposed**. So the
conclusion is *not* "write index options instead" — it is that the diversification benefit is
smaller than it looks, and that the compensation for the risk left over was never actually
available to anyone.

**What this constrains in III-1 and III-2.**

- **Say which comparison is being made.** "Diversification leaves the expectation unchanged" is a
  statement about going from one name to N names, and as such it is true. It is **not** the
  statement that a basket of single-name wheels equals a wheel on the index — different trades at
  different prices. A reader will run the two together unless stopped, and contribution 7's
  wording does nothing to stop them.
- **Write the two sections as one argument**, or at minimum have §12 end where §13 begins.
  Contribution 7 already puts them in a single sentence; the sections should earn it.

**DMV is read, and the prohibition this item carried is lifted** (2026-08-05, **[P]** — the
introduction, the trading-frictions section and the conclusion; the estimation is skimmed). This
item previously said its mechanism could only be stated qualitatively because DMV was an abstract,
and took its magnitudes from Bakshi & Kapadia and Carr & Wu instead. **§13 may now quote it**, and
three things are worth taking.

**The mechanism in their words**, which is better than any paraphrase: priced correlation risk is
"the missing link between unpriced individual variance risk and priced market variance risk", and
index options are expensive, unlike individual options, "because they allow investors to hedge
against positive market-wide correlation shocks and the ensuing loss in diversification benefits".
That *is* §13's subject, stated by the people who established it.

**The counterweight is quantified**, and it is stronger than the item's summary. Bid-ask spreads
roughly halve the correlation trade's excess return, 10.4% to 5.3% a month; its Sharpe falls from
0.73 to about the equity index's 0.41; the CAPM alpha stops being significant (t = 0.77). The
damage exceeds that on index-only strategies **because single-name spreads are wider** — the same
fact [Carr & Wu](#ref:carr-wu-2009) report and IV-3 now carries for transaction costs. Margin
requirements then make the trade infeasible for precisely the risk-tolerant investors who would
gain most. So "the compensation was never actually available" is not a hedge in this item's
argument; it is their finding, with numbers.

**And one thing the item did not know, which reframes Part III's whole position.** DMV cite
[Gârleanu, Pedersen & Poteshman](#ref:garleanu-pedersen-poteshman-2009) for the fact that option
end-users are **net long index options and net short individual options**. The operator this
article models is therefore on the crowded side of the single-name trade and the *opposite* side of
the index trade — which is a sharper way of saying "index-like risk, single-name pay" than the
price comparison alone, and it belongs in §12 or §13 wherever the reader is told why the two
premiums differ.

**One caution for the other direction.** DMV find **no significant negative variance risk premium
in individual options**. That is a different measure from the implied-minus-realised gap §09 quotes
from Bakshi & Kapadia, so it is not a contradiction — but it sits against Carr & Wu's log-measure
finding over the same window, and **the single-name premium is genuinely contested in a way §09
does not say.** §13 must not resolve that quietly in either direction; if Part III needs to lean on
it, say that the literature disagrees and which measure each side used.

**What is still unread is the rest of Part III's literature**: the correlation risk premium beyond
DMV, the crisis-correlation literature, and whatever exists on diversifying short-option books. The
pass deliberately stopped there, on the ground that the reading should happen *with* §12 and §13
rather than before them.

**III-4. A portfolio of nonlinear positions is not the nonlinear position on the portfolio, and
contribution 7's wording invites the confusion.** (From the Merton–Scholes–Gladstein read of
2026-08-01. **Sits under III-3's constraint** rather than beside it: III-3 says §12 and §13 are
one argument, and this is a second way that argument can be got wrong.)

**The mechanism, in their worked example** (1978 fn. 14). Two at-the-money fully covered
positions: 100 shares of each stock at $100, one call written on each for $1,000, net investment
$18,000, semiannual dividend yield 1.5% on both. Let the ex post average price appreciation
across the two names be zero. If both end at $100 the covered portfolio earns **+12.8%**. If one
ends at $70 and the other at $130 — same average, identical stock-portfolio return — the covered
portfolio **loses 4.7%**. The intrinsic value of one call is $3,000 in the second case and zero
in the first, and the average conceals it entirely.

**It is not a constructed case.** Appendix C.II gives the real one: DJ sample, second half of
1973. The equally weighted stock portfolio returned **+0.9%** with dividends. The average
percentage premium was **8.3%**, so the single-position analogy predicts about **+9.0%**. The
portfolio of fully covered positions returned **+0.5%** — because 11 of the 30 names rose and 19
fell, and seven of the eleven rose more than 20%. Their own warning (p. 206) is that using one
covered position on a stock portfolio as a surrogate for a portfolio of covered positions "will
be biased high if the premium received for the single option is assumed equal to the average
premium received in the writing portfolio".

**What this does and does not do to contribution 7.** The promise is that diversification "leaves
the expected return and expected capital *completely unchanged* while removing only the noise
around them". **The expectation half is safe, and III-3 already says why** — expectation is
linear, so E[portfolio] is the average of E[position] whatever the dependence structure, and
Little's law carries across streams with no independence assumption. MSG's point is about the *ex
post* relation between a book's realised return and its constituents' average realised return,
which is a different object and is not a counterexample to the promise. **But "removing only the
noise" is the phrase that will mislead.** It invites the reader to picture a distribution
narrowing around a fixed centre. What actually happens to a book of concave positions is that
cross-sectional dispersion is a cost which does not average away: every lot's upside is capped
against *its own* frozen strike, so spread among the names converts into forgone gains no matter
how many there are. Diversification shrinks the noise and leaves that intact — and on our own
ledger the forgone gain is [eq:giveaway](#eq:giveaway), already the largest negative term.

**Why it belongs to Part III and not to §02.** The contributions list is not wrong and does not
need rewriting; the claim is true as stated. What is missing is the sentence §12 has to carry so
a reader does not over-read it — the same shape as III-3's "say which comparison is being made",
and a constraint on how §12 is written rather than a correction to §02. Only if §12 cannot say it
cleanly should contribution 7's wording be revisited, under I-4's standing "check, not a rewrite".

**And it survived a rewrite of everything around it** (2026-08-06). R-02-1 rewrote §02's list —
now headed "What the article answers" — stripping every model-output figure from it and recasting
the other seven items. **Item 7 was the one left untouched, on this item's authority and III-3's**:
it carries no figure, so the reader finding did not reach it, and both items quote its wording
verbatim as the promise Part III has to keep. So the paragraph above binds unchanged, and the
phrase to be careful with is still in §02 waiting for §12 to qualify it.

**It is also the one piece of hard evidence Part III has on its own subject.** III-3 records that
the literature on diversifying short-option books is the thinnest we have, and that DMV — the
anchor — is **[A]**, an abstract. MSG 1978 is **[F]**, is precisely on this question, and comes
with both a worked example and a dated real portfolio. Use it in §12 where the diversification
benefit is first claimed.

## Part IV — Reality

Neither §14 nor §15 exists; the outlook is a stub. Everything below is measured — these are
write-ups, with one exception: **IV-9 is a constraint on how §14 measures**, added 2026-08-04,
and should be read before either section is drafted rather than after. IV-10, the other, closed
on 2026-12-09 (`DONE.md`).

**The one thing blocking §15 has cleared**: IV-5 closed on 2026-08-05, so IV-2's withdrawn
implied-volatility level is restored and nothing else here is waiting on a measurement.

**IV-1. Write §14, verification** (`{#sec:verification}`, was #21). The spine tested against
live data, not only simulation.

- **Entry law:** 59.7 assignments expected, 72 finished below the strike, 72 assigned, over 871
  units — an aggregate error of **−17.1%**, **outside P1's ±15%**. (Eighth tranche, 2027-01-02, on
  the trades' true days: until then the record was read from exports dated in Sydney time, which put
  120 of the put sales a session early, a Monday's on the Friday before, and priced each with three
  days it never had. On true days the record's seven rows read −8.7%, −10.4%, −15.5%,
  −15.6%, −17.7%, −22.8% and −17.1%, so P1 has been outside its band since August 2026; the record's
  2027-01-02 section has every row. Since 2026-12-08 T1 counts name × strike × expiry units and is priced at a drift
  that weighs every lot the same — the pre-registration's Appendix D. Every row restated on those
  definitions is in the record's 2026-12-08 section and reads +4.4% to −13.5% over the first seven; on contracts and
  dollar weights the same rows read −7.7% to −26.1%.)

  **The aggregate moves on the window's drift far more than on new units**, and a difference of
  two rows' totals cannot tell the two apart. Every unit is priced at the drift measured over the
  whole window, so a tranche that moves the drift re-prices the eight hundred units already
  counted. Matched unit by unit, the seventh tranche's own 27 units expected 1.75 assignments and
  got 4, all at one expiry, while the
  drift's rise (+37.1% → +41.9%) took the 801 already counted from 53.5 to 51.5. The eighth's own
  43 units expected 2.7 and got 3, again at one expiry, while the drift's fall (+41.9% → +33.2%)
  took the 828 already counted from 53.3 to 57.1: nearly all of the narrowing is the drift. The earlier
  tranches were matched in contracts at dollar-weighted drifts and are not restated: the fourth's
  55 new contracts expected 2.3 and got none, the fifth's 31 expected 2.6 and got 9 in a drawdown
  month, the sixth's 69 expected 4.9 and got 1 in a rally. The record's notes on its third and
  fourth rows read the difference of totals as the tranche's own; its 2026-11-05 note corrects
  them. The matching is `drafts/2027-01-02-match-tranche-units.py`, and the
  drift sensitivity is one more reason to price T1 per name rather than at a pooled drift
  (III-1). **How the drift is weighted moves P1 as much as a tranche does**: lot weights rather
  than dollar weights took the seventh row from −21.6% to −13.5% in units.
- **Depth census, read every day** (restated 2026-12-09 under IV-10): mean depth 0.160 live over
  6,436 lot-days, against the model's **0.207 at the article's μ = 10% and 0.145 at the window's
  realised drift** (eighth tranche; the seventh's 0.158 stood against 0.211 at μ = 7%, which was the
  article's value until 2026-12-11, 0.203 at 10%, and 0.129). Until then T3 read the model at the start of each call period (0.176 and
  0.097) against a live book read daily, and this bullet concluded that the model fits at μ = 7%
  far better. On one clock that reverses: on every row the live figure sits between the two,
  nearer the realised drift's — deeper than it by 0.005 to 0.029, shallower than μ = 7%'s
  by 0.033 to 0.053 over the first seven rows. That deserves its own paragraph, since it is a statement about which
  parameter the census is sensitive to. Measured lot by lot, the model reads 0.141, 0.137, 0.125,
  0.145, 0.128, 0.129 and 0.145 at the realised drift as that drift runs +25.5%, +30.7%, +41.6%,
  +29.4%, +37.1%, +41.9% and +33.2%, against a live figure that barely moves (0.146 → 0.160).
- **Lot-days above strike, read every day** (IV-10): 21.0% live, against the model's 14.5% at
  μ = 10% and 22.0% at the realised drift, and between the two on every row. The size of the
  call grid's tax is therefore the model's, within the drift's bracket; a bracket seven to eleven
  points wide is not a sharp test.
- **q(x):** 28.0% of call units expected exercised against 23.8% realised, over 260 units,
  monotone in depth.
- **Survival:** the model exits lots faster than observed for the first three months, and the
  comparison is Kaplan–Meier, so **this is not censoring** (was #9). At the eighth tranche it is no
  longer so at every horizon: the lower realised drift lifts the model's curve to the live one at
  120 days (21.8% against 21.7%) and above it at 180 (13.9% against 11.7%). Show the compounding of the
  per-period gap.

  **Do not present this as a test of the walk** (added 2026-08-21, revised 2026-12-08). The gap
  is real — KM handles the censoring — and III-1's experiment found its cause. It is not pooling
  σ, which moves survival by a point. It is a drift the held lots earn and their names do not:
  +44 points of reversion after entry (+49 at the seventh tranche). No constant drift reproduces the live curve's fast start
  and flat tail, so §14 reports the misfit as the operator's timing seen in the spine, beside the
  ledger's entry-timing rung, rather than as a failure of the model. Two related figures belong with this caveat and not in a bin-level claim: the mean is
  separately **not measurable at all** on this window (58 exits, 14 open, and the KM curve is flat
  at 11.7% from 180 d on because everything remaining is censored), so the model's 2.1-year mean
  is neither confirmed nor refuted here; and the live median of **63 d** sits near the
  article's 8-week median while the model run at the account's own measured parameters gives a
  much shorter figure, which is two errors cancelling and must not be quoted as agreement.

  **The puzzle the post-entry drift leaves, which the temporary components deepen** (2026-12-09).
  Live lots rise fast after entry, yet they survive longer early on than the model's: 70% are
  still held at 30 days against 47%. The temporary components shorten holding further, the mean
  from 0.97 to 0.77 years at the running example (2.10 to 1.52 at μ = 7%), so they explain the excess drift and move T5
  the wrong way. The candidates are the ones III-1 named:
  - calls struck above the basis, 20% of the call cover on held weekdays (T3; uncovered lots are
    ruled out, a call being open on 96.3% of held weekdays after the delivery day);
  - the first call's lag after assignment, a median 3 days;
  - the survival comparison's clock, S(30 d) against the model's first 25-day period.
  T5 has to face this rather than report the misfit alone.

  **The "about 31 d" this bullet used to carry is withdrawn rather than restated** (2026-09-07).
  It had no script behind it and the parameters it was computed at have since moved five times —
  the eighth tranche left the pooled σ at 35.3% and the realised drift at +33.2%, both measured
  lot by lot, and the model's mean holding time at those parameters is 0.31 y (115 d, E[J] 4.77),
  having been 0.25 y (90 d, E[J] 3.74) at the seventh, which is the mean and not
  the median. Re-measure the model median at the account's parameters before
  quoting any figure here; do not copy the old digit.
- **Above-strike lot-time — text carried over from §07** (moved here 2026-08-26). §07 had the
  live figure as its closing paragraph and no longer does; the subsection now ends on the grid tax
  and hands to the survival curve. What was cut, for §14 to use or rewrite:

  > The tax is also directly visible in a real book, which is reassuring for a correction that
  > arrives here as pure theory. Tracking the live account's inventory day by day, **a fifth of all
  > the time its lots spent in inventory was spent above their own call strikes** — shares that had
  > already recovered past the price they would be sold at, sitting there only because the call had
  > not expired yet. That is the grid, in the flesh: not a subtlety of the mathematics but a stack
  > of positions waiting for a date on the calendar.

  **Measured 2026-12-09 (IV-10, `model_vs_live.py`'s T3): the attribution holds for five
  sixths** (the seventh tranche's figures; the eighth's 21.0% splits 17.9, 3.0 and 0.1). Of the
  21.2% of lot-days above strike, 17.9 points had a call open and in the money
  at the close, waiting for its expiry: the grid. 3.2 had a call struck above the spot, 178 of
  those 191 lot-days SLB's, whose two lots and a legacy holding carried calls at 37 against
  bases of 34.0 and 34.5 from July to December 2025: the call-strike lever the outlook already
  lists. 0.1
  had no call. So the grid is nearer a sixth of lot-time than a fifth; §14 should say so, or
  keep "a fifth" and name the raised strike. Its size is the model's within the drift's bracket:
  see the lot-days bullet above.

- **The two internal checks:** the grid-free Monte Carlo (`mc_holding.py`) that proves the
  extrapolated stationary figures, and the **Q-world no-arbitrage identity** — run at ν_Q with
  Q-priced premiums, expected excess return over r must vanish up to the dividend-withholding
  leak. This is the settled decision the restructure owed the article a theorem for. **It is
  exact now** (2026-12-09: the residual this bullet carried as open since II-2, +17.5/+12.6/+7.9bp
  at Standard's 5/10/30y, closed with II-34 and II-35). Since then it and its real-world twin
  hold to 0.01bp at 1, 5, 10 and 30 years in both regimes, on the moving-volatility lattice and
  under the temporary components, and `verify_examples.py` checks them. Between them they caught
  four omissions: the call-away giveaway, exits measured at the exit price, and a window's open
  calls and the account's uncredited cash. §14 states the identity as exact, and says that the
  cost-basis ledger fails it, with a figure (below).
- **Claim only the aggregates.** q(x)'s two deepest bins hold 49 and 33 units, and T1's
  buckets are no firmer, so no bucket-level claim should be reintroduced.

  **The top bucket's famous miss was the misdated price cache** (2026-11-05, see the record's
  restatement). It read 26.7% predicted against 7.8% realised at the open, and this bullet used to
  explain it as the operator selling into intraday weakness that partly reverts. On corrected dates
  the sixth tranche's bucket read 26.1% against 23.1%, and in units at lot weights the eighth's
  reads 23.6% against 15.6% over 32, on true days. Do not reuse the reversion story: whether
  any reversion remains is not established either way, and the close-priced comparand that
  supported it was measured on the same misdated cache.
- **The calendar/session mismatch, found 2026-07-28 and deliberately not fixed.** Every τ in the
  live tests is in *calendar* years while every σ is annualised over **252 sessions**, so a put
  written Monday at the open for Friday's close — five sessions — is priced with four days of
  diffusion. The units are wrong and the understatement is large: σ·√τ is short by a factor
  √((5/252)/(4/365)) = **1.35** at the median put. **And neither convention fits.** Measured
  together at the window's drift and on the trades' true days, the eighth tranche's put units
  predict **88.2** assignments on
  the inclusive session count and **59.7** on the calendar count, against the **72** that
  occurred — a fifth over and a sixth under. The seventh's read 78.2 and 53.3 against 69. This bullet used to say the
  wrong convention was the one that fits; that was the misdated cache, which put the calendar
  reading within 6% (74.9). The 88.7 it quoted for the session count does not reproduce at
  today's count even on that cache (94.2 on the corpus it was measured on). So the truth sits
  between the two clocks, and the candidates are the ones this bullet always named — the
  operator's entries partly reverting, or session-annualised realised volatility overstating the
  volatility relevant to a five-session option — less the bucket evidence for the first, which
  the date fix withdrew (previous bullet). Resolve it before claiming T1 as a pass, and note that
  T1's aggregate error is outside P1's ±15% on either clock. Nothing was changed in the
  code; the decision and its evidence are in `model_vs_live.py`'s T1 docstring. Note the article
  itself is unaffected: its τ_p = 1/52 is 4.85 sessions, so its own week is already a trading
  week.

  **The machinery to fix it now exists, and the convention is settled** (IV-5, 2026-08-05). The
  same bug was live in `iv_panel.py` and was repaired there: `prices.Series.sessions_between()`
  and `session_on_or_before()` count the real calendar off the price series, and
  `iv_panel.session_tenor()` is the consumer to copy. **Take the convention rather than re-deciding
  it** — the count is inclusive of the trade's own session, which `iv_panel.report_clock` shows is
  the nearest of the candidate conventions to variance-true (an entry-day open→close move carries
  **0.66** of a close-to-close session, so a k-session option is worth k − 1 + 0.66) and the
  conservative one. Note this does *not* by itself resolve the bullet: putting the tenor right
  moves the prediction from one side of the assignments that occurred to the other, so fixing the
  units and explaining the miss are two jobs, and IV-5 only supplies the first.
- **Four measurement traps**, worth a paragraph because all four were fallen into: reading
  depth on the day before exit discards nearly every exit; sampling lots on a synthetic τ_c grid
  scores periods at tenors never traded; pricing an entry at the day's close when the
  operator writes in the first hour builds a look-ahead into every measured entry depth; and
  dating a price by the machine's own calendar filed half of every year's bars a day late, which
  marked every assignment and call-away at the previous session's close — a selection on the last
  day's move that flattered the overlay by over two points (2026-11-05).
- **A fifth trap, and a free check, both from the finite-window law** (added 2026-08-04 from
  [Little (2011)](#ref:little-2011) §2.2, via **II-30**, closed 2026-08-04 — §08 now carries the
  window reading and `inventory_little.py` prints W(H)).

  *The trap: a window cannot see E[W], and comparing a live holding time to 0.97 years is a
  category error.* What a window of length H measures is the **in-window** residence — a lot
  assigned in month 12 of a 15-month record contributes three months and is still open. II-30
  gives the model-side comparand, W(H) = E[I over [0,H]]/λ, and at the running example's parameters
  it reads **12.7 weeks at H = 1.25 y** against E[W] = 0.97 years, a factor of **four** (13.5
  weeks against 2.10 years, a factor of eight, at μ = 7%). (The live
  window is now H = 1.66 y and lengthens with every tranche, so recompute W(H) at the window's own
  length rather than reusing the 1.25 y figure.) So the
  quantity to put beside a live mean holding time is W(H) at the live window's own length and the
  live parameters, computed the same way — not 0.97, and not the median either. This bites nothing
  today only because no bullet above quotes a live mean holding time; it bites the moment §14
  does, which is exactly the shape of the calendar/session trap two bullets up.

  *The check: L = λW is an arithmetic identity on the ledger, so it tests the data.* LL.2 holds
  exactly over any finite window with a non-empty start and end, which is every live window we will
  ever have. The account's mean inventory, its assignment count and its mean in-window residence
  must satisfy it to the digit — and in `live_ledger.py` those three come from different places in
  the statements (positions against transactions), so a disagreement is a **data** fault, not a
  model result. That is Little's own advertised use: Lovejoy's report in the same paper is that
  "Little's Law provides a reality check" on hospital data that "do not add up". Cheap to add
  beside the 6,436 lot-days already measured, and it belongs with the two internal checks above
  rather than in the model comparison, because it can only ever pass or reveal a bug.
- **What a career-length record cannot test** — owed to §02 (I-4) and not yet written anywhere.
  The natural material is already in Part II: equilibrium is approached over ~90 years and the
  mean holding time is 2.1 years against an 8-week median, so the stationary results are
  structurally untestable by any operator, and the 20-month window resolves 58 of 72 lots. State
  which predictions the data *can* discriminate and which it provably cannot.

  **The method for this bullet is Broadie, Chernov & Johannes (2009) [P]** (harvest H7, folded in
  2026-08-01), and it says the thing we need better than we can say it unaided: put returns are so
  noisy that **18 years of monthly data cannot reject Black–Scholes even for deep-OTM puts**
  (p ≈ 8%), and **CAPM alphas and Sharpe ratios on option returns are noisier still than raw
  average returns** — so the natural-looking regression is the *worst* test available. Their
  prescription is to test market-neutral or delta-hedged *component* portfolios rather than
  strategy returns, which means our overlay-excess statistic (wheel minus same-names buy-and-hold)
  is already the right *kind* of measurement and should be defended as such. IV-2 uses the same
  citation for its intervals.
- **An external check on the ledger's *structure*** (harvest H6, folded in 2026-08-01). Hill,
  Balasubramanian, Gregory & Tierens (2006) **[P]** attribute a fixed-strike buy-write's return
  four ways — fair call premium, volatility premium, exercise cost, trading cost — and conclude
  that **"the cost of exercise ate away the largest proportion of the excess returns"**. That is
  our call-away giveaway, which the first economic ledger omitted. A paragraph comparing the
  *shape* of our attribution to theirs is a validation the Monte Carlo cannot supply:
  `wheel_sim.py` checks that the ledger adds up, not that its terms are the right terms. They also
  benchmark against a **delta-adjusted** index (long 1 − Δ, the remainder at LIBOR), which is
  Track B's logic arrived at independently and is worth saying beside it.
- **The temporary components against the live lots** (step 7 of
  `drafts/2026-12-08-model-temporary-components-plan.md`, moved here from III-1 on 2026-12-09).
  It has three rungs, each split into first week and afterwards, and into earnings and no news:
  - **the model at the running example, entries untimed:** a held share runs +2.3 points a year
    ahead of its drift in its first four weeks and +0.4 at two years. That is at σ = 20%, and
    the excess scales about as σ;
  - **the theory on each lot's own pre-entry path:** the Kalman filter of III-1's step 2, moved
    from the private draft into `code/reversion.py --live`;
  - **what was realised.**
  Then the two documented limits, the delayed reversal and post-earnings continuation, and the
  expiry-pressure test. The no-news remainder goes to §15 as a measured number, selection or
  regime, without deciding which.

  **Label it as explanation, not a test.** The variant was built after these lots were seen,
  because of them, even though its parameters come from the calibration universe's returns and
  nothing from the lots. Its agreement with them is therefore not evidence for it, and §14 says
  so where it presents the rungs. The pre-registered predictions stay scored against the
  constant model at freeze (IV-4).
- **The promises §14's anchor calls in.** Each falls due the day `{#sec:verification}` appears
  (`sections/claims.tsv`), and each must be kept or reworded:
  - §00, the economic ledger's no-arbitrage "used as a test": the bullet above;
  - §07, the extrapolated holding figures "against a simulation of the same walk that uses no
    grid at all": `mc_holding.py`;
  - §08, "what the single-name distribution actually looks like": the simulated distribution of
    I on one stock against the Poisson that independence would give, from `wheel_sim.py`, with a
    scenario that prints it if none does;
  - §09, the consistency test "which the cost-basis version fails": the cost-basis ledger's
    residual in the pricing world, to be computed;
  - §09, the published-beta comparison repeated "on the index's own history": `bxm_real.py`, its
    data in `data/market/`;
  - §00's γ_p row, "how close a real broker's credit comes to r is measured in the verification
    section". This cannot be kept: the statements post interest but carry no balances, and the
    account borrows. The lean (plan, decision E) is to reword §00 and drop the promise.

**IV-2. Write §15, the live account** (`{#sec:live}`, was #20). The ledger and its verdict.
**Lead with the ledger gap, not the return.**

- **The ledger:** Track A on cost basis **+36.01%/yr** against Track B **+30.18%**; same-names
  buy-and-hold +34.76%; option-overlay excess **−4.58%/yr**; selection **+34.03%/yr**,
  exposure-matched. (Eighth tranche, 2027-01-02, on the trades' true days, which move a ledger figure
  by 0.3 points at most; the paragraphs on earlier tranches below quote their rows as recorded; the path of all of them is in
  `drafts/tranche-record.md`, with the earlier rows' corrected values
  beside them, and is itself worth a sentence here — Track A has barely moved across seven
  rows (+38.48%, +38.70%, +37.26%, +37.64%, +36.94%, +36.20%, +36.01%) while Track B climbed twelve
  points, gave half of them back and took it all back again (+19.92%, +24.54%, +32.38%, +25.90%,
  +31.31%, +32.44%, +30.18%), which is the ledger gap this section leads with, drawn from the account's own
  history: the statement never sees the market, and the economic ledger sees nothing else. Track B
  is the one figure the price-date fix of 2026-11-05 left alone, within 0.03 points on every row.)
- **The benchmark ladder replaces the two-way selection split** (2026-09-07, `live_ledger.py`).
  The old report set "same dollars in the universe" against the wheel's own inventory and
  charged the whole gap to the operator. The universe is itself a *chosen* basket — it
  regresses on NOBL at beta 0.950, R² 0.860, against 0.488 / 0.287 on SPY — so the ladder now
  splits it four ways, exposure-matched on the same days and additive by construction:

  | rung | | annualised |
  |---|---|---|
  | market | SPY | **+12.25%** |
  | style | NOBL − SPY | **+3.26%** |
  | universe tilt | universe − NOBL | **−4.71%** |
  | entry timing | wheel − universe | **+34.03%** |
  | | wheel's own inventory | +44.84% |

  **The story is better than the two-way version.** The operator's *basket* choice costs 1.5
  points a year against the S&P, where it added 1.9 at the seventh tranche and cost 6.2 at the
  sixth, 13.8 at the fourth and 20.1 at the fifth, as recorded. October and November — aristocrats
  up while the S&P fell, each weighted by a month of high exposure — took the style rung from −3.06
  to +7.65 in two tranches, and December, when the aristocrats fell over three times as far as the S&P,
  took it back to +3.26, so its sign carries no verdict either way. Picking these particular aristocrats is
  still a drag (−4.71). Every bit of the outperformance, and more, is still *when* they entered. That sharpens §15's
  verdict rather than softening it: the article says the option machinery is worth nothing and
  the edge is entry, and the ladder says the edge is entry **timing** specifically, not stock
  selection in the sense a reader would assume from "which names".
- **Keep §15's index comparison away from §09's beta.** §09 reports up/down beta **against the
  underlying** — 0.83 up, 1.00 down, census-weighted — and already spends a detour on why that is
  not comparable with a published buy-write beta. §15's ladder is against **an index**, which is
  a third object again. A reader who meets both will conflate them. One sentence in §15 keeping
  them apart, and do not reuse the word "beta" for any rung of the ladder.
- **This section owes the reader the intervals, and it is the only section that does.** `09-returns`
  asserts that the overlay shows no gain, with no number anywhere behind it. That is deliberate,
  the statistics belong here, but it means §15 must actually deliver them or the claim is
  unsupported. Required: the
  point estimate, the 90% resampling interval **−15.7% to +5.0% clustered by name** (quote the
  clustered one; −20.0% to +10.3% by lot is the looser alternative), P(excess < 0) = 76%, and the
  sample it rests on (n = 115 names, 245 lots). `live_ledger.py --bootstrap` produces all of it.

  **The interval has barely narrowed over eight tranches, and that is the point** (2027-01-02).
  On true days the seven rows' intervals are twenty-nine points wide, then twenty-seven,
  twenty-six, twenty-four, twenty-three, twenty-two and twenty-one: twenty months of a real book
  bought nine points of precision. Say that with the numbers rather than asserting the record is
  short. **And note what did move**: P(excess < 0) reads 79% → 79% → 85% → 79% → 86% → 93% → 76%. The interval's upper end came within seven tenths of a point of excluding zero
  at the seventh tranche and stands at +5.0% at the eighth, after one month of falling prices. The
  interval contains zero on every row, which is the shape of the result — the sign is leaning and is
  not established.
  The misdated cache had the lean seven to ten points weaker and the excess 2.2 to 2.8 points less
  negative; quote only corrected figures.

  **The wording is settled before the December statement** (Sergei, 2026-12-22), so that the figure
  cannot choose the words. **The rule:** the 90% interval clustered by name, over the whole record,
  picks the version. The text follows it at each statement, and the last statement before the
  freeze decides the final one. Crossing zero moves P(excess < 0) from November's 93% to about 95%,
  a small step in evidence, so the two versions are kept close.
  - **§04** no longer states the overlay's result (2026-12-22, Sergei: Part IV is the place). It
    says that the operator's judgment mattered more than the option machinery and that this section
    measures both, which holds in both cases.
  - **§09, interval containing zero:** in the text since 2026-12-22, and kept by the December
    statement. The overlay "shows no gain" and "finished behind, by an amount that twenty months
    cannot tell from zero". The old "earned **nothing**" and "came to zero" overstated an estimate
    that was −9.36% in November.
  - **§09, interval wholly below zero:** "Its option overlay nevertheless **lost money**: measured
    against simply holding the same shares over the same days, the entire apparatus of puts,
    assignments, calls and call-aways finished behind, by more than chance would readily explain.
    The loss is on the calls, which in a mostly rising market gave away more than they collected."
    The bold line closing the next paragraph then reads: "**The volatility risk premium is real, and
    it did not cover what the inventory it creates went on to cost.**"
  - **§15, interval wholly below zero:** "Over [N] months the options cost this account money: [x]
    points a year against holding the same shares, with a 90% interval of [a] to [b]. Three things
    limit what that says. **It was checked at every statement.** A result looked at [N] times
    crosses a line by chance more easily than one looked at once, so every interval is shown. **It
    saw one kind of market.** Prices rose over the window as a whole, and calls give a rise away.
    The prediction recorded in July 2026, with the rise already in the data, is that the options do
    best in a flat market and lose in a strong rally or a sharp fall. Only the rally has been seen.
    **It rests on few positions.** One lot carries about [half] of the shortfall. So this is what
    the options cost in a rising market, not what they cost in general."
  - **§15, interval containing zero:** it opens "The estimate is a loss of [x] points a year, and the
    interval still reaches zero. The sign leans and is not established." The same three limits
    follow.
  - **Check two facts before using a version that states them:** that the loss is on the calls (the
    put leg's kept share positive, the call leg's negative), and that the accumulated window is a
    rally on both regime rules. Both held in November and in December. An interval wholly above zero has no wording,
    being some twenty points away.

  **Present the width as a property of the object, not of the sample** (harvest H7, folded in
  2026-08-01). A twenty-one-point interval over twenty months reads as an apology for a short
  record; Broadie–Chernov–Johannes make it the *expected* consequence of a known property of
  option returns, which eighteen years does not fix. IV-1 carries the citation and the fuller
  statement — use it here rather than restating it.
- **The UNH lot is the worked example**, deliberately kept out of Part II so it lands here:
  assigned at 260, a four-week call written at the same 260 basis for 18.10 a share, called away at
  260 with the stock at 393.85 — collected 18.10 a share, surrendered 133.85, over seven times as
  much. It is also, on its own, nearly all of the overlay's shortfall (−4.58% → −0.04% without
  it; about half of it at the seventh tranche) **and** 22% of the selection gap. Do not write that it is
  the difference between a negative and a positive excess: every record row said so, and on
  corrected prices it never was (2026-11-05). The same position carries both verdicts, and that is the point rather than
  a caveat: a lot that runs far enough to dominate selection is a lot whose call gave the run
  away. **Do not present it as an outlier to be set aside.** UNH, INTU, ELV, MSFT and ACN all
  show negative excess and positive selection together — ACN joined the list on the fourth
  tranche, when it was called away at 148 into a rally, which is the same story a second time and
  is worth using as the confirmation that UNH is a mechanism rather than an accident; INTU joined
  on the fifth and became the second-largest position in both decompositions on the sixth, called
  away at 282.5 with the stock at 325.15 — the story a third time; MCD, called away three times
  on the seventh and now in the top five of both, a fourth.
- **The by-leg decomposition**, which is where the restatement bites: the **put leg keeps 23.8%
  of premium, the call leg −40.9%**, frictions (commissions and buy-backs) 1.7% of all premium.
  The old near-symmetry between the legs was cheap calls on falling names; on the universe the
  strategy actually claims, the call leg finishes behind by **about two fifths** of its own
  premium (three fifths at the seventh tranche).
  Removing those names did not create the effect, it stopped hiding it. (Figures on the leg split
  restated 2026-10-01, which moved the mark on each open contract out of frictions and into its
  own leg, and on the price dates corrected 2026-11-05, which took eight or nine points off the
  put leg on every row; the record tabulates every row each way.)

  **The fourth tranche is the cleanest demonstration of the mechanism the article has** (added
  2026-09-07, and worth building the section's argument around). Seven lots were called away in a
  month the universe rose 4.24%, and the call leg went from −44.6% to −57.0% in that single
  tranche while the put leg *improved* (10.9% → 15.6%; corrected prices throughout). C rose by a
  fifth on a call premium that rose by a twentieth. That is not a statistical wobble: it is the covered call's
  defining trade arriving in the ledger, a whole month of it at once, and it is the reason the
  section's verdict must be conditional on the regime rather than stated flat.

  **And the fifth is the same mechanism turned over** (2026-10-01). Nine puts were assigned and
  one lot called away in a month the traded universe fell 6.65%: the mark loss at acquisition
  rose from 80.4% to 83.2% of put premium, C did not move, and the call leg recovered to −42.8% on
  premium written with nothing surrendered against it. Two consecutive months put the two halves
  of P7's mechanism in the ledger — C in a rally, B in a fall — which is worth more to §15 than
  either month alone. Neither is scored; both are tranche labels.

  **And the sixth is the fourth again, with most of its call-aways still to come** (2026-11-05).
  The traded universe rose 8.40% while the S&P 500 fell 1.11%, one lot was called away and one
  assigned. The one exit, INTU, raised C by a twelfth; the rest of the rally sits in calls still
  open on sixteen lots, whose mark — what it would cost to buy them back — rose from 12% of call
  premium to 26%. The call leg went from −42.8% to −53.1% and moved the excess 1.6 times as far as
  the excess moved, from −6.17% to −7.40%. That open-call mark is upside surrendered but not yet
  booked as C: most of it becomes C at call-away if prices hold. It is the clearest view the
  ledger has given of a covered call's cost *before* exercise, and §15 should show it.

  **And the seventh books it** (2026-12-08). Eight lots were called away and four assigned in
  a month the S&P 500 fell 3.02%. C rose by about a quarter as the open-call
  mark fell from 26% of call premium to 15% — the sixth tranche's open-call mark arriving as
  surrendered upside at exercise, as predicted there. The call leg went from −53.1% to −62.6%
  and carried the whole move in the excess, from −7.40% to −9.36%, while the put leg held at a
  fifth kept. Show the sixth and seventh together: the cost seen before exercise, then booked.

  **And the eighth is the other way an open-call mark can end** (2027-01-02). The traded universe
  fell 3.20% and the S&P 500 1.30%, the first month both regime rules call a drawdown. Of the calls
  open when it began only OWL's was exercised, at a strike the stock had barely passed, so C rose by
  a quarter of a percent while the open-call mark fell from 15% of call premium to 4%. The call leg
  recovered from −62.6% to −40.9% and carried four fifths of the move in the excess, from −9.42% to
  −4.58%; the put leg, three lots assigned against a month of new premium, went from a fifth kept to
  a quarter. The sixth tranche's note said the mark "vanishes only if prices fall back": here they
  did. So the three rows show both endings of an open-call mark: booked as surrendered at exercise, or
  gone before it, with the fall in the shares.
- **Selection, reported not modelled** (was #22 and #14). The pre-registered rule
  (`drafts/2026-07-27-selection-rule-preregistration.md`) is fitted: rules 4 and 6 (fallen
  angels, oversold) confirmed at z ≈ −10 to −15 with a permutation check agreeing; rule 5 (avoid
  falling knives) **rejected outright** in both its simple and its interaction form — its
  partial rescue was withdrawn on the restated choice set, and on the fifth tranche the last prop
  of that rescue, `slope_r2`, crossed from indistinguishable from zero (−0.093, z = −1.8) to
  **significantly the wrong sign** (−0.110, z = −2.1), and moved further on the sixth (−0.115,
  z = −2.3), the seventh (−0.124, z = −2.5), where rule 6 also
  firmed for the first time (`pctB` −0.462 → −0.511), and the eighth (−0.148, z = −3.1). (On the
  trades' true days; as recorded it crossed a tranche earlier and read −0.185 at the eighth.) The date fix does not move this fit. The operator
  prefers falls that are *less*
  linear, which is rules 4 and 6 saying the same thing a third way: a dislocation, not a trend.
  This is refitting, not re-specifying, and it is a pre-registered rule moving further against
  itself on new data — report it as such. **Name what modelling it would
  commit to:** under GBM, entry timing cannot generate return by construction, so treating
  selection as profitable is a claim of mean reversion and must be argued as one. 20 lots in one
  bull market cannot support it. If it is ever modelled, the minimal form is a state-dependent
  thinning of the arrival process.

  **Goyal & Saretto (2009) [A] is the published version of this claim — and it is not the claim
  the account is making** (harvest H11, folded in 2026-08-01). Sorting stocks on
  implied-minus-historical volatility and trading straddles produces large, robust cross-sectional
  returns. That is an **options** signal: it says the *contracts* on some names are mispriced.
  Rules 4 and 6 (fallen angels, oversold) are **stock-selection** signals — a claim about the
  shares — and the account's own ledger agrees, since the overlay earned −4.58% while the
  selection earned +34.03%. Cite it to make that distinction sharp, which is the opposite of using
  it as support; the honest reading is that the published edge lives in the leg this account did
  *not* profit from.
- **The cadence calibration** (was #7). τ_p = T is a good approximation because the dominant put
  is sold Monday at the open for Friday's close — live 5 of the week's 7 days, continuous in
  trading time. What the account does instead of selling every week is skip weeks: **18.1 puts
  per name-year while in rotation** against 52, **1.41 lots per name-year** against the model's
  10.4 at p\* = 20%, modal gap exactly 7 days (40% of gaps). Both rates are the discrepancy
  catalogue's and have no script behind them (INF-2); the lot count under the second moved
  56 → 55 on 2026-07-28, so re-measure before quoting rather than copying the digits.

  **Both digits are now known stale and must not be copied** (2026-09-07). Every tranche since
  they were measured has landed without either rate being re-run, because neither has a script:
  the window has gone 1.23 y → 1.66 y, the menu 96 → 115 names, put units 704 → 871 and assigned
  lots 55 → 72, so **neither rate describes the
  current corpus**. INF-2 (give them a
  script) is the blocker on this bullet and should be done before §15 drafts, not after — this is
  the one place in Part IV where a figure would otherwise be carried forward by hand across every
  refresh.
  [The entry section](#sec:entry) now defers the arrival gap to here, deliberately without
  digits, so this is the only place they appear. When they are re-measured, **check the identity
  that closes the gap**: puts per name-year × the per-put assignment rate should reproduce lots
  per name-year, which at the current digits it roughly does (18.1 × 7.3% ≈ 1.3, against 1.41). If it stops doing so,
  one of the three is measured over the wrong denominator.
- **The implied-volatility panel** (was #23). The within-name depth slope is **+30–40% relative
  IV** from shallow to deep. This is the measurement behind the article's decision to carry one
  scalar σ_IV; report it here and let [the returns section](#sec:returns)'s stated bias direction
  be checked against it. The slope survived IV-5 unchanged, as predicted and for the stated
  reason — it divides within leg, name and tenor, so the clock cancels: **1.00 → 1.39** relative
  after against 0.94 → 1.29 before. It still rests on **9 contracts in the deepest bucket** of a
  column that is not monotone; quote it with that qualifier or not at all.

  **The level is restored, and it is less than half what this bullet used to carry** (IV-5 closed
  2026-08-05). The put leg runs **+5.3 points** over subsequently realised volatility and the call
  leg **+2.2** (eighth tranche, on true days), against +10.7 and +7.0 as previously measured —
  so about six of the old ten points was the calendar/session mismatch, as D2 estimated. The put
  leg is stable across tranches (+5.2 → +5.1 → +5.1 → +5.0 → +4.8 → +4.9 → +5.3, in units), which is
  worth one sentence: this is the one live quantity in Part IV that has barely moved with the
  market, through drawdown months and a rally. The call leg is smaller and a little noisier (+2.6,
  +2.2, +2.1, +3.0, +2.0, +1.9, +2.2), and the misdated cache read it about a point higher.

  **Do not write "roughly double the call leg's" in any form.** IV-5 found the leg-level ratio is
  not a well-defined quantity: the legs occupy disjoint moneyness ranges by construction, and the
  ratio moves from 1.5× to 1.9× or from 4.3× to 2.3× depending purely on which cells are compared.
  What §15 should report instead is what the cross-tab shows, which is a cleaner finding than the
  one it replaces: **the spread is a function of distance from the money first, and of leg
  second.** Near-money contracts on both legs sit within two points of realised volatility (puts
  −5..−2% read +1.4% over 317 units, ATM calls +1.5% over 76), and the spread widens outward
  on both — puts +5.3% at 5–10% below spot and +9.3% beyond, calls −1.7% / +3.9% / +6.7% (eighth
  tranche, on true days). At matched distance puts run one to three points above calls. This
  used to say "barely of leg", which is nearer now than it looked on the Sydney dates, and the
  5–10% calls cell holds 43 units, whose median has read between +2.6% and +4.5% over seven rows,
  so quote the shape and not a ratio. §09's "Across strikes" paragraph already says
  this in prose; §15 is where the numbers go.

  **And it is the direct evidence for §09's existing caveat** (the paragraph after the
  reconciliation of the two live facts), which was argued rather than
  measured: that the spread easiest to measure is the one on far-out-of-the-money puts, "and that
  one is quoted precisely because those puts are not as far out of the money as they look". The
  panel now shows exactly that shape. Worth landing the connection explicitly.
- **The regime caveat, which bounds everything above:** the universe returned +10.80%/yr over the
  window and the held names +44.84%/yr, and **a covered-call overlay must lag in a strong
  up-market**. That is mechanical, not evidence. Neither the overlay nor the selection result is
  an unconditional estimate.

  **Quote the S&P, not the universe return, and the caveat becomes checkable** (2026-09-07). The
  window is **+27.64% on the S&P 500, +16.6%/yr** from the record's first day, 2025-05-02, against which a covered-call overlay must lag
  mechanically. That is a sentence a general reader can verify; "the traded universe returned
  +10.80%/yr exposure-matched" is not, and it is also the *wrong* number for the job — see the
  pre-registration's Appendix C. The caveat is not a hedge the section adds at the end; it is the
  single most important qualification on the headline, and a reader who sees +16.6%/yr cannot
  mistake −4.58% for an unconditional verdict on covered calls.

  **Do not write "all four tranches are labelled rally" any more.** Both classifiers now run
  (`code/market_regime.py`), and on the market rule `USD2` is a **drawdown** — a −1.33% month the
  old rule called a +19.50%/yr rally. What survives, and is what §15 should actually say, is that
  the **accumulated window is a rally on the market rule** (+16.6%/yr), so everything the account
  has measured it measured in a rising market.

  **"A rally on both rules" is true, and fragile** (2026-11-05; still true at the eighth tranche,
  +16.6%/yr on the market rule and +10.8%/yr on the book rule). `USD4` was flat for the S&P
  (+0.32%) and a drawdown for the traded universe, and took the book rule's accumulated window from
  rally to flat (+12.0%/yr → +4.0%/yr as recorded, +4.5% on corrected prices); `USD5` was a −1.11%
  month for the S&P and +8.40% for the universe, and took it back to rally (+15.5%/yr). Each swing
  was a single month carried by high exposure. §15's caveat is the market rule's and stands
  either way; P7's classification is the book rule's and has changed twice in two months, which
  says how little that label can bear at freeze. One-month moves on either rule are not the regime
  P7 and P8 wait for, and §15 must not imply they are.
- Reference III-1's book-width caveat rather than restating it: Track A yields are not
  comparable between a 114-name put book and a single-name model.

- **Where the operator sits on the dial — moved here from §05 on 2026-08-07, verbatim.**
  It was written as a §05 subsection and it derailed that section's spine: the flow reader
  drifted for three paragraphs through a reconciliation of an account they had not been
  introduced to (R-05-4), and the adversarial reader flagged that none of its figures can be
  checked until this part exists (F-05-2). §05 keeps only what does not need the account —
  why two regimes are carried and why Standard leads, and the same-dial-different-strike
  reading of eq:kstar restated as pure model arithmetic (3.5% out at sigma = 20%, 5.2% at 30%).
  Everything below needs the ledger and belongs here.

  Two things to carry over when this is written. **Section 00's p-star row** currently sends the
  reader to §05 "for the measurement and for why the stylized value leads" — the second half
  stayed, the measurement is here, so repoint the first half at `sec:live`. And **the
  trading-week argument is methodology, not decoration**: 1/52 of a year is 4.85 of the 252
  sessions a year contains, which is what makes a Monday-to-Friday put and the article's weekly
  tenor the same object. Any live measurement against a model tenor needs it.

  One sentence was dropped rather than moved and should not return in this form: "[the returns
  section] prices exactly how little: halving the dial halves the inventory, the capital and the
  income, and moves the strategy's advantage over simply owning the stock by less than a tenth
  of a percentage point." That stated §09's result where §05 had no machinery for it.

  > Two regimes are two settings of one dial, and it is fair to ask which of them describes practice. The account behind this article answers that, though not at first glance. Over twenty months, 871 of its puts — every contract at one name, strike and expiry counted once — can be priced against the market on the day they were written, and 72 of those were assigned — **8.3%**, apparently more cautious than either regime on offer.
  >
  > That number is not comparable, for two reasons that push it the same way. The first is the drift: the window was a bull market, its held names running at roughly +33% a year against the +7.5% assumed here, and a stock that is climbing finishes below the same strike less often. The second is that **a week is not seven days of market**. The account's dominant put is written Monday at the open and expires Friday at the close — five trading sessions, the weekend contributing nothing but a date. That is also exactly what this article's weekly tenor is worth: 1/52 of a year is 4.85 of the 252 sessions a year contains. The two clocks agree; it is only raw calendar arithmetic, which reads that put as four days rather than five sessions, that makes them look different.
  >
  > Correct for the drift, then, and put the operator's *own* strikes on the article's week — the same distance out of the money, on the same names, at their own volatilities. The assignment probability they were actually choosing comes to **10.4%**. That is the Conservative regime, to within a point.
  >
  > A second reading confirms it without any of that machinery. The names this operator trades carry volatility near 30%, not the running example's 20%, and the median put was written **5.6% out of the money**. At 30% volatility over one week, a one-in-ten strike sits **5.2%** out. Same dial, different strike — which is [eq:kstar](#eq:kstar) doing precisely the job it exists for: the operator picks a frequency, and volatility decides how far away that puts the strike.
  >
  > So the two regimes bracket practice from above, and Conservative is where a real book sits. Standard leads the worked examples anyway, and the reason is worth being explicit about rather than leaving as inertia. The market of the running example is a **stylized** one — 20% volatility, a 10% total return, a 5% risk-free rate — and p\* = 20% is the round, conventional number that belongs beside them; it is also the calibration practitioners quote to each other. Calibrating the dial alone, while the volatility and the drift stayed round numbers, would suggest more calibration than there is. Little rests on the choice in any case, and [the returns section](#sec:returns) prices exactly how little: halving the dial halves the inventory, the capital and the income, and moves the strategy's advantage over simply owning the stock by less than a tenth of a percentage point — nearly all of which turns out to be an accounting artifact rather than economics.
  >
  > One thing the dial does *not* account for, and it belongs here so it is not mistaken for a failure of [eq:kstar](#eq:kstar). The model sells a put every week. The live operator skips weeks, writing far fewer puts on any given name than a weekly cadence would, so lots arrive several times more slowly than even the Conservative regime predicts. None of that gap is p\*'s to close: it is an entry filter the model does not contain, and [the live-account section](#sec:live) takes it up.

- **How deep live assignments landed — moved here from §05 on 2026-08-08, verbatim.**
  Same rule as the entry above: §05 keeps only what does not need the account. What stayed there
  is the model-side caveat alone — a lognormal is continuous, so [eq:x0-law](#eq:x0-law) and
  [eq:d-mean](#eq:d-mean) describe the assignment that *drifts* below the strike rather than the
  one that gaps below it, and an operator sizing for the worst case should not read
  E[d | assignment] as a worst case. Every figure below needs the ledger, and §05 now points
  here for them.

  **One sentence must be re-derived rather than pasted:** "Nothing downstream breaks — the tail
  is rare enough to leave the census and the holding time where they are." That is a claim about
  [the holding-time section](#sec:holding) and [the inventory section](#sec:inventory), and
  nobody has run a jump tail through either of them. Do that work when this is written, or drop
  the sentence — it is currently an assertion wearing the clothes of a result.

  **And IV-3's standing list of omissions does not mention jumps at all** — it runs "the
  call-strike lever, permanent impairment and the dividend cut, the entry filter, transaction
  costs, skew, moving volatility, depth-dependent drift". Add them to it, since the outlook is
  where a named model gap belongs once this measurement has a home.

  > Live assignments support the shallow picture, and sharpen it in one respect worth stating here. In the account behind this article the ordinary assignment landed in the neighbourhood [eq:d-mean](#eq:d-mean) predicts — the formula sits between that account's median and its average — but the average landed nearly twice as deep as the median, because occasionally a stock does not drift below the strike: it gaps below it on an earnings miss or a profit warning, and the lot arrives a quarter of the way down. A lognormal has no room for that: it is a model of continuous drift and diffusion, and jumps are precisely what it excludes. So the derived depth should be read as a description of the ordinary case, with the understanding that the average is dragged by a tail this model does not contain. Nothing downstream breaks — the tail is rare enough to leave the census and the holding time where they are — but an operator sizing for the worst case should not take E[d | assignment] as the worst case.


**IV-3. Rewrite §16, the outlook.** Currently a stub whose standing content is the list of
things deliberately outside the model — the call-strike lever, permanent impairment and the
dividend cut, the entry filter, transaction costs, skew, moving volatility, depth-dependent
drift. That list is accurate and should survive; its last two entries were rewritten on
2026-12-12 to what stays outside now that §06 carries both processes (the closed forms, sweeps
and static barrier at one σ, no premium for volatility risk, pooled swings; the market's own
continuation and reversion, and the two processes never run together). What it cannot be written around until Parts
III and IV land is the forward-looking half: what the model should become, given what the live
comparison actually showed. Write last, and rename the file to `16-outlook.md` when Part III
takes §12 and §13.

**One addition to that list, from the index work of 2026-09-07: there is no market factor.** The
model has one asset and one σ, so it cannot say what happens when every name falls together, and
it has no notion of a lot's move being partly the market's. That is not a small omission for a
strategy whose inventory accumulates in exactly the conditions that correlate names — Part III
makes the point for portfolios, and the outlook should name it as a *model* gap rather than only
a portfolio one. The live measurement that makes it concrete is in §15's ladder: **about a quarter** of the
account's own equity result is the market (+12.25% of +44.84%, and the same at the seventh tranche;
two fifths at the sixth, three fifths at the fifth and half at the fourth, which is how far a month
moves it), and the model has no name for it.

**One addition to that list, from II-19:** a **σ_IV(τ) term structure** is the minimal extension
that would let the model speak to cadence at all. Cadence is currently the one dial the model
reports as free of edge — a point across a 13× range, all of it exposure the calls sell — where the record says it is not, and the
model's residual tilt even points the wrong way. It is also the first thing a practitioner would
ask for.

**§09 now says all of that itself, and names this section as where the extension belongs**
(II-19 closed 2026-08-05). Its new subsection, "The one dial the model says is free", gives the
sweep, sets Cboe's monthly-against-weekly record beside it, derives the ~3 volatility points of
term structure that would reconcile them, and closes by pointing here. **So this bullet is now a
commitment §09 has made to the reader, not a note to self** — the outlook has to carry it, and it
is the strongest of the four extensions listed here because it is the only one for which the
article has already shown a concrete empirical failure of its own model.

**One more of the same kind, from II-18** (which sends it here; recorded 2026-08-01 so the pointer
resolves): a **beta-scaled σ_IV**. Bakshi & Kapadia find that idiosyncratic volatility is not
priced at all, and that what premium single-name options do carry is the *market* volatility
premium leaking through beta — which predicts the single-name spread should scale with the name's
beta rather than being one flat scalar. That is a testable structure the model could carry, and it
is the natural companion to the term structure above: one gives σ_IV a tenor axis, the other a
cross-sectional one. Neither touches the spine.

**And it now has a published coefficient rather than only a direction** (2026-08-05, from reading
[Carr & Wu](#ref:carr-wu-2009) **[F]**). Their eq. (13) is the cross-sectional law this extension
would implement: mean log variance risk premium = **0.0061 − 0.3283·β^V**, R² 18.4%, across 35
single names and 5 indexes, where β^V is the name's *variance* beta against the index's — the
covariance of log realised variances, not the return beta. Two things that gives §16. The
**intercept is insignificant** (t = 0.09), so the functional form the model should carry is
proportional rather than affine: no market-variance beta, no premium. And the R² of 18.4% is the
honest ceiling — this explains a fifth of the cross-section, so a beta-scaled σ_IV would be a
better default than a flat scalar and still nothing like a calibration. Note the axis is variance
beta and not the CAPM beta a practitioner would reach for first; the two are related but the paper
is explicit that it estimates the former, and the distinction is the whole content of the
structure.

**Two more, from the literature pass (`drafts/2026-07-31-prior-work-literature-pass.md`), folded in
2026-08-01.**

- **Transaction costs get a number** (harvest H10). The list currently says commissions "eat a few
  percent of the premium on weekly puts" — a live-account figure — and has nothing at all for the
  spread, which is the larger cost. **Muravyev & Pearson (2020) [P]**, options on S&P 500 stocks
  (single names) over 2004–2015, p. 3 of the working paper: traders who time their executions pay
  an effective half-spread of **29.6%** of the quoted half-spread, and the average over all traders
  is **58.4%** of it. Against the conventionally *measured* effective half-spread the correction is
  smaller: timers pay **37.4%** of it ("less than 40%"), but the all-trader average is only
  **26.3%** below it ("one-quarter smaller") — so conventional estimates roughly double the truth
  for the timers alone, not on average (checked against the copy 2026-11-14). Hill et al.'s **3–6
  bp/month** at half an implied-volatility point of slippage is the covered-call-specific version.
  Both are quotable in a sentence and turn a descope into a bounded one.

  **One [F] figure joins them, and it says the cost is worse on single names** (2026-08-05, from
  [Carr & Wu](#ref:carr-wu-2009) Table 8). Their synthetic variance swap bid-ask spreads run
  **1.55 to 8.28 volatility points**, and "the spreads are larger for individual stocks than for
  stock indexes". Two useful things. It is a spread measured in the same units as the premium
  II-18 is sizing, so a reader can set it directly against a single-name premium of about a point —
  and on that comparison the friction is the same order as the prize. And it sharpens the descope's
  direction: every published spread the article cites is an *index* number, and the strategy this
  article models trades single names, where costs are larger and the premium is smaller. Both legs
  of that comparison point the same way and §16 should say so plainly.
- **Tax is missing from the list entirely**, which makes it read as an oversight rather than a
  decision. It is unexamined everywhere in this project and it is materially adverse for a wheel
  run in a taxable account: premium is short-term, repeated assignment on one name raises **wash
  sales**, and the **qualified-covered-call** rules suspend the holding period on the underlying,
  so writing the call can cost long-term treatment on the shares. §16 should say plainly that tax
  is out of scope and roughly which way the omission cuts. It also connects to **II-24**: the
  disposition effect's documented harm is largely a tax harm, and this article cannot price it —
  which is exactly why II-24's analogy must stay structural.

**A correction the impairment entry needs before it is rewritten** (found 2026-08-21, while
reviewing §06). The standing list's dividend-cut item makes the payout drag a function of an
*individual lot's* depth: "the yield on market value rises with depth, so the drag on the price
does too", with a depth drift of ν − δ·(e^x − 1) changing sign at x\* = ln(1 + ν/δ), and two thirds
of standing inventory quoted as past it under the market's drift. **There is one price and one
drift.** Every lot in the book shares S, so the drag on the price cannot differ between a deep lot
and a shallow one — and §06 states the correct version flatly, that whatever a sticky dividend
does "it does not pay deep lots more than shallow ones", because the company pays the same cash on
every share it has issued.

The formula is arithmetically sound: x\* = ln(1 + ν/δ) is ln 2 at the running parameters and ln 1.2
under the market's drift, which are the 50% and 17% quoted. **What is in question is what x means
in it.** The construction works if x is read as *how far the price has fallen since the payout was
last set* — but that equals a lot's depth for exactly one lot, the one bought when the payout was
set. As written the text calls it "the depth drift", quotes x\* as a depth below the strike, and
reads "two thirds of the standing inventory" off the depth census, so the per-lot reading is the
one on the page.

Two things follow for the rewrite. The economics survive — a payout frozen in dollars while the
market falls does raise the drag on the price, and does have a level past which it stops being
payable — but the threshold is a statement about the **market's** fall since the last raise, not
about a lot's private distance below its own strike, so it cannot be applied to the depth census
the way the current text applies it. And the inventory share quoted from it was computed under the
per-lot reading: recompute it against a market-level state or drop it. Whether the impairment
hazard is best hung off a market-level variable or off some lot as a proxy is the modelling
question §16 has to settle, and settling it is a precondition for the entry rather than part of
the prose.

**IV-8. MSG's two methodological cautions, one of which delivers a promise nothing currently
delivers.** (From the Merton–Scholes–Gladstein read of 2026-08-01. Numbered **IV-8** and not IV-6: IV-6 and
IV-7 both closed on 2026-07-28 and are in `DONE.md`.)

**First, and this is the valuable half.** I-4 records that §02's contribution 8 promises the
article will show **which of the model's predictions a career-length track record has no power to
test**, and that *nothing currently delivers it*. MSG 1982 p. 33 is the precedent, and it is
about as authoritative as one gets:

> "The observed sensitivity of the average returns to the level of premiums should also serve as
> a further warning against placing great significance on the levels of measured average return
> even over a 14-year period."

1978 p. 214 says it of its own results too — the levels "reported in this or any other similar
study are rather sensitive to the assumed premiums". **Fourteen years, 136 stocks, 28 semiannual
observations, and the authors decline to read the levels.** Our record is shorter, narrower and
overlapping. That is not an argument for reporting nothing; it is the citation that lets §14 say
what the record cannot settle without sounding like an excuse, and it turns a promise §02 has
been carrying unbacked into a sourced one. The arithmetic of *our* version is sharper than it was
when this item was raised, and in the direction that helps it. II-18 put the single-name premium at
**about a point**, so the question a track record has to settle is not "two points against zero"
but roughly **50 bp/yr against zero** — half the resolution, on the same noisy quantity. And the
sensitivity MSG are warning about is now *measured* on our side too: II-27's conversion puts their
slope at ~50 bp per volatility point against our 45, so a modest error in the assumed premium moves
the reported level by more than the whole edge being claimed. **That is the sentence §14 wants**,
and it is theirs and ours saying the same thing.

**Second, the presentation discipline for a selection-driven result.** IV-2's verdict is that the
account's advantage came entirely from the excluded lever while the option machinery earned
nothing distinguishable from zero. MSG 1978 had the same problem — their 136 CBOE-listed names
were chosen by the exchanges partly on past performance — and solved it by **running everything
twice and reporting both**: the biased universe (beta 1.17, semiannual alpha **4.2%**) beside the
DJ 30 (beta 0.98, alpha **0.5%**), with the statement that the truth for a broadly diversified
holding lies somewhere between. 1982 fn. 25 repeats it over the extended window — S&P 500
semiannual 3.87%, sd 13.09%; 136-stock beta 1.17, alpha 3.68%; DJ beta 1.00, alpha 0.71%. **They
name the bias, in the direction that hurts them, before reporting a single strategy result.** §15
makes a claim of the same kind about one account with no control universe at all, and the honest
form of it is theirs: name the bias, size it where possible, and lead with the comparison that
does not depend on it. **II-20 and II-21 closed on 2026-08-05 and §09 now reports betas**, so this
item no longer sequences behind them — it inherits them. Two consequences. §09's risk subsection is
the model-side comparand §15's own beta should be set against, and §09 has already established the
house discipline for presenting one: state the estimator, and refuse the comparison with a
published figure computed another way. §15 should refuse it the same way rather than re-deriving
the reason.

**And a pointer into IV-1.** MSG 1982 §III simulates the put/call **conversion** — long stock,
long put, short call at one strike and expiry, riskless under parity — against rolling commercial
paper. Average excess return: **−0.051 / −0.059 / −0.095%** per half-year across the three
strikes on the 136-stock sample and **−0.061 / −0.119 / −0.209%** on the DJ (Table 3). Small,
negative, and *explained* rather than shrugged at: converters pay above the parity price for an
American put, and the position is slightly bearish, so a return a little below r is what theory
asks for. **That is the empirical ancestor of the free test** — run at m = r − δ and the economic
excess must vanish — which IV-1 carries in its "two internal checks" bullet as a check we run on
ourselves. One sentence noting the same test was run on real 1963–77 price paths, landing 5–21 bp
per half-year from zero with the residual accounted for, tells the reader both that the test is
the standard one and that a small non-zero residual is the expected outcome rather than a
failure. **Do not present the two as numerically comparable**: different construction, capital
base and measure. It is the shape of the check that transfers, not the size.

**IV-9. Which quantity §14 should measure, and the one the live book cannot measure at all.**
(From [Whitt (1991)](#ref:whitt-1991) §7 and §8(1) **[F]**, with
[Glynn & Whitt (1986)](#ref:glynn-whitt-1986) **[A]** and
[(1989, indirect)](#ref:glynn-whitt-1989-indirect) **[P]** behind it; 2026-08-04. Constrains IV-1
and IV-2 rather than adding a section.)

Little's law is assumption-free as an identity, and this item is about the fact that *estimating*
its terms from a finite record is not. Whitt puts it in one sentence: "the probability structure
underlying L = λW becomes crucial when we want to compare finite averages to their limits". §14
does exactly that comparison, on 55 lots.

**1. The indirect estimator is the better one, and we are in the case where it wins.** With λ
known, estimating L indirectly as λ·Ŵ is *more asymptotically efficient* than estimating L
directly from the inventory path — "provided that the interarrival and waiting times are
negatively correlated", which Whitt notes is the typical situation and is emphatically ours:
assignments cluster in drawdowns (III-2's common-shock arrivals), and lots assigned in a drawdown
are the deep, slow ones. So shorter gaps between arrivals go with longer holding times, which is
the sign the result wants. Glynn & Whitt go further — a linear control estimator, λŴ +
â(λ̂⁻¹ − λ⁻¹), is better still — and note that L = λW "does not change the asymptotic efficiency
when the arrival rate λ needs to be estimated as well".

**2. The estimator counts departures, not arrivals, and the reason is our censoring.** Whitt is
explicit that one works with the completed lots, D(t), and not with A(t), "because the time spent
in the system by customers still present at time t is typically not known". That is the live
book's 55-lots-40-resolved problem stated as an estimation convention. IV-1 already handles it
with Kaplan–Meier, which is the stronger treatment; the point here is that the naive alternative
has a name and a known bias direction, and §14 should say which it used.

**3. And the one that actually bites: the wheel is a partially observable system in Whitt's
sense.** §8(1) describes the case where L is cheap to observe and W is expensive — "in many
manufacturing settings it is much easier to count the work in process than it is to measure
production intervals … thus we may want to apply L = λW to estimate W using L, **even though the
statistical precision would be better using W**". That is the live account exactly: inventory
comes off the positions file continuously (5,463 lot-days), holding times need lots to have
finished. **But the difficulty he then raises is one this article has already quantified.** The
observed WIP includes items that will never become good product, so "what we want to observe … is
only the WIP that will eventually be good, but this eventually good WIP is not directly
observable". Our analogue is [eq:trapped](#eq:trapped): a fraction of lots never return at all.
So **L/λ is not an estimate of the mean holding time of lots that get called away** — it is
contaminated by exactly the population §10 says never leaves, and it is contaminated upward.
Nozari & Whitt is the reference for the repair; nobody has read it and §14 may not need it, but
the trap must not be walked into silently.

**What to do, and it is a paragraph in §14 plus a check.** State which estimator each live figure
uses; do not compare a live L/λ against the model's E[W] without saying what the trapped fraction
does to it; and keep the two uses of the identity apart, because they are different in kind. The
**arithmetic** use is the free consistency check on the ledger that II-30 identified — exact, assumption-free, can
only pass or reveal a bug. The **statistical** use is comparing a window's measured value to the
model's, which needs the probability structure and has confidence intervals. IV-2 already owes
intervals (Broadie–Chernov–Johannes); this is the same discipline reaching the quantity side.

**One thing worth knowing and not worth using.** [Glynn & Whitt (1986)](#ref:glynn-whitt-1986)
prove the CLTs are locked together the way the means are: the customer-average wait obeys a
central limit theorem **iff** the time-average queue length does, jointly, with simply related
limits. It is a satisfying fact and it is not a tool for us — our single-name book violates the
stationarity these CLTs assume, which is III-1's whole problem, and the honest route to intervals
on live figures stays the empirical one.

**IV-4. Live data keeps arriving — standing.** Statements land roughly monthly and will keep
landing until the article is frozen for release. **Every tranche is ingested when it arrives and
every live figure is recomputed on the whole corpus to date**; the procedure is
`drafts/tranche-record.md`, which also holds the running record and
the exact command list.
The out-of-sample pre-registration
(`drafts/2026-07-27-out-of-sample-preregistration.md`) fixes twelve predictions and a procedure;
**Appendix B, 2026-08-01, retired the trigger** and replaced it with that record, for the reason
the article should keep in view — the pre-registration bound estimation and inference with one
rule, and only the second needed protecting.

What still binds, and is not negotiable per tranche: refit, do not re-specify; no new features in
`selection_fit.py` without a dated amendment; classify the regime from the tranche's own universe
return *before* reading anything else off the refresh; report failures as failures, in a dated
appendix. P12 (impairment) is retired rather than pending.

**Scoring happens once, at freeze, against the accumulated record** — never tranche by tranche,
because a month is three or four lots against an excess whose interval is twenty-five points
wide. And the wording is fixed now, so it is not decided by whoever writes §14: the predictions
were **recorded before the data existed and checked afterwards, with the data examined
continuously in between**. They are not an out-of-sample test and the phrase must not appear.
P7's blind was partly opened on 2026-08-01 — the extended-window excess was seen before Appendix
B was drafted — and the scoring appendix says so.

**What P8 and P7's concavity are waiting for is a regime, not a tranche.** No quantity of monthly
data in a rising market tests "the selection edge shrinks when dips stop recovering". The
accumulated window is a rally on the market rule (+16.6%/yr). `USD4` was a drawdown on the book
rule for one month, which the next undid. The S&P 500 has fallen three months running since, by
1.11%, 3.02% and 1.30%, and `USD7` is the first tranche both rules call a drawdown: 5.3% together, a
mild fall still. That is the limitation the record exists to outlast. (The windows end on the last
day IBKR had reported, since 2027-01-02; on the Sydney dates `USD6` read as a drawdown on both.)

**A name that leaves the market needs a terminal return, chosen by how it leaves** (added
2026-12-09). AES was taken private for $15.00 a share in cash:
- **the deal:** a leak on 2025-07-08 (AES rose 19.8% the next session), agreed on 2026-03-02
  (−17.8% that day, the price being below the market's), and closed before the open on
  2026-12-02. AES's last session was therefore 2026-12-01;
- **its price series:** Yahoo still carries bars dated 12-03 and 12-04, flat at 15.04.

After a name's last bar, `prices.Series.adj_on_or_before` returns the same close on both days of
every later step. So `live_ledger.universe_benchmark` and `market_regime`'s book rule would hold
AES at a 0% return for the rest of any window, a silent drag of 1/110 on the basket. The right
treatment depends on how a name leaves:
- **a cash takeover:** a terminal return from the last close to the consideration, booked on
  the closing day (15.04 → 15.00 for AES, beside the stub dividend of 0.06369 paid on 12-01).
  Then the name leaves the basket, which in a daily equal-weighted basket is the same as
  reinvesting the proceeds across the rest;
- **a stock merger:** into the acquirer at the exchange ratio, or out at the implied value;
- **a failure** (a delisting to OTC, a bankruptcy): the delisting return, which is where
  survivorship bites. By Sergei's rule (2026-12-08) it counts only for a current-universe
  aristocrat that stops being one, and AES is not one of the 68.

In every case the bars after the last session are dropped.

**Implemented 2026-12-09, as proposed** (Sergei: "Your suggested treatment of the delisted
stocks looks correct, let's implement it this way"). `prices.EXITS` holds each name's last
session, how it left, its per-share proceeds, the last day its price was its own, and the
source. From it:
- a `Series` ends on the last session;
- `Series.basket_return` pays the exit value on the first step past it, then returns nothing;
  `live_ledger.universe_benchmark` and `market_regime.basket_report` use it;
- `Series.own_day` stops per-name estimates at the leak. `model_vs_live`'s σ and
  `per_name_spine`'s σ and window drift use it;
- `selection_fit` drops a name from the menu after its last session.

Every window to date ends before AES's last session, so the ledger, the spine, the regime, the
selection fit and the IV panel reproduce the seventh row exactly; only the per-name run moves,
through AES's window drift. The December ingest was the first window the payout reached.
**At each ingest, look for names that left the market and add them to `EXITS` first,** from
the deal's 8-K or the exchange's Form 25, never from the feed.

**A name under a cash offer is not a diffusion.** From the announcement to the close AES traded
near the deal price, carrying the risk of the deal breaking rather than a volatility.
- **The live units are untouched.** The account traded AES only in June and July 2025, before
  the leak, except one put written on 2025-07-07, which spanned it and expired.
- **The basket is affected.** It kept AES for nine months at a near-zero return.
- **So is any per-name measure over the window**, such as AES's σ or its whole-window drift in
  `per_name_spine.py`: it mixes the two deal days and the pinned months with the stock's own
  behaviour.

So a target stays in the basket to the close, as an index keeps it, since that is what holding
the universe would have earned; and it is left out of per-name estimates from the leak (both
implemented, above). The menu of `selection_fit` keeps it to its last session too, since it
could still be traded. The price cache's second source is INF-10.

**One thing to know before scoring.** Appendix A's restated P11 baseline of 56 d cannot be
reproduced by today's code: the same pre-tranche corpus now gives a Kaplan–Meier median of
**49 d**. Changes landed after that appendix was written on 2026-07-27 — the seam dedupe that
removed a phantom TSCO lot (56 → 55 lots, `8d6b592`) and the exclusion of EMLC and 9988
(`6aaf681`) are the candidates. Score P11 against a baseline re-measured with the code of the
day, and say so. (With tranche 3 the figure reads 56 d again — two different corpora agreeing by
coincidence, not the prediction landing. Tranche 4 reads 56 d a third time, and that one *is*
worth something: it held across a tranche that resolved seven lots, so it is no longer the same
censored curve reappearing. Tranche 5 reads 57 d, with nine of its sixteen censored lots under
four weeks old, and tranche 6 reads 63 d as they aged a month. Tranche 7 holds 63 d across eight
exits, and tranche 8 across one.) Every Appendix A baseline also
restates on corrected price dates (2026-11-05): score against the record's corrected first row,
not against the appendix.

**IV-11. Describe the pre-registrations publicly** (added 2026-12-08). The out-of-sample
pre-registration (`drafts/2026-07-27-out-of-sample-preregistration.md`) and the selection-rule one
(`drafts/2026-07-27-selection-rule-preregistration.md`) left the repository with the rest of
`drafts/` on 2026-12-08, so the scoring IV-4 describes now rests on documents no reader can open.
Before §14 or §15 quotes a prediction, write a public account of them:

- **What was predicted, and when:** P1–P12, and the selection rule's rules 4–6, fixed on
  2026-07-27.
- **What each appendix changed, and why:**
  - **A**, the universe list and the open-price convention;
  - **B**, the trigger retired in favour of the tranche record;
  - **C**, the market rule added beside the book rule;
  - **D**, options counted per name × strike × expiry and every lot weighted the same, both
    decided after the seventh tranche showed P1 at −26.1% on contracts. In units alone it read
    −21.6%; with lot weights, −13.5%.
- **How scoring at freeze works.**

The originals and Appendices A–C as they stood at `b41ca77` remain in this repository's public
history, which is the timestamp a reader can check. Appendix D and anything later are not
public, so the account must state them in full rather than cite them. Its form — an article
appendix, or a document of its own here — is open; decide it with IV-1 and IV-2.

**IV-12. Does all news have the same effect?** (Added 2026-12-10, Sergei.) The news split under
III-1 has two classes: an earnings date (an 8-K carrying Item 2.02) in the month before entry,
or none. A lot that fell on any other kind of filing counts as *no news*: a deal, a management
change, guidance or an impairment. Nobody has measured whether that is right. Such falls might
come back like falls without news, persist like falls on earnings, or differ by item. Measure it
before anything is built on it:

- **On the universe first.** In the 68-name calibration universe from 2005 to 2026, where
  `code/reversion.py` measured the no-earnings reversal, split the no-earnings 20-session drifts
  down two ways: by whether a non-earnings 8-K was filed inside the drift, and by its items. The
  live lots are too few to carry a split by item.
- **Then on the live lots**, checking the sign only.
- **Caveats.** The item tags are the filers' own. Some earnings releases carry only Item 9.01,
  and foreign issuers file 6-Ks, which carry no items at all.

What waits on it: the companion screener, a separate private tool, lists other 8-Ks with their
items but lets only earnings set its news flag. That changes only on this item's answer.

**Measured 2026-12-16** (`drafts/2026-12-16-news-by-kind.md` and its scripts). Sergei set the
question the screener needs answered: does an announcement, before the sale or scheduled inside
the put's life, change the chance of assignment? In plain words, sell the put or skip the name
until the news settles. The work used three samples:
- the 68 names;
- a wider universe of 212: the operator's own screen of 2026-12-13, US filers, loaded with
  `earnings.py`'s rules into a cache of its own, with the list kept out of the repository;
- the live book: 828 put units and 63 lots with dated news.

- **A results release inside a weekly put's life raises assignment.** The universe uses
  hypothetical puts at a fixed distance in the sale's ordinary σ (z), assigned when the expiry
  close is below the strike. In the 212, a weekly put is assigned 18.2% of the time with a release
  ahead and 8.7% without, both at z 1.3. At z 1.8 it is 12.5% against 4.3%. z 1.8 is where the live
  strikes sat over releases, since higher implied volatility moves a strike out, so 12.5% is the
  rate at the strike actually sold. Four-week puts: 10.9% against 8.3%.
- **Live, 110 put units spanning a release:**
  - assigned 13.6%, against 7.4% with no release ahead;
  - premium 0.68% of the strike against a payoff of 0.76%, so premium less payoff −0.08%, against
    +0.21% with no release ahead;
  - assigned lots 5.8% below the strike, against 1.6%.
- **An announcement before the sale does not change assignment.** Earnings, another 8-K or nothing
  in the month before gives 8.4–9.0% in the 212 and 7–8% live. A fall into the sale adds a point or
  two, whatever caused it.
- **Results 8-Ks off the picked date inside the put's life** raise weekly assignment nearly as
  much as a release, 15.8% at z 1.3. They come in two kinds:
  - **regular mid-quarter updates**, from 17 names, predictable from each name's own history:
    14.7%, and shallow;
  - **sporadic pre-announcements:** 16.4%, deep, and arriving in about 0.3% of put-weeks.
- **After a fall, news decides how much of it is permanent.** That matters to the lot, not the
  put. In the 212, one-day falls of −2 σ on earnings keep falling (−0.08 of the fall at 21
  sessions). Falls on a material non-earnings 8-K keep falling more: −0.26 at 63 sessions, against
  +0.05 with nothing filed (difference P 0.97–0.99). The exception is deals (1.01, 1.02, 2.01), which
  give back about a third within a month. Live lots after the first week, net of β × NOBL: +9%/yr
  after earnings, +25% after another 8-K, +69% after nothing (III-1).
- **Drifts down show nothing in the 212.** The 68's slow no-news reversion (+0.11 to +0.12 of
  the fall at 42–63 sessions) does not appear there (+0.04, −0.00). It is the event-study evidence
  for the slow temporary component (`reversion.py`, `Config.temp`), but too noisy to count against it:
  the 212's variance ratios carry the component (below).
- **Most 8-Ks are not price news.** The two-session move on a filing day, in local σ, against 1.00
  for an ordinary day:

  | filing | move |
  |---|---|
  | earnings | 3.3 |
  | any other 8-K | 1.2 |
  | Item 7.01 | 1.4 |
  | off-date 2.02 | 2.0 |
  | 5.02, 5.07, 2.03 | ordinary |
- **Dividends and splits cannot be timed** from the caches, which date them at the ex-date.
  Today's aristocrats made no ordinary cut, by construction.
- **Found on the way:** earnings.py's rule (the last Item 2.02 before each periodic report)
  misses the release in 29 of 4,478 in-sample quarters of the 68, five of them XOM year-ends. That
  is too small to move the calibration. **Open:** fix the rule, or leave it recorded.

**The premium over a release, priced 2026-12-17** (`drafts/2026-12-17-release-premium.py`). The same
hypothetical puts on the 212 names, 2019–2026, priced as IV-14 prices its own, with separate factors
for weeks holding a release. Premium less payoff, as a share of the strike, the lot marked at expiry:

| put | release inside | none | difference |
|---|---|---|---|
| weekly, z 1.8 | +0.007% | +0.003% | none [−0.05 .. +0.06] |
| weekly, z 1.3 (factor extrapolated) | −0.11% | −0.03% | −0.08 [−0.15 .. 0.00] |
| four weeks, z 1.3 | +0.25% | +0.03% | +0.22; without 2020 +0.14 [+0.04 .. +0.24] |

- **On average the release is fairly priced** at the distance the operator sells at over one, z 1.8.
- **The cost is the tail.** The worst twentieth of those puts lose 6.4% of the strike against 2.1%.
  They are assigned 13.5% of the time against 4.4%, and 3.7% deep against 2.6%.
- **The live result above does not generalise.** Its shortfall (−0.08% against +0.21%) rested, for
  weekly puts, on 47 units in one regime.
- **An ordinary weekly put keeps about nothing** at these prices. That is wide-sample evidence for
  §09's "The premium is real. It also does not arrive."

**The 212's variance ratios, measured 2026-12-23** (`drafts/2026-12-23-wider-variance-ratios.md`).
- **The temporary components are not the aristocrats' own.** Net of the equal-weight mean the 212 read
  0.89 at a month and 0.83 at a quarter, as the 68 do, and 0.76 at a year. The 144 names outside the
  calibration set match the 60 inside it to a quarter, in 2005–2015 and in 2016–2026 alike.
- **The market's own moves come back too,** since 1988: the S&P 500 reads 0.76 at a month and 0.67 at a
  quarter, crises in. The equal-weight index since 2005 leans the same way, but a random walk reads as low
  about one time in six; and before 1988 portfolios' weekly returns continued.
- **The model stays as it is** (Sergei, 2026-12-23): §06 says how the market has behaved, and §09 what giving
  its part the recent tendency would add, a lead of 1.6 points at thirty years for 0.8.
- **Open:** `reversion.py` divides its ratios by 1 − q/n̄, which is too weak at long horizons. On random walks
  with the same panel the 68's year reads 0.895, not 0.933, so §06's 0.76 at a year is nearer 0.80. The pinned
  parameters fit the 212's corrected ratios well (rms 0.009), so the correction need not move them.

**Still open:** the outlook, which calls a premium for earnings risk "an edge left to be measured". For weekly and four-week
puts it now has been. A rule built on the live figures is to be pre-registered before it is used.

**IV-13. What does a sector-wide move do to a name?** (Added 2026-12-16, Sergei.) So far a
name's move has been split two ways: the market's part, as beta times SPY or NOBL (III-1's
market split, 2026-12-08), and the rest, treated as the name's own. A sector moving together
falls in between and has not been measured. Several things hang on it:

- **Assignment.** For the screener the question is whether a put sold now is more likely to be
  assigned, and so whether to sell it or skip the name until things settle. That matters after a
  sector fall, and when the sector is still falling at the time of the sale.
- **After assignment.** A fall can be split into market, sector and the name's own part. Does each
  part come back or keep going, over the put's life (a week, a month) and over a lot's months 2–3?
  The literature points both ways at once:
  - industries' returns persist, most strongly over the next month
    ([Moskowitz & Grinblatt 1999](#ref:moskowitz-grinblatt-1999));
  - industry news reaches the followers slowly, bad news most of all ([Hou 2007](#ref:hou-2007));
  - the part of a stock's month that news does not explain, measured against its industry,
    reverses ([Da, Liu & Schaumburg 2014](#ref:da-liu-schaumburg-2014)).

  So the peers' part of a fall would keep going and the name's own part would come back.
- **Peers' news.** Does a peer's earnings or guidance move the name, and does that move last?
  [Christensen, Timmermann & Veliyev](#ref:christensen-timmermann-veliyev-2024) find that
  announcements raise the chance of jumps in firms that announced nothing.
- **Clustering.** Assignments that arrive together within a sector concentrate the book. That
  is III-2's common-shock arrivals at the sector level rather than the market's.

**Method settled with Sergei, 2026-12-16.**
- **Peers, not sectors.** Fixed lists missed 2026's software fall, in which software names fell
  while chip names in the same sector rose: the research database's sector column, the SPDR
  sector ETFs and SIC codes all did. A name's peers are the names whose weekly returns, net of
  the market, correlated most with its own: at least 0.7 times its closest one, 3 to 40 of them.
  There are two sets, over the 5 years and over the 1 year before.
- **The pool.** Peers are drawn from today's S&P 500 and the operator's screen, each worth $5B at
  the date.
- **The market** is the equal-weight S&P 500 (RSP). Since 2024 the screen's names have barely
  moved with SPY: an equal-weight basket of them had R² 0.19 against it in 2026.
- **Refits.** Everything is refitted every 13 weeks from past data only.
- **The article.** The method is to be described there.

**Measured on the screen's universe, 2010–2026, the same day.**
- **The split of a week.** A week's variance is about 0.31 the market's, 0.18 the peers' and 0.46
  the name's own.
- **The peers' share is growing:** from 0.09 in 2010–14 to 0.27 in 2025–26.
- **Over four weeks the peers matter more.** Outside 2020 they carry a quarter of a deep
  four-week fall, more than the market does.
- **Assignment is unchanged by a peers' fall into the sale.** For IV-12's hypothetical weekly
  puts at z 1.3, 2020 out, it is 8.6% against 8.8%. It does change after the market's own deep
  week: 13.8%.
- **After the fall, the literature's prediction fails.**
  - **The peers' part neither continues nor clearly comes back.** The one exception is a
    four-week slide of the peers, a fifth of which is given back within a month, net of the market.
  - **The name's own part without news does nothing.** The name resumes its drift from the lower
    level.
  - **The market's part comes back:** a quarter of a market-led four-week fall within a month and
    two fifths within a quarter, net of the name's drift.
  - **The screener therefore gets no flag from the peers.**

**Why the literature differs, measured the same day.** Moskowitz & Grinblatt's industry momentum
strategy was rerun on Ken French's value-weighted industry portfolios of all CRSP stocks. In their
period it reproduces: buying last month's three best industries and selling the three worst
earned 1.16% a month in 1963–95, against their 1.05%. Since 1995 it has weakened in all stocks
(0.5–0.7% a month, no longer significant). Among today's large caps, the S&P 500 and the
operator's screen in their 20 industries, it is absent since 2005 (−0.24% a month). That fits
[Hou](#ref:hou-2007): the momentum lives in small firms that lag their industry's leaders, and
this universe holds only leaders. **If the article cites any of these authors, it states this
finding beside them** (Sergei, 2026-12-16): their effect reproduces in their period, has faded
since, and does not reach the large dividend names the wheel is run on.

**The rest, measured the same day.**
- **The live book's sign agrees where it has data.**
  - A peers' fall before the sale does not raise assignment, and the name's own fall does.
  - The market's deep week came before only three sales.
  - Lots after a peer-led fall earned the most after their first week, net of beta × RSP. That is
    the universe's one sign of a give-back, stronger, on 18 lots in one regime.
- **Peers' news.**
  - When a peer reports results, the name moves about a tenth of the peer's move, net of the
    market, and twice that when the peer is the season's first reporter among its peers
    ([Christensen, Timmermann & Veliyev](#ref:christensen-timmermann-veliyev-2024)).
  - The move stays: nothing comes back within a week, and a sliver follows over a month.
  - A peer's release inside a put's life does not change its assignment. Only when a third of
    the peers or more report inside a weekly put does it edge up (8.8% to 10.0%).
- **Clustering.**
  - Two peers' puts are both assigned 1.5 times as often as the week's common rate implies.
    That holds without results releases and without 2020's crash, so the peers carry a common
    shock of their own under the market's, III-2's at the peers' level.
  - A book of ten close peers expects as many assignments a week as ten random names. But it
    takes five or more at once half as often again (6.6% of weeks against 4.3%).
  - In the live book, peer pairs show no clustering beyond their expiry's rate, with 248 pairs.

**What it settles.**
- **For the screener, the peers give no skip rule.** A peer fall, a peer's release and peers'
  momentum change neither assignment nor recovery enough to act on. The name's own release
  remains the flag that matters (IV-12).
- **The deep market week** is the one signal at the sale (13.8% against 8.8%). Whether the
  premium pays for it can now be priced, as IV-14 prices its puts, and has not been. The nearest
  reading is IV-14's: puts sold on the Mondays when the market opened down most earned more.
- **The clustering belongs to §13** and to a later portfolio view: how much of the book sits in
  one peer set.

**IV-14. Do the operator's technical rules pay?** (Opened 2026-12-17, Sergei; written up here
2026-12-22.) The selection fit (IV-2) measured what he prefers: names low in their five-year range
(rule 4) and oversold (rule 6), and, against his own rule 5, names still falling. It never asked
whether that pays, and the screener needed to know before filtering on the rules. Two studies, each
pre-registered before any outcome was read: the rules themselves
(`drafts/2026-12-17-technical-rules-preregistration.md`), and H5, the move at Monday's open
(`drafts/2026-12-19-todays-move-preregistration.md`). Their later appendices are exploratory.

**The sample.** Every name on the operator's screen in every week from November 2019 to December
2026, as the screen stood that week, the names that later left it included: 368 weeks, 377 names,
59,259 entries. Each is a hypothetical weekly put at z 1.3 (IV-12's distance). An assigned lot gets
four-week calls at the strike until it is called away, and is marked after two years if it is still
held. Weeks with a results release inside the put are left out. The measure is the return a year on
the capital tied up, with the assignment depth and the worst twentieth beside it, and 90% intervals
by calendar month.

**How the options are priced.** By Black–Scholes, at a volatility taken from real quotes but not
contract by contract. The source is DoltHub's free 30-day implied volatility for each name
(`post-no-preference/options`, CC BY-SA 4.0), times a factor fitted to the account's own 2025–26
fills: 0.93 for the weekly put, 0.94 for the four-week call. It tracked the fills better than a
trailing σ in every bucket of 50 or more, above all after falls, where a trailing σ prices too low
(`drafts/2026-12-17-dolthub-vs-fills.py`). Two limits:
- an entry with no value on the sale day is left out (12.5%, mostly foreign names);
- the factors are assumed to hold for 2019–2024, where there are no fills to check them.

**A correction to quote by.** The first runs left out lots still open when the data end, which kept
the late winners and dropped the trapped lots: all entries earned 10.6% a year that way and 8.1%
with those lots marked. The figures here are marked, with the finished cohort (sales to November
2024) after the slash. Exploratory appendices from before 2026-12-22 were not rerun, so quote
nothing from them.

**The rules,** in points of return a year, a fifth being set against the middle three:

| | difference | reading |
|---|---|---|
| the filter against every other entry | **+4.0 [+1.8 .. +6.1]** / +5.0 [+2.6 .. +7.2] | pays |
| rule 6, the deepest fifth of dips | **+3.3 [+1.1 .. +5.6]** / +2.5 [−0.1 .. +5.6] | pays |
| rule 4, the lowest fifth of the range | +1.5 [−0.6 .. +3.6] / +1.1 [−0.8 .. +2.9] | not shown |
| rule 5, a steady fall against an uneven one | −0.5 [−3.7 .. +3.1] / +0.5 [−2.9 .. +5.0] | not shown |

- **The filter** is the one the screener now uses: between 0.15 and 0.5 of the five-year range on
  log prices, and not a steady fall.
- **Its cuts were set after seeing the results,** and so was the band rule 6 is read on (20 days,
  the operator's own, in place of the 30 first registered). So +4.0 is measured on the data that
  chose it and may flatter the filter. Only data it has not seen can test it.
- **Below 0.15 is the danger.** The worst twentieth there lose 8.4% of the strike against 2.2%
  inside the filter.
- **Rule 5 is about the tail:** after a steady fall a held lot's worst close is 2.8 points lower
  [−5.0 .. −0.3].
- **Inside the filter the dip carries the ranking.** It spans +7.4 points [+1.9 .. +12.5]; how low
  the name sits in its range adds nothing (−0.2 [−6.5 .. +6.2]).
- **News behind a fall does not spoil the put.** After a one-day fall on results or a material 8-K
  the price slips further (IV-12), yet puts sold in the month after it earned 2.7 points more than
  after a fall on nothing filed [+0.9 .. +4.4]. The live lots' split runs the other way (III-1), on
  63 lots in one regime.

**Monday's open (H5),** 2020 left out because its split into market, peers and own is unreliable:

| sold after | difference |
|---|---|
| the market's worst fifth of Monday opens | **+6.9 [+3.7 .. +10.4]** / +3.1 [+0.2 .. +8.4] |
| a large fall in the peers' part (the lowest 5%), same Mondays | **+4.8 [+1.5 .. +7.9]** / +5.7 [+3.3 .. +8.4] |
| a fall in the name's own part of an ordinary day's move or more, same Mondays | **+8.0 [+5.2 .. +11.2]** / +8.6 [+5.6 .. +12.2] |
| the main test: the own part beside the score, inside the filter, per ordinary move down | +1.1 [−0.5 .. +3.2] / +1.7 [−0.6 .. +5.8] |

So falls at the open pay across the screen, whichever part they come from. Among the names that pass
the filter no gain is shown, and large own falls there are too few to judge. The screener displays
the moves and flags none of them.

**What it bears on, and what is open.**
- **What the gain is made of.** Priced at a trailing σ, rule 6's gain fell from +2.4 to +1.1, its
  interval spanning zero (a check from before the correction, with the left-out names back in). So
  part of it may be a richer premium after a fall rather than a price that recovers. Split each
  entry's return into the share's part and the options' part. Until then IV-14 is not evidence for
  §06's temporary components.
- **Which part of a fall comes back.** §06 gives the recovery to the name's own part and none to the
  market's over weeks and months. The wider measurements do not line up with that: IV-12's drifts
  show no recovery in the 212, IV-13 finds it in the market's part, and H5 finds puts paying more
  after a fall at the open in any of the three. **Measured 2026-12-23** (IV-12): every part comes back, the
  market's most since 1988, and §06 now says so. For §13: a recovery that belongs to the market does not
  diversify.
- **The size of entry timing.** §04 says only that the operator's judgment mattered more than the
  option machinery, and leaves both to §15. IV-2's entry-timing rung reads +34.03%. Applied to
  every name for seven years, the rules earn about 4 points. The two measures differ and cannot be
  subtracted, but the distance suggests that most of the rung is the window. Weigh it in §15's
  verdict and in the outlook's entry filter, which calls the operator's judgment a different kind of project:
  part of that judgment is now a stated rule with a measured size.
- **The live record changes policy when the operator starts trading from the screener.** By
  2026-12-22 he had not: it is still in development. From the first put chosen from it, a name with a
  results release due is skipped, and the filter and score order the rest. Later trades therefore
  cannot test rules 4–6, because the tool applies them. Skipping releases also lowers the assignment
  rate by itself, from 8.3% of all 828 units to the 7.4% of those with no release inside, which moves
  P1 whatever the model does. On that date, mark the break in the tranche record and amend the
  selection-rule pre-registration with the filter and score as they then stand.
- **The selection fit, on the true menus.** Each week's screen as it stood now exists, in place of a
  menu rebuilt from the names traded. Refit before §15 quotes the coefficients.
- **One regime.** 2019–2026 holds one crash. A timing rule that pays is a claim of mean reversion,
  and is to be reported as one.

## Infrastructure and assembly

One standing discipline, inherited from Part II's code half and closing with no item: **every
number a section quotes gets a check under that section's heading.** For anything with a formula
behind it that is now enforced mechanically by INF-5's coverage test; INF-2 carries the rest into
Parts III and IV. Prose figures with no formula behind them are the residue it cannot reach —
II-16's stale "four years" survived the weekly-cadence change of 2026-07-26 for exactly that
reason — so a section's narrative numbers still have to be re-read by hand when a running
parameter moves.

**INF-2. Extend `verify_examples.py` to Parts III and IV — and decide about the live figures.**
Every number in §12–§15 needs a check, on the same section-by-section discipline as the rest, and
every formula they display needs an example module under INF-5's policy. Two open questions:
whether the portfolio results get their own Monte Carlo cross-check the way the single-name spine
did, and — the real gap — that **no check reproduces the live-account figures at all**. §15 will
quote a ledger produced by `live_ledger.py` against statement data; if those numbers move, nothing
tells us. At minimum, pin the headline ledger figures in a regression check so a change in
`analyze_statement.py` cannot silently restate the article.

The withdrawal of I-3 sharpened this: a figure that lives only in a draft, with **no script
behind it**, survived into TODO as a finding and was wrong about what it measured. The concrete
piece of that episode worth keeping is the **per-lot call-strike classification** — every call
scored against the layers actually held when it was written, not against one basis per name.
It exists nowhere in `code/`; the reconstruction that withdrew I-3 was ad hoc. Put it in
`analyze_statement.py` beside the lot lifecycle, where it can be re-run.

**INF-3. The LaTeX assembly pipeline.** Unicode-math → LaTeX conversion, `{#sec:...}` anchors →
`\label`/`\ref`, `{#eq:...}` → numbered `equation` environments with `\eqref`. Tooling decision
deferred until the sections stabilise, which is now close: pick it once Part IV drafts. The
generated appendix (`sections/99-reproduction.md`) needs a place in that pipeline too.

**INF-4. Figures.** The ASCII payoff diagrams in the §02 detour are placeholders and must be
redrawn as proper vector figures (TikZ or similar) at assembly. Worth reviewing at the same time
whether Parts II–IV want figures they currently do without — the depth census, the survival
curve and the live-versus-model comparisons are all natural candidates and none is drawn.
**One more joined the list on 2026-07-29:** II-7's (σ, μ) plane, where both stability boundaries
are curves rather than points and the band between them — lot count stationary, capital integral
divergent — is visible as an area. `sensitivity()` prints it as a text grid; it wants to be drawn.

**INF-5. Every quoted number gets a formula, a runnable script and a footnote.** The
infrastructure landed 2026-07-30 — `code/examples/` with a harness, a module per formula, frozen
cases, a generated appendix (`sections/99-reproduction.md`), eleven compositions promoted into
`model.py`, and a coverage test wired into `verify_examples.py` that
asserts every displayed `{#eq:...}` has a registered example, every example is cited from the
prose, and every footnote names the script that actually backs its formula. The write-up, the
design decision behind it (a `Case` *is* a command line) and the three prose errors it surfaced
are in [`DONE.md`](DONE.md). The module, formula and case counts all grow with the article and are
printed by `verify_examples.py` on every run; do not record them here. **Two items of follow-up
remain, and both were re-checked on 2026-08-05 and are still live.**

- **Five lower-value formula gaps**, all of them numbers quoted without a displayed formula: the
  census moments (§08's mean depth of 38 log-points and weighted q 0.067), the cost-basis capital of §09
  (18.23, where `eq:capital` gives market value only), the volatility-premium slope ("about 45
  basis points" per point, a finite difference over the sweep), the sticky-dividend fixed point
  (§09:151, described in prose but never displayed), and x\* = ln(1 + ν/δ) (§09, displayed inline
  but unnumbered). Each is backed by a script and a footnote already; what is missing is only the
  display in the prose.
- **§00's anchor registry has drifted from the sections, and the coverage test cannot see it**
  (found 2026-07-30, during the TODO cleanup; halved the same day). `sections/00-notation.md`
  Conventions is declared the single source of truth for anchors, and it **omits** `eq:screen-gap`
  (05), `eq:little-finite` (08), `eq:mark-loss` and `eq:giveaway` (09) — the four formulas INF-5
  itself added. It was also wrong in the other direction, listing `eq:account-criterion` under §10
  where no section displayed it; **II-12 displayed it on 2026-07-30**, so that half is closed and
  the registry is now only incomplete rather than also false. `coverage()` reads
  `declared_anchors()` off the displays themselves, so a registry that disagrees with them is
  invisible to it. Fix the list, and add the missing guard: parse §00's registry and assert it
  matches the displayed set exactly, per section. That closes the one remaining way a numbered
  formula can be promised and not exist — and it is the guard that would have caught
  `eq:account-criterion` sitting promised-but-absent for a day.

**INF-7. Pin the live-figure window before release.** (Raised 2026-08-01, when tranche 3
arrived; deferred to release by the operator, who wants the figures tracking the data until
then. The cut itself exists since 2027-01-02.)

Every script that reads the account derives its own window from the data — `live_ledger.main`
takes `end = max(close dates)`, and `model_vs_live`, `selection_fit` and `iv_panel` follow it.
By default none has a cutoff. So **a fetch into IBKR-to-Xero's store silently restates every live
figure the article quotes**, in §02, §05, §07, §09 and §15, with nothing recording which window
a sentence was measured on. That is INF-2's "no check reproduces the live-account figures at
all", arriving as a fact rather than a risk: the 2026-08-01 refresh moved seven prose figures
and every bullet of IV-1 and IV-2.

`--through DATE` on each script is that cut, applied at read time in `statements.read` by IBKR's
report date, and the scripts' first line prints the day they read through. It gives the same rows as
each of the eight CSV corpora did. **Left for release:** freeze the default at the date the article
is measured on, so a later tranche cannot restate a published number without someone typing the
flag.

**INF-8. Two implied-volatility inverters, and only one may live.** (Raised 2026-08-07, when
§05 gained [eq:iv](#eq:iv) and needed a solver a worked example could call.) `model.implied_vol`
now defines the inversion, because `model.py` is the single source of formulas and the article
displays this one. `iv_panel.implied_vol` predates it and is a near-copy: same bisection, same
monotonicity argument, its own `IV_LO`/`IV_HI` bounds and its own `None`-out-of-range behaviour
for bad quotes.

The duplication was left standing deliberately rather than refactored on the spot. `iv_panel`
feeds every live implied-volatility figure §09 quotes — the 29%-against-33% weekly-put versus
four-week-call pair, the six-points-against-three skew reading, the depth effect — and
collapsing the two inverters inside a §05 pass would put those numbers at risk with no §09
review to catch it.

Settle it when §09 is next opened: have `iv_panel.implied_vol` delegate to `model.implied_vol`,
keeping the range-guard wrapper where the data cleaning belongs, and **diff every §09 live
figure before and after**. If any moves, the two solvers disagreed and that is a finding rather
than a refactor.

**INF-9. Speed up the simulator's fitted process.** (Raised 2026-11-22, Sergei, while step 7
of II-40's plan ran for about three hours: "please write down the optimization in todo".)
`wheel_sim.py --scenario fittedvol`, `earnterm` and `magnitudes` run in parallel already. The
batches go through one `ProcessPoolExecutor` on every logical CPU, and `fairprice` builds its
tables eight rows at a time. But the inner loop is plain Python. Every path steps
`volprocess.Process` one session at a time, 260 a year, and every option sale reads the tables
through a 16- to 64-term interpolation in Python. The book delta (`eff_delta`) adds a gradient
read per open lot per week.
- **The main gain:** the price path does not depend on what the wheel does. So each batch's
  paths (log S and the two factors at every session, earnings included) can be generated
  beforehand with numpy, vectorized across paths, and the event loop can then read S and h
  at the weekly events only. That cuts the Python work about fivefold where it is spent;
  perhaps two to three times overall.
- **Then:** the table reads, vectorized over a week's sales across a batch's paths, or the
  tables resampled onto a finer grid read linearly.
- **The check:** the new draws differ from `random.Random`'s, so the results match
  statistically, not byte for byte. The exact tests (`fittedvol`'s twin-paired excess
  against −leak and against Δ̄·(μ − r) − leak) must still pass, and a 640-path run of each
  scenario must agree with the old code within errors. Constant σ, and every scenario that
  does not use the fitted process, must stay byte-identical. That is `wheel_sim.py`'s
  standing regression guard; diff `dollars` and `stochvol` against the committed version.
- **When:** before the next large batch, such as §11's constrained account under the fitted
  process or a rerun of step 7, not in the middle of one.

**Done the same day, and measured** (before restarting step 7, at Sergei's request).
- **The paths are stepped beforehand** (`fairprice.path_states`), a batch at a time in
  numpy, and the event loop reads them at the weekly events.
- **The state's interpolation weights are cached per event** (`volprocess.Tables._weights`).
  That is exact, and gains little: in a typical week only one or two lots' calls expire.
- **Single-process, the gain was only about 10%.** The profile puts the time in the weekly
  bookkeeping, not the stepping: `run_path` 4.1s, the call reads 3.7s and Black–Scholes 1.2s,
  of 17s profiled. So this item's "two to three times" was wrong for one process.
- **In the pool the gain was large:** `--scenario fittedvol` at 640 paths, four runs, took
  31 seconds against several minutes before.
- **The checks passed.** At 640 paths, the fitted μ = r excess plus leak is −1.3 ± 1.0bp.
  Paired, the fitted real-world test reads −1.1 ± 0.4bp against constant σ's −0.8 ± 0.5bp.
  Inventory and the gap ratio agree with the old stepping within errors. `dollars` and
  `stochvol` are byte-identical.
- **Two memory fixes made at the same time,** after step 7's first run was stopped for want
  of memory:
  - a pool worker keeps one table set at a time (`wheel_sim.fitted_parts`);
  - `magnitudes` writes each process and regime as it finishes, and resumes from what is
    written.
- **What would still pay:** vectorizing the wheel's per-lot bookkeeping across paths, a
  rewrite. Left open, to be weighed if a batch ever needs it.

**INF-10. A second price source** (added 2026-12-09, Sergei: "the situation could keep repeating
with other names, so we'd need a backup data source"). `prices.py` reads Yahoo alone, and Yahoo
has failed it three ways:
- **It withdrew AES's and KVUE's daily bars when they left the market**, serving one bar. For
  AES this lasted at least 2026-12-04 to 2026-12-08; on 2026-12-09 its full daily history from
  2018 was served again. `prices.merge()` guards a cached history against erasure. It cannot
  restore a history that was never cached, or survive a change in how Yahoo treats scripted
  clients: `prices.py` sends a bare browser User-Agent, which Yahoo has tolerated so far.
- **It serves bars after trading stopped.** AES's take-private closed before the open on
  2026-12-02, and Yahoo carries bars dated 12-03 and 12-04 (IV-4).
- **It misdated half of every year's bars** (2026-11-05). A Saturday among the cached dates
  found it, and nothing else would have.

**Candidates.** Each needs an account and an API key, and which address registers it is Sergei's
to say:
- **Massive** (Polygon.io until its rebrand): a free plan with end-of-day bars, 5 calls a
  minute and 2 years of history. It keeps delisted tickers' history, marked inactive
  (`active=false`). Two years would have covered the whole of AES's rebuild.
- **Tiingo:** a free tier with long history. Whether that tier serves delisted tickers is
  unconfirmed; test it on a known one.
- **EODHD:** delisted tickers in every package. Its free tier's limits are to check.
- **Paid and survivorship-free:** Sharadar (Nasdaq Data Link), Norgate, CRSP.
- **Ruled out:** Stooq now puts a JavaScript browser check in front of its CSV downloads, and
  getting past a bot check is not something we do.

**The lean:** Massive as the second source, read when Yahoo loses days or fails. At each ingest
it is compared with Yahoo on every overlapping day, and any disagreement is reported rather than
merged silently. Exits and halts come from `prices.EXITS` (IV-4), not from either feed.

**Postponed** (Sergei, 2026-12-09: "Let's postpone the decision on the backup sources, just
write them down to come to later"). Nothing is registered. Come back to it before another
name's history is at risk, or before the freeze at the latest.
