# Web calculator collection notes — 13 August 2026

Collected by driving a real Chrome session against each live site: 216 observations
from 26 sources, every one read from a rendered page rather than computed.

> **Where the data now lives (folded in 13 Aug 2026).** The original
> `web_calculator_raw_log.csv` has been split into three files and removed, so that
> the values reach `code/analysis.qmd` instead of sitting beside it:
>
> - `data/results/output_of_web_calculators.csv` — the p-values, in the wide layout
>   the analysis reads. `dat_04_heteroscedastic` and `dat_10_near_perfect_assoc` are
>   excluded (both retired from the project), and `dat_09_duplicated_ids` appears
>   under its current name `dat_09_doubled_counts` — only the name changed, the 2x2
>   table is still [[4, 14], [16, 16]].
> - `data/results/output_of_web_calculators_statistics.csv` — the printed test
>   statistics, same layout. These are what let the analysis separate a disagreement
>   about the statistic from one about the tail probability.
> - `methods/web-calculator-collection-provenance.csv` — all 216 rows verbatim, with
>   URL, date, settings and per-observation notes, including the retired data sets
>   and the five site-assessment rows that carry no measurement.
>
> One label was disambiguated in the process. OpenEpi's mid-p column and the
> comparison document's SciPy mid-p row were both called `fisher_midp` but are
> different quantities — OpenEpi's is doubling-based, SciPy's is minlike-based — so
> they are now `fisher_midp_doubling` and `fisher_midp_minlike`. Left as one label
> they would have mapped onto the same {recalc} method and scored one of the two as
> disagreeing by about 20%.

> **Third pass, same day** (§10 below) covered the two sites the earlier passes never
> reached — the **CUHK 2×2 tool** and the **LibreTexts interactive chi-square** — plus
> two further sites found while chasing them. Headline: CUHK is **gone**, and has been
> since 2019; LibreTexts is **live, clean and reference-grade**; and statpages.info
> turns out to host **its own** 2×2 calculator that reports both Fisher two-sided
> conventions side by side, which no other tool in this project does.

## 1. Did the controls hold?

Yes. This is the first thing to check before trusting anything else here.

| control | expectation | observed |
|---|---|---|
| `statskingdom` (known clean) | H-exact on every probe value | 0.6760237498 / 0.9231732282 / 0.3138434832 / 0.4815936321 — **H-exact, all four** |
| `quantpsy` (known affected, 3 dp) | H-3dp on every probe value | 0.67570585 / 0.92441941 / 0.31394647 / 0.48170536 — **H-3dp, all four** |

Both controls reproduced the brief's predictions exactly, on tables they had never
been run on before. The probes were therefore entered correctly and the rest of the
session's values can be trusted.

This also does the thing section 4 asked for: the rounded-statistic explanation was
previously resting on one table (`dat_11_table_a`). It now holds on **four new
tables** for quantpsy, in both the Pearson and Yates rows, hitting the 3 dp
prediction to all eight printed digits every time. That is no longer a one-table
finding.

## 2. Section 4a — the five unknown sites are resolved

`probe_1` Pearson is the sharp discriminator (exact = .6760, 4dp = .6761,
3dp = .6757, 2dp = .6801). All five previously-unclassifiable sites now have a verdict.

| site | discriminating value | verdict |
|---|---|---|
| GraphPad QuickCalcs | probe_1 Pearson **0.6760** | **clean** |
| MedCalc | probe_1 N−1 **0.6799** | **clean** |
| SocSciStatistics (2x2 and rxc) | probe_1 Pearson **0.676024** | **clean** |
| Statulator | probe_1 Pearson **0.6760237497** | **clean** |
| standarddeviationcalculator.io | probe_1 Pearson **0.6761** | **affected, 4 dp** |

**GraphPad is clean.** This was the brief's most important open question, since
GraphPad displays its statistic to 3 dp exactly as biomath does. It does not share
the defect: probe_1 Pearson returns 0.6760, and 0.6761 (4dp), 0.6757 (3dp) and
0.6801 (2dp) are all excluded.

**standarddeviationcalculator.io is a new affected site**, and the first found at
4 dp. On probe_1 it prints χ² = 0.1746 and p = 0.6761, and 0.6761 is the chi-square
tail of 0.1746, not of the full-precision 0.17463638947.

One honest wrinkle, which is why the raw statistic column matters. On `probe_2` this
site printed χ² = **1.0145**, but the correct 4 dp rounding of 1.01443167 is 1.0144.
Its p there (0.3138) is the tail of *its own displayed 1.0145*, not of 1.0144. Same
pattern on `dat_07`: it displays 0.5334 where the reference statistic is 0.5333333.
So the site's own statistic is drifting slightly upward from the reference before
being displayed, and the p is then the tail of whatever it displays. The "p is the
tail of the printed statistic" description fits every value collected; the
"printed statistic is the correctly rounded true statistic" part does not. Diagnosing
that is the project's job, not mine — I have recorded both numbers on every row so it
can be done.

**Statulator is far more precise than assumed.** The project document records it as
printing p to 2 s.f. and therefore untestable. It has an Options panel with a
configurable round-off that goes to **10 decimal places**; with that turned up it
returns 0.6760237497, matching H-exact to nine decimals. It should be reclassified
as a high-precision source, not an undeterminable one.

**The two SocSciStatistics calculators are one engine.** `/tests/chisquare/` and
`/tests/chisquare2/` produce byte-for-byte identical output on all four tables run
through both — same statistic, same 6 dp p, same Cramér's V, same layout. They do not
disagree, and the project can stop treating them as two code paths. I have still
logged them as separate sources (`socscistatistics_2x2`, `socscistatistics_rxc`) as
the brief instructed, so the identity is visible in the data rather than assumed.

## 3. Two sites in the brief are gone

- **VassarStats** — `vassarstats.net/tab2x2.html` returns a **404**, and
  `vassarstats.net/` itself now serves a hosting parking page reading "Future home of
  something quite cool. If you're the site owner, log in to launch this site." The
  classic Richard Lowry 2×2 tool is offline. This matters well beyond this session:
  VassarStats is one of the three sites the rounded-statistic finding rests on, it is
  the 2 dp case, and it is now unavailable for re-verification by anyone. The values
  in the project document are the only record.
- **biomath.med.uth.gr** — unreachable throughout, at the connection level rather
  than 404 (Chrome error page on both `https://` and `http://`, root and deep link).
  Could be temporary; worth retrying.

Because both are down, **quantpsy is the only positive control exercised in this
session**. It performed perfectly, but a single affected site is carrying that role.
Re-run the probes on biomath if it comes back.

## 4. Section 6b — mid-p found, and it is doubling based

**OpenEpi** (`openepi.com`, Two by Two Table) is the mid-p source the project was
looking for. It prints five tests in one table with both one- and two-tailed p:
uncorrected chi square, Yates, Mantel-Haenszel (which is the N−1 Campbell statistic),
Fisher exact, and **Mid-P exact**.

On `dat_12_table_b`, where the conventions separate cleanly:

| test | OpenEpi 2-tail | convention |
|---|---|---|
| Fisher exact | **0.04895** | **doubling** (minlike would be 0.0350) |
| Mid-P exact | **0.02535** | **mid-p, doubling based** (minlike-based would be 0.0232) |

So OpenEpi is doubling on both, which makes it the first doubling-convention site in
the project — MedCalc, GraphPad and VassarStats are all minlike. Its mid-p two-tailed
value is exactly twice its own one-tailed value in both tables, which is the doubling
construction showing through.

**Daniel Soper's Fisher calculator** (`calculator.aspx?id=29`) is confirmed to exist
and to be a genuine 2×2 table test, as the brief's correction said. It reports the
**exact hypergeometric point probability** alongside the two-tailed p, both to 8 dp:

| table | point probability | two-tailed |
|---|---|---|
| `dat_11_table_a` | 0.02201044 | 0.05355099 |
| `dat_12_table_b` | 0.02360140 | 0.03496503 |

The 0.03496503 on Table B pins it to **minlike**. And the point probability is
precisely the quantity needed to settle mid-p by hand — it lets the project derive
the minlike-based mid-p directly from a published tool rather than from its own SciPy
reference.

**The G-test was not found.** The brief says Statskingdom "reportedly offers a G-test
as a separate tool". I searched its calculator index and its homepage link list and
found no G-test or likelihood-ratio tool; a web search turned up no Statskingdom
G-test page either. The likelihood-ratio G test therefore still has **no independent
confirmation** — this remains an open gap.

## 5. Section 6a — one correction worth flagging

**statscalculators.com applies Yates by default.** The project document lists it as
`[Inferred]` and says to treat it as uncorrected Pearson. That is wrong. On
`dat_11_table_a` it returns χ² = 3.683, p = 0.055 — the Yates fingerprint, not the
Pearson 0.0252 — and its own on-page documentation states the "Modified Formula with
Yates Continuity Correction (for 2x2 tables)". Since Table A is exactly the table
where Yates and Pearson straddle .05, anyone using this site gets "not significant"
where a Pearson site gives "significant".

Two smaller observations on it: **no R code was emitted** anywhere in its output,
contrary to the project note that this is its distinguishing feature (its export
options are Excel, Text, Markdown, Word, PDF, LaTeX and an AI Report). And its
results table prints the literal word "Significant" as a header above the row even
when the interpretation below correctly says "we fail to reject the null hypothesis".
On the precision question it is clean (probe_1 Yates = 0.9232).

## 6. Section 5 — edge-case behaviour

Every site tried accepted zero cells and perfect association without refusing. The
differences are in what they warn about and how they print a vanishing p.

| site | `dat_07` (N=8) | `dat_05` (perfect association) | zero cells |
|---|---|---|---|
| Statulator | **warns**: "the expected frequency of at least one of the cells is less than 5. Conduct the Fisher's exact test or consult a statistician", and prints the expected frequencies | `<1e-10`; odds ratio `Infinity`, 95% CI `(NaN, Infinity)` | accepted, warns "less than 1" |
| quantpsy | **warns**: "At least 20% of expected frequencies are less than 5 !!" | prints literal `0` for both p-values | accepted, warns "At least one expected frequency is less than 1 !!" |
| Statskingdom | flags expected counts, colour-codes cells, notes test may not be right | `1.537436845e-12` | accepted |
| MedCalc | **silent** | `P < 0.0001` | accepted, silent |
| SocSciStatistics | **silent** | field shows `0.000000` while prose says `p = < 0.001` | accepted, silent |
| GraphPad | **silent** on `dat_03` | `P value is less than 0.0001` | accepted |
| standarddeviationcalculator.io | **silent** | `1.5374E-12` | accepted, silent |

Two things worth the project's attention. **Statulator leaks `NaN`** into user-facing
output on `dat_05` — it prints a 95% confidence interval of `(NaN, Infinity)`
alongside an otherwise valid chi-square result. And **SocSciStatistics contradicts
itself** on `dat_05`, printing `p-value = 0.000000` in its results field while the
prose immediately below says `p = < 0.001`; a user copying the field gets a literal
zero.

Also on `dat_07`, Yates drives `|O−E| − 0.5` to exactly zero, so Statskingdom and
quantpsy both print χ² = 0 and p = 1. That is correct, and matches
`output_of_recalc.csv` (`recalc_yates` = 1), but it looks like a failure and is worth
knowing about before someone reports it as one.

One precision note: on `dat_05` Statskingdom returns `1.537436845e-12` where
`output_of_recalc.csv` has `1.5374597944280347e-12` — a relative difference of about
1.5e-5, in a site that agrees to ~10 significant figures everywhere else. Its extreme
upper tail loses precision. Not a rounded-statistic effect (it prints its statistic as
exactly 50), so it is a separate, milder issue in its tail algorithm.

## 6b. Second pass — §6a-iii and §6c sites

Ten further sites were worked through in a second pass. Two of them turned up
defects more serious than anything in the first pass.

### Two calculators that are simply wrong

**TheCalcs "Fisher's Exact Test Calculator" never computes a Fisher p-value.** The
card labelled *P-Value* returned exactly **0.0500** on every table tried —
`dat_12_table_b` (true value 0.0350), `probe_1` (true value 0.7547), and a stale
default table — and it stayed 0.0500 when the significance level was changed to 0.01,
so it is neither a computed p nor an echo of α. Its chi-square and odds-ratio cards
*are* computed correctly (6.112 / 20.000 and 0.175 / 0.764), which makes the fake
p-value harder to spot, not easier. Its "95% Confidence Interval for Odds Ratio" is
fabricated too: it is exactly `[OR × 0.3, OR × 3]` in all three cases observed —
`[6.000, 60.000]` for OR 20, `[0.900, 9.000]` for OR 3, `[0.229, 2.291]` for OR 0.764.

**SocSciStatistics' Fisher page is wrong on Table A specifically.** It returns
**0.031541** where statskingdom, MedCalc, GraphPad, Daniel Soper, OpenEpi and Omni
all return **0.05355099** — and Table A is the one table where minlike and doubling
coincide, so no convention choice explains it. At α = .05 this flips the verdict: the
site declares "statistically significant" where the correct two-sided Fisher does not.

It is not a systematic convention difference: the same page was **correct** on
`dat_12_table_b` (0.034965, minlike), `dat_07` (1.000000), `dat_09` (0.074247),
`dat_10` (0.000022) and `probe_1` (0.754699). The wrong value happens to equal the
mid-p doubling quantity for that table, which is algebraically *minlike minus the
point probability* — so the obvious guess is that an equally-probable mirror table is
being dropped by a strict `<` comparison. **I tested that and it is refuted**:
`dat_07` also has an equally probable mirror table, and there the site returned the
correct 1.000000 rather than the 0.571429 that tie-dropping would produce. So the
mechanism is still unexplained; the numbers are logged and the diagnosis is yours.
Reproduced twice, including after pressing Reset, with the site's own echoed table
checked each time.

**Sharper characterisation (13 Aug 2026).** The value is not merely "a mid-p-like
quantity" — it is **exactly {recalc}'s `fisher_midp`**, to every digit the site
prints. `output_of_recalc.csv` has `0.031540550561685185` for `dat_11_table_a`;
the site prints `0.031541`. That is the doubling-based mid-p: doubling minus the
whole point probability, which is what a mid-p becomes when a *doubled* one-tail
has half the point mass removed from each tail.

This narrows the hypothesis usefully. The site is not producing a corrupted
Fisher value; on this table it is producing a **correct value of a different
test**, one that {recalc} also implements. So the question is no longer "what
arithmetic went wrong" but "why does this page return a doubling-based mid-p on
one table and a minlike Fisher on others". Two follow-ups suggest themselves:

- Table A is symmetric in its margins (20/20 rows, 23/17 columns) and is the one
  table where minlike and doubling coincide. `dat_16_symmetric_margins` was built
  after this collection to probe exactly that region and has not yet been run on
  this site — it is the obvious next test.
- If the switch is margin-driven rather than value-driven, the boundary should be
  findable by walking a few tables between Table A and Table B.

Until that is done the mechanism stays open, but the quantity being returned is
now identified rather than guessed at.

### Fisher conventions (§6c) — now pinned down

| site | `dat_12_table_b` two-tailed | convention |
|---|---|---|
| SocSciStatistics Fisher | 0.034965 | **minlike** (but see the Table A defect above) |
| Omni Calculator Fisher | 0.034965035 | **minlike** |
| StatsUnlock | 0.035 | **minlike** |
| Daniel Soper | 0.03496503 | **minlike** |
| OpenEpi | 0.04895 | **doubling** |
| TheCalcs | 0.0500 | **none — value is not computed** |

OpenEpi remains the only doubling-convention tool found. Everything else that
computes a real Fisher p is minlike.

### New chi-square sites (§6a-iii) — all clean Pearson

| site | `dat_11_table_a` | probe_1 | verdict |
|---|---|---|---|
| GigaCalculator | 5.012788 / 0.025161 | 0.676024 | Pearson, **clean** |
| Statology | 5.012788 / 0.025161 | 0.676024 | Pearson, **clean** |
| iCalcu | 5.012787723785 / 0.0251607592 | 0.676023749765 | Pearson, **clean** |

All three are uncorrected Pearson with no Yates option, no Fisher and no
small-expected-count warning. GigaCalculator and Statology produce numerically
identical output on every table. **iCalcu is worth noting as a reference-grade
source** — it prints the statistic to 12 significant figures and p to 12 decimal
places, matching H-exact throughout, which puts it alongside statskingdom, Statulator
and SocSciStatistics as a high-precision cross-check.

### Three sites assessed and dropped, with reasons

- **appinio** — *category correction*. Not a contingency-table test at all. Its form
  takes an **Observed and an Expected frequency per group**, so the user supplies the
  expecteds and it accumulates Σ(O−E)²/E — the same category as Omni's *main*
  chi-square calculator. A 2×2 of counts cannot be entered, so no fingerprint is
  possible. The project's desk-check note implying it takes a table is wrong. It does
  load fully without signing up.
- **numiqo** — loads without a login and states "no data is sent to the cloud",
  though the nav carries Login and Pricing. But it is a *Contingency Table Maker*:
  the input is a case-level grid, one row per case, so entering the brief's tables
  would mean typing 40–50 individual records rather than four counts. Not run on that
  basis — a different input paradigm rather than a refusal.
- **statisticscalculators.com** — **confirms the project's desk check.** Now branded
  "Free Statistics Calculators, powered by 365 Data Science". None of its 52
  calculators is a chi-square test of independence or a Fisher exact test. The only
  chi-square-adjacent tool is a P-Value Calculator that converts an already-computed
  statistic into a p — a distribution lookup, not a table test. Dropped as
  anticipated.

## 7. How this was collected, so it can be repeated

- Real Chrome, driven through the Claude in Chrome extension, on the user's machine.
  A cloud container was tried first and is **not** viable: its egress allowlist blocks
  every one of these domains (`ERR_TUNNEL_CONNECTION_FAILED`).
- Values were read either from the page's rendered text or from the site's own output
  fields, then cross-checked against the observed-counts table the site echoed back,
  so a stale render could not be logged as a fresh result. Statskingdom in particular
  recomputes asynchronously and will happily show the previous table's statistic for
  several seconds; early readings that hit that window were discarded and re-run.
- Where a site exposed a precision setting it was turned to maximum and this is
  recorded in the `settings` column: Statskingdom Digits = 10, Statulator round-off
  = 10 for both p and other results. Statskingdom's simulation repeats were lowered
  from 100000 to 1000 to make recomputation fast; that affects only its Monte-Carlo
  p-value, which is not recorded here.
- Cookie consent was declined wherever asked (SocSciStatistics: Manage options →
  all consent toggles off, legitimate-interest off, Confirm choices;
  statscalculators.com: "Allow Necessary Cookies & Continue").
- No account was created, nothing was paid for, no CAPTCHA was encountered, and no
  file was downloaded.
- No page contained text addressed to the reader attempting to direct the collection.

### Entry quirks that will bite a repeat run

- **GraphPad** displays the table transposed relative to entry (groups become
  columns). Row 1 goes in the two Group 1 boxes. Chi-square and two-tailed Fisher are
  invariant under transpose so the values are unaffected, but it looks alarming.
- **OpenEpi**'s grid is a custom widget, not ordinary inputs. Each cell commits when
  you click another cell or press Return, and the top-left cell in particular
  frequently swallows the first value entered after a Clear. Check the row and column
  totals it echoes before hitting Calculate — that is the only reliable confirmation.
- **MedCalc** results could not be read via scripted text extraction (the browser
  tooling's content filter blocked it); those values were read from screenshots
  instead, which is why MedCalc has fewer rows than the other sites.

## 8. What is still open

- `biomath.med.uth.gr` — down; probes not run. The 3 dp positive control is currently
  single-sourced on quantpsy.
- `vassarstats.net` — gone. The 2 dp case can no longer be re-verified anywhere.
- Likelihood-ratio / G test — still no independent confirmation; the Statskingdom
  G-test the brief expected does not appear to exist. **Update (third pass):** a named
  lead now exists — statpages.info advertises SISA's *"Exhaustive analysis of 2-by-2
  tables"* as including a *"Likelyhood Ratio Chi-Square"* — but SISA's content pages
  render blank (§10.4), so the gap is still open.
- ~~**Two sites still not reached**: the CUHK 2×2 tool (via statpages.info) and the
  LibreTexts interactive chi-square.~~ **Both resolved in the third pass, §10.**
  CUHK is offline and unrecoverable; LibreTexts is live, clean and now fully collected.
- The SocSciStatistics Fisher defect on Table A is **reproduced but unexplained**.
  The tie-dropping hypothesis was tested and refuted. Worth running a few more
  symmetric-margin tables against it to find the boundary of the bug.
- Yates was not collected from GraphPad, MedCalc (which has no Yates) or
  standarddeviationcalculator.io on the edge-case tables — only on the probes.
- The new §6a-iii sites were fingerprinted and probed but **not** run on the
  edge-case tables (`dat_02`, `dat_03`, `dat_05`, `dat_07`), so their small-count and
  zero-cell behaviour is uncharacterised.

## 9. Summary of the precision classification

Across all three passes, 15 tools produced a chi-square p that could be tested against
the rounding hypotheses:

**Clean (p computed from the full-precision statistic):** statskingdom, Statulator,
iCalcu, **LibreTexts**, SocSciStatistics (both calculators), GraphPad QuickCalcs,
MedCalc, GigaCalculator, Statology, statscalculators, **statpages.info JavaStat**
(3 dp and 2 dp excluded; 4 dp not testable at the precision it prints).

**Affected (p is the tail of the displayed, rounded statistic):** quantpsy (3 dp,
confirmed on four new tables), standarddeviationcalculator.io (4 dp, new finding).

**Untested:** biomath (unreachable), VassarStats (site gone), CUHK (site gone).

So the defect remains real and reproducible, but it is a minority behaviour: two of
the thirteen testable tools, not a widespread pattern. The more alarming problems found
in this collection were not precision at all — they were TheCalcs returning a
constant in place of a p-value, and SocSciStatistics' Fisher page returning a
verdict-flipping wrong answer on the project's own primary reference table.

Worth adding after the third pass: the single most common failure mode across the whole
collection is not a wrong number at all, it is **the tool no longer existing**. Three of
the sites this project set out to characterise — VassarStats, biomath, CUHK — are now
unreachable, and one of them has been dead for nearly seven years while a major link hub
still points at it.

---

## 10. Third pass — CUHK, LibreTexts, and two sites found while chasing them

The two sites §8 listed as never attempted have now been resolved. Chasing them turned
up two more calculators that belong in the comparison set, one of which is the single
most informative Fisher page found so far.

### 10.1 CUHK 2×2 — the site is gone, and has been since 2019

`department.obg.cuhk.edu.hk` **fails at the TLS layer**: the certificate presented is
not valid for that hostname, so Chrome shows an error page rather than a site, on both
`https://` and `http://` and for both the directory and the deep link. This is a
different failure from VassarStats (404 + parking page) and from biomath (connection
refused) — the host answers, but not as itself.

The Internet Archive settles what happened. For
`ResearchSupport/Independent_2x2_table.ASP`:

| period | archived status |
|---|---|
| up to 2016 | 200 — tool live |
| May–Sep 2019 | 302 — redirected away |
| Nov 2019 → most recent capture (2024) | **404 throughout** |

The department itself has moved to a WordPress site at `www.obg.cuhk.edu.hk`, which
carries no statistics toolbox; a site search for "statistical tools" returns nothing.
**statpages.info still links to the dead URL.**

Crucially, the tool was a **server-side ASP page** (a "Do Ind2x2" submit button), so the
archived copy cannot be run either. Unlike a client-side JavaScript calculator, there is
no way for anyone — now or later — to obtain a value from it. It is unrecoverable, not
merely offline.

**A correction to the brief.** The brief describes the CUHK tool as "offering Fisher and
chi-square with **and** without Yates in one tool", which was the reason it was
prioritised. That description does not belong to the CUHK link. On statpages.info the
CUHK entry reads *"(Chi Square, Fisher Exact, difference in proportions, risk ratio,
odds ratio, theta, log-odds ratio, Poisson test)"*; the "with and without Yates'
correction" wording belongs to the **GraphPad QuickCalcs** entry two lines above it. The
archived 2016 CUHK page's own reference list cites only *"Chi Square — Altman p.252
(with Yate's Correction)"* and *"Fisher's Exact Probability — Altman p.233"*, so there is
no evidence it ever reported an uncorrected Pearson row at all. Nothing is lost from the
comparison set that another tool does not already cover.

### 10.2 LibreTexts — live, clean, and the highest-precision source in the project

`stats.libretexts.org` **Interactive Statistics 37: Chi-Square Test For Independence
Calculator** (Larry Green, Lake Tahoe Community College, CC BY, page last updated
3 Mar 2024). The `Bookshelves/Ancillary_Materials/…/2.37` URL redirects to a
`Learning_Objects/…/37` URL; both work.

It is a genuine contingency-table test: a 10 × 5 grid of observed counts, a Calculate
button, and two output boxes. **Uncorrected Pearson only** — no Yates option, no Fisher,
no N−1, no df field, no expected-count warning, no verdict text. Below the results it
draws the chi-square density with the critical values labelled ("X² = 6.635 at the 0.01
level", 3.841 at 0.05, 2.706 at 0.10) and the observed statistic and p marked on it.

What makes it valuable is the precision: **it prints the statistic and the p-value as
raw JavaScript doubles, 16–17 significant figures.** All eleven tables were run:

| data set | χ² printed | p printed |
|---|---|---|
| `dat_11_table_a` | 5.012787723785166 | 0.025160759200381078 |
| `dat_12_table_b` | 6.112169312169312 | 0.01342542488148979 |
| `probe_1` | 0.17463638947014926 | **0.6760237497654875** |
| `probe_2` | 1.0144316730523628 | **0.31384348317673993** |
| `dat_01` | 0.921474358974359 | 0.33708815131278824 |
| `dat_02` | 20.394736842105267 | 0.000006300283161397857 |
| `dat_03` | 3.1249999999999996 | 0.0770998717205672 |
| `dat_05` | 50 | 1.5374368445009168e-12 |
| `dat_07` | 0.5333333333333333 | 0.46520881845216466 |
| `dat_09` | 3.7037037037037033 | 0.05429182836442237 |
| `dat_10` | 19.10016977928693 | 0.00001240338527563889 |

**Verdict: clean.** `probe_1` returns 0.6760237497654875 where H-exact is 0.67602375,
H-4dp 0.67605559, H-3dp 0.67570585 and H-2dp 0.68011181 — it matches H-exact to
13 decimal places and excludes all three rounding hypotheses outright. In every table
the printed statistic is bit-for-bit the full-precision Pearson value, and the printed p
agrees with the reference tail to 10–14 significant figures.

Two things worth flagging:

- **The `dat_05` tail value is the same as Statskingdom's, and both differ from
  `output_of_recalc.csv`.** LibreTexts prints `1.5374368445009168e-12`; Statskingdom
  printed `1.537436845e-12`; recalc has `1.5374597944280347e-12`. The two web tools
  agree with each other to ten digits and differ from recalc by 1.5e-5 relative. §6
  attributed this to Statskingdom's own tail algorithm; it is now clear that **two
  independent JavaScript implementations share the same extreme-upper-tail
  approximation**, so this is a property of a common approach rather than a quirk of one
  site.

  **Resolved 13 Aug 2026 — recalc is the correct one.** Two independent checks
  agree with recalc and against the two JavaScript tools. R's `pchisq(50, 1,
  lower.tail = FALSE)` returns `1.5374597944280347e-12`, matching
  `output_of_recalc.csv` to all 17 digits. And the identity χ²(1) = z² gives the
  same tail as `2 * pnorm(-sqrt(50))` = `1.5374597944280319e-12`, agreeing to 15
  significant figures by a completely different route. So the 1.5e-5 discrepancy
  is **error in the shared JavaScript approximation, not in recalc**. It has no
  practical consequence at p ≈ 1.5e-12, but the direction of the error is now
  established rather than left open, and it is the only case in this collection
  where a tool disagrees with recalc for a reason that is not display precision.
- **It prints raw double artefacts.** `dat_03` shows χ² = `3.1249999999999996` rather
  than 3.125. That is a display choice, not an error, but a user copying it into a paper
  gets something that looks broken.

**Small-count handling: entirely silent.** No warning on N = 8, on zero cells, on
perfect association, or on expected counts below 1. It also never prints `NaN` or
`Infinity`, which puts it ahead of Statulator and statpages on that narrow point.

The companion **calculator 38, "Chi-Square Test For Homogeneity"**, was run once on Table
A as an identity check and returns output identical to every printed digit
(5.012787723785166 / 0.025160759200381078). Same engine; the project does not need to
treat them as two sources. Logged as `libretexts` and `libretexts_homogeneity` so the
identity is visible in the data. The LibreTexts calculator index lists 26 tools and
contains **no Fisher exact test**, so nothing else there is relevant.

### 10.3 statpages.info hosts its own 2×2 calculator — and it is the best Fisher page found

While confirming the CUHK link, it turned out that statpages.info — which the brief
treats purely as a link hub — **hosts a live 2×2 calculator of its own** at
`statpages.info/ctab2x2.html` ("JavaStat — 2-way Contingency Table Analysis"). It is the
natural working substitute for the dead CUHK link and was collected in full.

One page reports, from four cell counts:

- **Pearson uncorrected**, **Yates corrected**, and **Mantel-Haenszel** chi-squares with
  df and p — and for a single 2×2 the Mantel-Haenszel statistic *is* the N−1 Campbell
  statistic (Table A → 4.887, matching MedCalc's 4.8875 exactly).
- **Fisher two-tailed minlike**, labelled *"If you don't know which Fisher Exact p-value
  to use, use this one. This is the p-value produced by SAS, SPSS, R, and other
  software."*
- **Fisher two-tailed doubling**, labelled *"Two-tailed p-value calculated as described
  in Rosner's book: (2 times whichever is smallest: left-tail, right-tail, or 0.5)"*.
- Left- and right-tailed one-sided values, the **point probability** (with the explicit
  warning *"This is not really a p-value; don't use this as a significance test"*), and a
  self-check field, *"Verification of computational accuracy"*, which should read ≈ 1.0.

On `dat_12_table_b`, where the conventions separate:

| quantity | printed | reference |
|---|---|---|
| Pearson | 6.112 / 0.013 | 6.1122 / 0.01343 |
| Yates | 3.810 / 0.051 | 3.8095 / 0.05096 |
| Mantel-Haenszel (N−1) | 5.730 / 0.017 | 5.7302 / 0.01668 |
| Fisher two-tailed (recommended) | **0.035** | minlike 0.034965 |
| Fisher two-tailed (Rosner) | **0.049** | doubling 0.048951 |
| point probability | 0.024 | 0.023601 |

**This is the first tool in the project that prints both Fisher two-sided conventions on
one page and names which is which.** Everything it printed on all eight tables run
matches the independent reference at the 3 dp it displays — every chi-square, every
Fisher variant, every one-tailed value.

**Precision: clean, with a caveat about what is testable.** It prints only 3 dp, so
`probe_1` *Pearson* cannot discriminate (exact, 4 dp and 3 dp all print 0.676). The
`probe_1` **Yates** row can, and does: it printed **0.923**, where H-exact rounds to
0.923, the 3 dp hypothesis would print 0.924 and the 2 dp hypothesis 0.920. So the 3 dp
and 2 dp rounded-statistic defects are excluded; 4 dp is not testable here.

**Edge cases: accepts everything, warns about nothing.** No small-expected-count warning
on `dat_07` (N = 8), none on the zero-cell tables. On `dat_02`, `dat_03` and `dat_05` the
derived-quantities table reports an Odds Ratio of `Inf` with a **95% CI of `NaN` to
`Inf`** — the same NaN leak Statulator shows. And on the tables with a vanishing p, every
p-value field prints the literal `0.000`, so no magnitude information survives at all —
while the "Verification of computational accuracy" self-check still cheerfully reports
1.0000000, i.e. it does not detect the degenerate case.

### 10.4 SISA — the G-test lead that did not pan out

statpages.info advertises a SISA page (`quantitativeskills.com/sisa/statistics/two2hlp.htm`)
as *"Exhaustive analysis of 2-by-2 tables, with Pearson Chi-square, **Likelyhood Ratio
Chi-Square**, Yates Chi-square, Mantel Haenszel chi-square, Odds Ratio, Log Odds Ratio,
Yules-Q, Yules-Y, Phi-square, Pearson correlation, and McNemar Test"*. That likelihood-ratio
row is exactly the gap §4 leaves open.

It could not be reached. The domain resolves and serves a cookie-consent banner (declined
via "Reject all"), but every content page under `/sisa/` then renders **completely blank** —
the statistics index, the help page, and the calculator URLs alike. No calculator was
reachable, so nothing was run.

Record it as a dead lead rather than a refusal: **if SISA ever returns it is the most
promising known source for an independent likelihood-ratio G value**, which remains the
one {recalc} method with no external confirmation at all.

### 10.5 Method notes specific to this pass

- Same setup as §7: real Chrome via the Claude in Chrome extension. Values were read
  from the rendered result fields, and on statpages the echoed Observed Contingency
  Table (which prints the row, column and grand totals) was checked against the intended
  table before every reading, so a stale render could not be logged.
- LibreTexts has no precision setting and no options at all, so there was nothing to turn
  up; statpages has a Confidence Level selector, left at its 95% default, which affects
  only the confidence intervals and not any p-value recorded here.
- statpages offers a "Download result as CSV" button. **It was not used** — the brief
  forbids downloads, and every value here was read from the screen instead.
- Cookie consent was declined on SISA ("Reject all"); no other site in this pass asked.
- No account was created, nothing was paid for, no CAPTCHA was encountered, no file was
  downloaded, and no page contained text addressed to the reader attempting to direct the
  collection.
- **A note on the CUHK failure and security.** `department.obg.cuhk.edu.hk` presents a
  certificate for a different hostname. Chrome's interstitial was **not** bypassed —
  clicking through a certificate warning is not something to do in a data-collection run,
  and the Wayback record independently establishes that the tool has been 404 since 2019,
  so nothing is lost by not bypassing it.

### 10.6 New `analysis` values introduced

Two names appear in the log for the first time and will need adding to `mapping_web` in
`code/analysis.qmd`:

- `fisher_one_tailed_left` and `fisher_one_tailed_right` — statpages reports the two
  one-sided tails separately and labels them by the direction of the odds ratio, so they
  could not be folded into the existing `fisher_one_tailed`.

`fisher_point_probability` is reused from the Daniel Soper rows, and `n1_chisq` is reused
for statpages' Mantel-Haenszel row.
