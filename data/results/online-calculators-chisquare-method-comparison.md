# Online 2×2 categorical-test calculators: implementation differences and errors

*Compiled 9 July 2026. Scope: 2×2 tests of association (chi-square and its bias-corrected relatives, plus Fisher / exact alternatives) as implemented by the popular free web calculators most likely to be used in low-quality RCTs.*

> **Revised 13 August 2026** after live collection passes across 26 sources
> (`web_calculator_raw_log.csv`, 216 rows; method and caveats in
> `web_calculator_collection_notes.md`). Every claim below marked **[Inferred]** in
> the 9 July draft has now been either confirmed or corrected against live output.
> The substantive changes:
>
> - **statscalculators.com applies Yates by default**, not Pearson as previously
>   inferred — and it emits no R code (§3, §4).
> - **standarddeviationcalculator.io has the rounded-statistic defect** at 4 dp. It
>   moves from "not determinable" to affected (§4).
> - **GraphPad QuickCalcs, MedCalc, Statulator and SocSciStatistics are clean.**
>   They move from "not determinable" to confirmed-correct (§4).
> - **Statulator has a configurable round-off up to 10 dp**, so it is a
>   high-precision source, not a 2-s.f. one (§3).
> - **The two SocSciStatistics chi-square calculators are one engine**, not two
>   code paths (§3).
> - **SocSciStatistics' *Fisher* page returns a wrong, verdict-flipping value on
>   Table A** (§3) — a new and serious defect.
> - **TheCalcs' Fisher calculator never computes a p-value at all** (§3a).
> - **VassarStats is offline** and can no longer be re-verified by anyone (§3).
> - **Daniel Soper does host a real 2×2 Fisher test**, and **OpenEpi supplies mid-p**
>   on the doubling convention (§3a, §6b).
> - **appinio is not a contingency-table test**; **statisticscalculators.com has no
>   test of independence** (§3).
>
> **Added in a third pass the same day**, covering the two sites the earlier passes
> never reached (§3b):
>
> - **The CUHK 2×2 tool is gone, and has been since 2019.** It was also mis-described
>   in the collection brief — it never offered an uncorrected Pearson row (§3b).
> - **LibreTexts is live, clean, and the highest-precision source in the set** — it
>   prints χ² and p as raw 16–17-digit doubles (§3b, §4).
> - **statpages.info hosts its own 2×2 calculator**, not just links. It is the **first
>   tool here to print both Fisher two-sided conventions side by side and name them**,
>   alongside Pearson, Yates and N−1 (§3b, §4, §5).
> - **The `dat_05` extreme-tail discrepancy is not idiosyncratic to Statskingdom** —
>   LibreTexts reproduces it to ten digits, so two independent implementations share
>   the same approximation (§3b).
> - **The likelihood-ratio G test now has a named lead** (SISA), but SISA's pages
>   render blank, so the gap stands (§3b, §6b).

---

## 1. Why the same 2×2 table gives different p-values on different sites

For a 2×2 table there is no single "chi-square test". Sites differ along at least six implementation axes, each of which can change the p-value and, near α = 0.05, flip the significance verdict:

1. **Continuity correction on the chi-square.** None (Pearson), Yates (subtract 0.5 from |O−E|), or something stronger (e.g. the "Edwards" 1.0 subtraction used by one site). Yates is markedly more conservative.
2. **The N−1 (Campbell) adjustment.** Pearson χ² multiplied by (N−1)/N. A third answer, sitting *between* Pearson and Yates. Recommended by Campbell (2007) and Richardson (2011); used by MedCalc.
3. **Chi-square vs likelihood-ratio (G).** A few tools offer the G-test (2·Σ O·ln(O/E)) instead of / alongside Pearson.
4. **Fisher exact two-sided definition.** "minlike" (sum of all tables with probability ≤ observed; R's default), "doubling" (2 × smaller one-tailed tail), or **mid-p** (subtract half the point probability). These disagree, sometimes a lot.
5. **Exact vs asymptotic, and small-count handling.** Whether the tool switches to (or warns about) Fisher when expected counts are small, or silently returns an unreliable chi-square.
6. **The p-value tail algorithm and rounding.** Different incomplete-gamma / factorial implementations and decimal truncation produce small last-digit differences (usually negligible, occasionally not).

### Reference tables used throughout this document

Computed independently in Python/SciPy (ground truth), then used to fingerprint each site.

**Table A — `[[15, 5], [8, 12]]`, N = 40** (chosen because Pearson and Yates land on opposite sides of 0.05):

| Method | statistic | p-value | verdict at α=.05 |
|---|---|---|---|
| Pearson χ² (no correction) | 5.0128 | **0.02516** | significant |
| Yates-corrected χ² | 3.6829 | **0.05497** | **not** significant |
| N−1 (Campbell) χ² | 4.8875 | 0.02705 | significant |
| Likelihood-ratio G | 5.1345 | 0.02345 | significant |
| "Edwards" χ² (subtract 1.0) | ≈2.558 | ≈0.1097 | not significant |
| Fisher exact, two-sided (minlike) | — | 0.05355 | not significant |
| Fisher exact, two-sided (doubling) | — | 0.05355 | not significant |
| Fisher mid-p | — | 0.04255 | significant |

**Table B — `[[8, 2], [1, 5]]`, N = 16** (chosen because the three Fisher two-sided conventions diverge):

| Method | statistic | p-value |
|---|---|---|
| Pearson χ² | 6.1122 | 0.01343 |
| Yates χ² | 3.8095 | 0.05096 |
| N−1 χ² | 5.7302 | 0.01668 |
| Likelihood-ratio G | 6.5153 | 0.01070 |
| Fisher two-sided **minlike** | — | **0.03497** |
| Fisher two-sided **doubling** | — | **0.04895** |
| Fisher **mid-p** | — | **0.02316** |

The single most consequential fact: on Table A, **Pearson says p = 0.025 (significant) and Yates says p = 0.055 (not)**. A study that "ran a chi-square" and reported significance may or may not reproduce depending purely on which website was used.

---

## 2. Evidence grades

Each site's entry is labelled by how the method was established:

- **[Code]** — read from the site's own client-side JavaScript.
- **[Output]** — confirmed by entering Table A/B into the live tool and reading the returned numbers.
- **[Docs]** — stated in the site's own documentation/manual (quoted).
- **[Inferred]** — from the tool's labelling and established behaviour; **not** independently re-run here. Treat as a hypothesis to verify with §5.

A dedicated live-verification pass (9 July 2026) upgraded several entries from documentation to output-confirmed; see §7 for the raw log. Sites still resting on docs/inference are flagged as such and are the honest gaps.

A caveat that matters for reproducibility work: several of these sites have been rebuilt recently (see SocSciStatistics), so *the method a paper used years ago may not be the method the same URL uses today.*

---

## 3. Per-site findings (popular subset)

### MedCalc — `medcalc.org` [Docs + Output — fully verified]
- **2×2 chi-square ("Two-way Chi-squared")**: uses the **N−1 chi-square** — Pearson χ² multiplied by (N−1)/N. The manual states plainly: *"The use of Yates' continuity correction is no longer recommended."* Also reports the contingency coefficient.
  - **Live-verified: Table A → χ² = 4.8875, df = 1, P = 0.0271; Table B → χ² = 5.7302, df = 1, P = 0.0167.** Both match the N−1 reference exactly (and are *not* the Pearson or Yates values).
- **"Comparison of two proportions"**: same **N−1 chi-square** (Campbell 2007; Richardson 2011), plus the difference in proportions with a 95% CI by the Newcombe/Altman method; recommends Fisher when total N < 20.
  - **Live-verified: 75% (n=20) vs 40% (n=20) → difference 35%, 95% CI 4.4423% to 57.7845%, χ² = 4.887, df = 1, P = 0.0271.** Identical N−1 result to the table route.
- **Fisher's exact** (`/calc/fisher.php`): **two-sided, minlike convention.** Live-verified: Table A → 0.05355099; **Table B → 0.03496503** (the minlike value 0.0350, not the doubling value 0.0490 — so the convention is pinned down).
- *Assessment*: statistically the most defensible of the mainstream tools for 2×2. The one trap is that its N−1 number won't match "textbook" Pearson or Yates calculators to the last decimals, which naive users may misread as an error.

### SocSciStatistics — `socscistatistics.com` [Output]
- Both the 2×2 page (`/tests/chisquare/`) and the R×C page (`/tests/chisquare2/`) now resolve to a **rebuilt React calculator** that returns **uncorrected Pearson χ²** plus Cramér's V.
- **Table A returned χ² = 5.0128, p = 0.025161, Cramér's V = 0.3540** — i.e. no Yates correction.
- **Reproducibility flag**: older versions of SocSciStatistics' 2×2 tool were widely cited as applying **Yates' correction** (and reporting it prominently). Papers that used it for its Yates value will **not reproduce** on the current site, which now gives the more liberal Pearson p. Verify the vintage before trusting a citation to "socscistatistics".
- **Correction (13 Aug 2026): the two pages are one engine, not two code paths.** Run side by side on `probe_1`, `probe_2`, `dat_07` and Table A, `/tests/chisquare/calculator/` and `/tests/chisquare2/calculator/` return byte-for-byte identical output — same statistic, same 6 dp p, same Cramér's V, same layout. They cannot disagree. (Logged separately as `socscistatistics_2x2` and `socscistatistics_rxc` so the identity is visible in the data.)
- **Precision: clean.** `probe_1` → 0.676024, `probe_2` → 0.313843, both the full-precision values. Rules out 4 dp, 3 dp and 2 dp rounding.
- **Small-count handling: silent.** No warning on `dat_07` (N = 8) or on zero cells. On `dat_05` it contradicts itself — the results field prints `p-value = 0.000000` while the prose immediately below says `p = < 0.001`; a user copying the field gets a literal zero.
- Separate **Fisher exact** page (`/tests/fisher/calculator/`) — **and it has a serious defect.**
  - **Table A → 0.031541**, where MedCalc, GraphPad, Statskingdom, Daniel Soper, OpenEpi and Omni all return **0.05355099**. Table A is the one table where minlike and doubling coincide, so *no convention choice explains this*. At α = .05 it flips the verdict: the site reports "statistically significant" where the correct two-sided Fisher does not.
  - It is **not** systematic: the same page is correct on Table B (0.034965, minlike), `dat_07` (1.000000), `dat_09` (0.074247), `dat_10` (0.000022) and `probe_1` (0.754699).
  - The wrong value equals *minlike minus the point probability* for that table. The obvious explanation — an equally probable mirror table dropped by a strict `<` comparison — **was tested and refuted**: `dat_07` has the same structure and returned the correct 1.000000, not the 0.571429 tie-dropping predicts. Mechanism still unknown. Reproduced twice including after Reset.

### biomath.med.uth.gr (Chi-square test of independence) [Code + Output]
- Client-side JS. Its own code comment defines the continuity parameter: **`0 = no correction, 0.5 = Yates, 1 = Edwards`**. It reports three rows: **Pearson χ², Yates χ² (|O−E|−0.5), and "Edwards' χ²" (|O−E|−1.0)** with a p-value for each.
- **Live-verified on Table A**: Pearson χ² = 5.013, p = 0.02515767; Yates χ² = 3.683, p = 0.05496986; **Edwards χ² = 2.558, p = 0.10973733**. These match the independent SciPy values exactly and confirm that "Edwards" subtracts a full 1.0.
- The **Edwards** variant is *more conservative than Yates* and is rarely appropriate; here it turns the same data into p ≈ 0.11 — a third, much larger p-value. A user who reads the wrong output row lands far from any standard result.
- **No Fisher exact.** Chi-square only.
- Does implement small-count **assumption warnings**: flags if any expected frequency < 1, or if > 20% of cells have expected < 5.

### Statulator — `statulator.com` [Docs + Output]
- 2×2 only. Under Options the user **chooses** between **Pearson's chi-squared** and **Pearson's chi-squared with Yates' continuity correction** — so the *same tool* yields different answers depending on a radio button many users won't notice.
- **Live-verified on Table A**: default (**Pearson**) → p = 0.025; switching to the **Yates** option → p = 0.055. The default is Pearson (uncorrected).
- Also reports **odds ratio / relative risk with CIs** and generates interpretation text.
- **Correction (13 Aug 2026): the configurable rounding goes to 10 decimal places**, under Options → Round-off ("P values to" and "all other results to"; defaults 3 and 2). This makes Statulator a *high-precision* source, not the 2-s.f. tool assumed in §4 of the July draft.
- **Precision: clean.** With round-off at 10: `probe_1` Pearson → χ² 0.1746363895, **p = 0.6760237497**; `probe_1` Yates → **0.9231732282**; `probe_2` Pearson → **0.3138434830**; `probe_2` Yates → **0.4815936322**. All match the full-precision reference to nine decimals.
- **Small-count handling: warns, and well.** On `dat_07` it prints *"The chi-square test results may not be valid because the expected frequency of at least one of the cells is less than 5. Conduct the Fisher's exact test or consult a statistician"* and displays the expected frequencies; on `dat_03` the same warning with "less than 1".
- **One bug worth knowing**: on `dat_05` (perfect association) it prints `P-value: <1e-10` alongside an odds ratio of `Infinity` and a **95% CI of `(NaN, Infinity)`** — NaN leaks into user-facing output.

### standarddeviationcalculator.io (Chi-Square Calculator) [Output — fully verified]
- General r×c **Pearson only**: E = (row total × col total) / grand total, df = (r−1)(c−1).
- **Live-verified on Table A**: it prints the step-by-step solution — expected frequencies 11.5 / 8.5 / 11.5 / 8.5, per-cell chi-square points 1.065 / 1.441 / 1.065 / 1.441, **Chi-square = 5.0128, p-value 0.0252, "Significant at p < 0.05."** Plain uncorrected Pearson, matching the reference exactly.
- **No continuity correction, no Fisher, no small-expected-count warning.** For a 2×2 it returns the liberal Pearson p with no caveat — a poor fit for small-sample RCT tables but presented (with an authoritative step-by-step and PDF download) as definitive.
- **Correction (13 Aug 2026): this site HAS the rounded-statistic defect, at 4 dp.** It was listed as "not determinable" in the July draft. On **`probe_1` it prints χ² = 0.1746 and p = 0.6761** — and 0.6761 is the chi-square tail of 0.1746, not of the full-precision 0.17463638947 (which gives 0.6760). This is the fourth affected site and the first found at 4 dp.
- **A second, separate oddity: its displayed statistic is not always the correct rounding of the true one.** On `probe_2` it prints χ² = **1.0145** where the reference is 1.01443167 (correct 4 dp rounding: 1.0144); on `dat_07` it prints **0.5334** where the reference is 0.5333333. Its p is reliably the tail of *whatever it displays* — so "p computed from the displayed statistic" holds throughout, but "the displayed statistic is the correctly rounded true statistic" does not. The upward drift is undiagnosed.
- On `dat_05` it prints p in scientific notation, `1.5374E-12`.

### GraphPad QuickCalcs — `graphpad.com/quickcalcs/contingency1` [Docs + Output — fully verified]
- The test selector defaults to **Fisher's exact test** (radio pre-checked), with two alternates: **"Chi-square"** (no correction) and **"Chi-square with Yates' correction."** The tails selector defaults to **"Two-tailed (recommended)."** So a user who just types counts and hits Calculate gets **Fisher two-sided** — *not* a chi-square at all.
- **Live-verified on Table A** (all three tests): Fisher two-tailed P = **0.0536**; Chi-square without Yates χ² = 5.013, P = **0.0252**; Chi-square with Yates χ² = 3.683, P = **0.0550**. All match the reference exactly.
- **Fisher convention pinned to minlike**: Table B → two-tailed P = **0.0350** (the minlike value, not the doubling value 0.0490).
- Note the wording GraphPad attaches: Fisher P = 0.0536 is reported as *"not quite statistically significant,"* while the same data under Chi-square-without-Yates (P = 0.0252) is *"statistically significant."* Same table, same site, opposite verdicts depending on the radio button.
- **Resolved (13 Aug 2026): GraphPad is CLEAN — it does not share the biomath defect.** This was the most important open question in the July draft, since GraphPad displays χ² to 3 dp exactly as biomath does but reports P to 4, so no previously collected value could distinguish the two. On **`probe_1` Pearson it returns 0.6760**, the full-precision value, excluding 4 dp (0.6761), 3 dp (0.6757) and 2 dp (0.6801). Confirmed on `probe_2` Pearson (0.3138) and both Yates rows (0.9232, 0.4816).
- Entry quirk: the results page **displays the table transposed** relative to entry (groups become columns). Chi-square and two-tailed Fisher are invariant under transpose so the values are unaffected, but it alarms people.
- Small-count handling is **less protective than assumed**: on `dat_03` (zero cell, row N = 2) it returned χ² = 3.125, P = 0.0771 with **no** expected-count warning, and on `dat_05` it prints `The two-tailed P value is less than 0.0001`.
- Aside worth noting for a validation project: GraphPad's own knowledge base openly documents historical **bugs** in Prism (e.g. a hazard-ratio CI bug in Prism 6, fixed in 7.0). Reputable ≠ infallible.

### VassarStats — `vassarstats.net/tab2x2.html` [Output — fully verified] — ⚠️ **SITE OFFLINE as of 13 Aug 2026**

> **`vassarstats.net/tab2x2.html` now returns a 404, and `vassarstats.net/` itself
> serves a hosting parking page: "Future home of something quite cool. If you're the
> site owner, log in to launch this site."** The classic Richard Lowry 2×2 tool is
> gone. This matters beyond convenience: VassarStats is one of the three sites the
> rounded-statistic finding rests on, it is the **only 2 dp case**, and it can no
> longer be re-verified by anyone. The values below are now the sole record, and they
> come from user-supplied screenshots rather than a re-runnable source. Any paper
> citing a VassarStats 2×2 result is now uncheckable at source.

- The classic Richard Lowry 2×2 tool. It displays, side by side, **Phi**, **Yates χ²** and **Pearson χ²** with a p-value under each, then a separate **Fisher exact** block giving both one- and two-tailed P. It also prints the expected cell frequencies.
- **Live-verified on Table A**: Phi = −0.35; Yates χ² = 3.68, P = 0.055069; Pearson χ² = 5.01, P = 0.025201; Fisher **one-tailed** P = 0.02677549629718621, **two-tailed** P = 0.05355099259437241. All match the reference; the two-tailed Fisher is the **minlike** value.
- Note it lists **Yates first, Pearson second**, and its on-page note says *"Chi-square is calculated only if all expected cell frequencies are ≥ 5. The Yates value is corrected for continuity; the Pearson value is not. Both probability estimates are non-directional."* So it foregrounds the conservative (Yates) value and gates the chi-square on the expected-count rule — more careful than most, but a user reading the left-most column takes away the Yates p (0.055) rather than Pearson (0.025).

### quantpsy.org (Preacher interactive chi-square) [Output]
- Goodness-of-fit and independence (2×2 up to larger). **Live-verified on Table A**: it reports **both** an uncorrected Pearson result (χ² = 5.013, p = 0.02515767) **and** a Yates-corrected result (χ² = 3.683, p = 0.05496986) side by side. (Correction to an earlier assumption: it does *not* force Yates — it shows both.) The page cautions that the Yates value should be used only for 1-df tables.
- **Strengthened 13 Aug 2026: the 3 dp rounded-statistic defect now rests on five tables, not one.** quantpsy hit the 3 dp prediction to all eight printed digits on `probe_1` (Pearson 0.67570585, Yates 0.92441941), `probe_2` (0.31394647, 0.48170536), `dat_01` (0.33721254, 0.66125722), `dat_09` (0.05428219, 0.10440052) and `dat_07` (0.46534832) — tables it had never been run on, with predictions fixed in advance. This is now the best-evidenced instance of the defect, and with biomath unreachable it is currently the **only** live positive control.
- Its status field carries the warnings, verbatim: *"At least 20% of expected frequencies are less than 5 !!"* and *"At least one expected frequency is less than 1 !!"*. On `dat_05` it prints a literal `0` for both p-values.

### Omni Calculator — `omnicalculator.com/statistics` [Output/structure]
- **Inspected live.** Its main **"Chi-Square Calculator"** is not a contingency-table test at all: it takes **Observed** and **Expected** values you supply and accumulates χ² = Σ(O−E)²/E. It does **not** compute expected counts for you and applies **no** continuity correction. Whatever expecteds (and hence whatever implicit method) you feed it drive the answer — a category-of-tool that is easy to misuse.
- Omni ships **separate** purpose-built calculators for the Yates-corrected chi-square and for Fisher's exact test. Which page a user lands on determines the answer — there is no single "Omni result."

### Statskingdom — `statskingdom.com/310GoodnessChi.html` [Output — fully verified]
- One page, three modes via a **"Test:" dropdown** — *Goodness of fit / Independence (Association) / McNemar*. For a 2×2 you must pick **Independence**, which switches the input from an Observed/Expected list to a **contingency grid** (observed counts only). It exposes an explicit **Continuity correction** toggle (default **off**).
- **Live-verified on Table A**: correction **off** → χ² = 5.012787723785166, df = 1, p = 0.0251607592, phi = Cramér's V = 0.354005 (**Pearson**); correction **on** → χ² = 3.6828644501278776, df = 1, p = 0.05497432872, phi = 0.303433 (**Yates**). Both match the reference to many decimals, and the tool flips its verdict (H₀ rejected → accepted) across the toggle.
- Nicely, it labels its own output **"(validation)"** and cross-checks the result. It also offers **Fisher** and a **G-test** as separate tools. More statistically literate than most, but the burden of choosing test *and* correction is on the user — and the default landing mode (goodness-of-fit) is the wrong one for a 2×2, a real foot-gun.

### Others in your list — **all [Inferred] entries below were resolved 13 Aug 2026**

- **statscalculators.com** [Output] — **two corrections.** (1) It applies **Yates' continuity correction by default** for a 2×2, *not* uncorrected Pearson: Table A → χ² = 3.683, p = 0.055, and its own on-page documentation states the "Modified Formula with Yates Continuity Correction (for 2x2 tables)". Since Table A is exactly where Yates and Pearson straddle .05, users of this site get "not significant" where a Pearson site gives "significant". (2) **It emits no R code** — the feature that made it "the most auditable of the set" in the July draft was not present anywhere in its output; its exports are Excel, Text, Markdown, Word, PDF, LaTeX and an AI Report. Precision: **clean** (`probe_1` Yates → 0.9232). UI oddity: its results table prints the word "Significant" as a header even when the interpretation below says the null is not rejected.
- **appinio.com** [Output] — **category error, like Daniel Soper's chi-square entry.** It is **not a contingency-table test**. Its form takes an **Observed and an Expected frequency per group**, so the user supplies the expecteds and it accumulates Σ(O−E)²/E — the same class of tool as Omni's *main* Chi-Square Calculator. A 2×2 of counts cannot be entered, so it has no fingerprint and cannot be compared. Loads fully without signing up.
- **statisticscalculators.com** [Output] — **no chi-square test of independence exists.** Now branded "Free Statistics Calculators, powered by 365 Data Science"; none of its 52 calculators is a test of independence or a Fisher exact test. Its only chi-square-adjacent tool is a P-Value Calculator that converts an already-computed statistic into a p — a distribution lookup. **Drop from the comparison set.**
- **numiqo.com** [Structure] — loads without a login and states "no data is sent to the cloud", though the nav carries Login and Pricing. But it is a *Contingency Table Maker*: input is a **case-level grid, one row per case**, so entering a 2×2 means typing 40–50 individual records rather than four counts. Not a summary-count calculator; a different input paradigm rather than a refusal.
- **statpages.info** — link hub, not a calculator, as the brief noted. Not re-checked.

### 3a. Sites added to the comparison set on 13 Aug 2026

- **OpenEpi** — `openepi.com`, Two by Two Table [Output]. The most informative single page found. Prints **five tests at once** with one- and two-tailed p: uncorrected chi square, Yates, **Mantel-Haenszel (= the N−1 Campbell statistic)**, Fisher exact, and **Mid-P exact**. Table A → 5.013/0.02516, 3.683/0.05498, 4.887/0.02705, Fisher 0.05355, Mid-P 0.03154. Table B → 6.112/0.01343, 3.81/0.05096, 5.73/0.01668, **Fisher 0.04895**, **Mid-P 0.02535**. **This is the project's first doubling-convention tool** (0.04895, not the minlike 0.0350) and its **first mid-p source**, also doubling-based. Warns explicitly: *"At least one expected value … is < 5. Fisher or Mid-P exact tests are recommended rather than chi square."*
- **Daniel Soper Fisher** — `danielsoper.com/statcalc/calculator.aspx?id=29` [Output]. **Confirms the correction in the brief**: Soper hosts a genuine 2×2 table test, not only a distribution lookup. Free, no login, takes a/b/c/d. Reports the **exact hypergeometric point probability** alongside the two-tailed p, both to 8 dp: Table A → 0.02201044 / 0.05355099; Table B → 0.02360140 / **0.03496503** (⇒ **minlike**). The point probability is exactly what is needed to derive mid-p by hand from a published tool.
- **GigaCalculator**, **Statology**, **iCalcu** [Output]. All three are **uncorrected Pearson, clean**, with no Yates option, no Fisher and no small-count warning. Table A → 0.025161 on all three. GigaCalculator and Statology give numerically identical output throughout. **iCalcu is reference-grade**: it prints the statistic to 12 significant figures and p to 12 decimal places (Table A → 5.012787723785 / 0.0251607592), matching the full-precision reference exactly — a useful cross-check alongside Statskingdom and Statulator.
- **StatsUnlock** — `statsunlock.com/fishers-exact-test-calculator/` [Output]. Free, no signup. Table B → **0.035** ⇒ **minlike**. p printed to only 3 dp.
- **Omni Calculator (Fisher page)** — `omnicalculator.com/statistics/fishers-exact-test` [Output]. Table A → **0.05355099**, Table B → **0.034965035** ⇒ **minlike**. Its agreement with five other tools on Table A is what establishes that the SocSciStatistics Fisher value there is *wrong* rather than a convention difference.
- **TheCalcs** — `thecalcs.com/.../fishers-exact-test-calculator` [Output]. ⚠️ **This calculator never computes a Fisher p-value.** The card labelled *P-Value* returned exactly **0.0500** on every table tried — Table B (true 0.0350), `probe_1` (true 0.7547) and a stale default table — and **stayed 0.0500 when the significance level was changed to 0.01**, so it is neither a computed p nor an echo of α. Its chi-square and odds-ratio cards *are* correct (6.112/20.000 and 0.175/0.764), which makes the constant harder to notice. Its **"95% Confidence Interval for Odds Ratio" is also fabricated**: exactly `[OR × 0.3, OR × 3]` in all three observed cases — `[6.000, 60.000]` for OR 20, `[0.900, 9.000]` for OR 3, `[0.229, 2.291]` for OR 0.764. **Do not use; flag any result citing it.**

### 3b. Sites added or resolved in the third pass, 13 Aug 2026

These are the two sites the earlier passes never reached, plus two more found while
chasing them.

#### CUHK 2×2 — `department.obg.cuhk.edu.hk/ResearchSupport/Independent_2x2_table.ASP` ⚠️ **GONE SINCE 2019 — UNRECOVERABLE**

> The host **fails at the TLS layer** — the certificate presented is not valid for that
> hostname — so Chrome shows an error page on `https://` and `http://`, root and deep
> link alike. The Internet Archive shows the tool URL returning **302 from May–Sep 2019
> and 404 continuously from Nov 2019 to the most recent capture in 2024**; the last
> successful capture is 2016. The department has moved to a WordPress site at
> `www.obg.cuhk.edu.hk` with no statistics toolbox. **statpages.info still links to the
> dead URL.**
>
> This is worse than VassarStats for reproducibility purposes: the tool was a
> **server-side ASP page**, so the archived copy cannot be run either. There is no way
> for anyone, now or in future, to recover a value from it.

- **Correction to the collection brief.** The brief describes CUHK as "offering Fisher
  and chi-square with **and** without Yates in one tool", which is why it was
  prioritised. That description belongs to the **GraphPad QuickCalcs** entry on
  statpages.info, two lines above. The CUHK entry there reads *"(Chi Square, Fisher
  Exact, difference in proportions, risk ratio, odds ratio, theta, log-odds ratio,
  Poisson test)"*, and the archived 2016 page's own reference list cites only *"Chi
  Square — Altman p.252 (with Yate's Correction)"* and *"Fisher's Exact Probability —
  Altman p.233"*. **There is no evidence it ever reported an uncorrected Pearson row.**
  Nothing is lost from the comparison set that another tool does not already cover.

#### LibreTexts — `stats.libretexts.org` Interactive Statistics 37 [Output — fully verified]

- Larry Green, Lake Tahoe Community College; CC BY; page last updated 3 Mar 2024. A
  genuine table test: a 10 × 5 grid of observed counts, a Calculate button, two output
  boxes, and a plot of the chi-square density with the .01/.05/.10 critical values
  labelled. The `Bookshelves/…/2.37` URL redirects to a `Learning_Objects/…/37` URL.
- **Uncorrected Pearson only.** No Yates, no Fisher, no N−1, no df field, no
  expected-count warning, no verdict text. The LibreTexts calculator index lists 26
  tools and contains **no Fisher exact test**.
- **Reference-grade precision — the best in this document.** It prints the statistic and
  p as raw JavaScript doubles at 16–17 significant figures. Table A → χ² =
  **5.012787723785166**, p = **0.025160759200381078**. In every one of the eleven tables
  run, the printed statistic is bit-for-bit the full-precision Pearson value and p
  agrees with the reference tail to 10–14 significant figures.
- **Precision: clean.** `probe_1` → **0.6760237497654875**, matching H-exact to 13
  decimal places and excluding 4 dp (0.67605559), 3 dp (0.67570585) and 2 dp
  (0.68011181) outright. Confirmed on `probe_2` (0.31384348317673993).
- **A useful cross-check on the extreme tail.** On `dat_05` it prints
  `1.5374368445009168e-12`, which agrees with **Statskingdom's `1.537436845e-12` to ten
  digits** and differs from `output_of_recalc.csv`'s `1.5374597944280347e-12` by 1.5e-5
  relative. §6 previously read this as a quirk of Statskingdom's tail algorithm; two
  independent JavaScript implementations producing the same value means it is instead a
  property of a **common approach to the far upper tail**. No practical consequence at
  p ≈ 1e-12, but a cleaner diagnosis.
- **Small-count handling: entirely silent** — nothing on N = 8, zero cells, perfect
  association, or expected counts below 1. It does at least never print `NaN` or
  `Infinity`, unlike Statulator and statpages.
- Cosmetic wart: it prints raw double artefacts, e.g. χ² = `3.1249999999999996` on
  `dat_03` rather than 3.125.
- The companion **calculator 38, "Chi-Square Test For Homogeneity"**, returns output
  identical to every printed digit on Table A. Same engine; logged separately
  (`libretexts`, `libretexts_homogeneity`) only so the identity is visible in the data.

#### statpages.info JavaStat — `statpages.info/ctab2x2.html` [Output — fully verified]

- **statpages.info is not only a link hub** — it hosts a live 2×2 calculator of its own,
  which the July draft missed. It is the natural working substitute for the dead CUHK
  link, and it is the single most informative Fisher page in this document.
- One page, four cell counts, reports: **Pearson uncorrected**, **Yates corrected** and
  **Mantel-Haenszel** chi-squares with df and p — and for a single 2×2 the
  Mantel-Haenszel statistic **is** the N−1 Campbell statistic (Table A → 4.887, matching
  MedCalc exactly). Then a Fisher block giving **minlike**, **doubling**, both one-sided
  tails, the **point probability**, and a self-check field.
- **It is the first tool here to print both Fisher two-sided conventions and name
  them.** The minlike row is labelled *"If you don't know which Fisher Exact p-value to
  use, use this one. This is the p-value produced by SAS, SPSS, R, and other software"*;
  the doubling row is labelled *"Two-tailed p-value calculated as described in Rosner's
  book: (2 times whichever is smallest: left-tail, right-tail, or 0.5)"*. On Table B:
  **0.035 (minlike) and 0.049 (doubling) side by side**. The point probability carries
  the warning *"This is not really a p-value; don't use this as a significance test."*
- **Table A** → Pearson 5.013/0.025, Yates 3.683/0.055, Mantel-Haenszel 4.887/0.027,
  Fisher 0.054 (both conventions coincide here), point probability 0.022. **Table B** →
  6.112/0.013, 3.810/0.051, 5.730/0.017, Fisher 0.035 / 0.049, point 0.024. Every value
  on all eight tables run matches the reference at the 3 dp it prints.
- **Precision: clean, within what 3 dp can test.** `probe_1` *Pearson* cannot
  discriminate (exact, 4 dp and 3 dp all print 0.676), but the *Yates* row can: it
  printed **0.923**, where H-exact rounds to 0.923, the 3 dp hypothesis prints 0.924 and
  the 2 dp hypothesis 0.920. **3 dp and 2 dp are excluded; 4 dp is not testable here.**
- **Edge cases: accepts everything, warns about nothing.** No small-expected-count
  warning on `dat_07` (N = 8) or on zero cells. On `dat_02`, `dat_03` and `dat_05` it
  reports Odds Ratio `Inf` with a **95% CI of `NaN` to `Inf`** — the same NaN leak
  Statulator shows. Where p vanishes, every p field prints the literal **`0.000`**, so
  no magnitude survives — while its own *"Verification of computational accuracy"*
  self-check still reports 1.0000000, i.e. it does not flag the degenerate case.

#### SISA — `quantitativeskills.com/sisa/` [Assessed — unreachable content]

- Pursued because statpages.info advertises a SISA page as *"Exhaustive analysis of
  2-by-2 tables, with Pearson Chi-square, **Likelyhood Ratio Chi-Square**, Yates
  Chi-square, Mantel Haenszel chi-square, …"* — that likelihood-ratio row is exactly the
  gap in §6b.
- The domain resolves and serves a cookie banner (declined), but **every content page
  under `/sisa/` then renders completely blank**, including the statistics index and the
  calculator URLs. Nothing could be run. **Record as a dead lead, not a refusal** — if
  SISA returns it is the most promising known source for an independent G value.

---

## 4. Cross-site discrepancy summary

| Site | Default for a 2×2 | Correction available? | Fisher? | Small-N warning? | Verified Table A p | χ² p from **rounded** statistic? | Evidence |
|---|---|---|---|---|---|---|---|
| MedCalc (chi-square & proportions) | **N−1 (Campbell)** | N−1 only; Yates deprecated | Yes — minlike two-sided | **No** — silent on N=8 and on zero cells | **0.0271** (both routes) | **No** — `probe_1` N−1 → 0.6799, the exact value | Docs + Output |
| SocSciStatistics (current; both pages = one engine) | **Pearson (no Yates)** | No | Separate page — **defective on Table A** | **No** — silent; contradicts itself on `dat_05` | **0.025161** | **No** — `probe_1` → 0.676024, the exact value | Output |
| biomath.med.uth.gr | Pearson + Yates + **Edwards** (all shown) | 0 / 0.5 / 1.0 | No | Yes (exp<1, >20% exp<5) | **0.02516 / 0.05497 / 0.10974** | **Yes** — χ² to **3 dp**; error **1.2e−4** (Pearson), **8.1e−5** (Yates) on Table A | Code + Output |
| Statulator | **Pearson** default; Yates optional | Yes (radio) | No (OR/RR instead) | **Yes** — explicit, quotes exp<5 and exp<1, suggests Fisher | **0.025** (Pearson) / **0.055** (Yates) | **No** — round-off is configurable to **10 dp**; `probe_1` → 0.6760237497 | Docs + Output |
| standarddeviationcalculator.io | **Pearson (no Yates)** | No | No | **No** | **0.0252** (χ² 5.0128) | **YES — 4 dp.** `probe_1` → χ² 0.1746, **p 0.6761** = tail of 0.1746, not of 0.17463639 (0.6760) | Output |
| GraphPad QuickCalcs | **Fisher two-tailed** default; chi-sq ±Yates optional | Yes | **Yes — default** (minlike) | **Not always** — none shown on `dat_03` | **0.0536 Fisher / 0.0252 / 0.0550** | **No** — `probe_1` Pearson → 0.6760, the exact value | Docs + Output |
| VassarStats ⚠️ **OFFLINE** | **both** Yates (shown first) & Pearson | Both shown | Yes (1- & 2-tailed, minlike) | Yes (χ² gated on exp ≥ 5) | **0.055069 (Yates) & 0.025201 (Pearson)** | **Yes** — χ² to only **2 dp**; error **1.6e−3** (Pearson), **1.7e−3** (Yates) on Table A. Its Fisher P is unaffected | Output — **no longer re-verifiable, site gone** |
| quantpsy | **both** Pearson & Yates shown | Both reported | No | 1-df only caution | **0.02516 & 0.05497** | **Yes** — identical values to biomath; error **1.2e−4 / 8.1e−5** | Output |
| Omni Calculator | main tool = manual Σ(O−E)²/E; separate Yates/Fisher tools | Yes (separate tools) | Yes (separate) | per-tool | user-supplied expecteds | n/a — user supplies the expecteds | Output/structure |
| Statskingdom | **Pearson** default; Yates via continuity toggle | Yes (toggle) | Yes (same page, minlike) | Yes | **0.025161 (off) / 0.054974 (on)** | **No** — χ² printed to 16 s.f., p is the exact tail to ~1e−11 | Output |
| **statscalculators.com** | **Yates** (corrected 13 Aug) | Not exposed | No | interpretation text | **0.055** (χ² 3.683) | **No** — `probe_1` Yates → 0.9232 | Output |
| **OpenEpi** | prints Pearson, Yates, **N−1**, Fisher **and Mid-P** together | All shown | **Yes — doubling** | Yes, explicit | **0.02516 / 0.05498 / 0.02705 / 0.05355 / 0.03154** | Not determinable — 4 s.f. | Output |
| **GigaCalculator** / **Statology** | **Pearson (no Yates)** | No | No | **No** | **0.025161** (both, identical) | **No** — `probe_1` → 0.676024 | Output |
| **iCalcu** | **Pearson (no Yates)** | No | No | **No** | **0.0251607592** | **No** — 12 dp; `probe_1` → 0.676023749765 | Output |
| **Daniel Soper (Fisher)** | Fisher only | n/a | **Yes — minlike**, plus the **point probability** | n/a | **0.05355099** (point prob 0.02201044) | n/a — no chi-square statistic | Output |
| **StatsUnlock** / **Omni (Fisher page)** | Fisher only | n/a | **Yes — minlike** | n/a | Omni **0.05355099**; StatsUnlock Table B **0.035** | n/a | Output |
| **TheCalcs (Fisher)** ⚠️ | Fisher only — **but p is never computed** | n/a | **Nominally**; returns a constant | n/a | **0.0500 on every table**; OR CI fabricated as [OR×0.3, OR×3] | n/a | Output |
| **LibreTexts** (added 13 Aug, 3rd pass) | **Pearson (no Yates)** | No | No | **No** — silent throughout | **0.025160759200381078** (χ² to 16 s.f.) | **No** — `probe_1` → 0.6760237497654875, exact to 13 dp | Output |
| **statpages.info JavaStat** (added 13 Aug, 3rd pass) | prints Pearson, Yates **and** N−1 together | Both shown | **Yes — both conventions, labelled**: minlike **and** Rosner doubling, plus both one-sided tails and the point probability | **No** — silent; leaks `NaN` in the OR CI on zero-cell tables | **0.025 / 0.055 / 0.027**, Fisher **0.054** | **No** — `probe_1` Yates → 0.923 excludes 3 dp (0.924) and 2 dp (0.920); 4 dp not testable at 3 dp | Output |
| **CUHK 2×2** ⚠️ **GONE** | never characterised | — | — | — | — | — | Site dead since 2019; server-side ASP, so **not recoverable from the archive either** |

### The rounded-statistic error (the new column)

Three sites do not compute the p-value from the chi-square statistic they
calculated. They compute it from the **rounded value they display**. The p-value
is then the upper tail of, say, 5.013 rather than of 5.012787723785166.

This is not one of the six implementation axes in §1. Those are analytic choices,
each with a literature behind it; this is a defect in the arithmetic pipeline,
with no statistical rationale, and it is invisible unless you check for it
deliberately.

**How it was established.** For each site, the reported p was compared against
two quantities: the chi-square tail of the statistic the site printed, and the
tail of the full-precision statistic. On Table A:

| Site | χ² as displayed | p as reported | tail of displayed χ² | tail of exact χ² | rel. error vs tail-of-displayed | rel. error vs tail-of-exact |
|---|---|---|---|---|---|---|
| biomath / quantpsy (Pearson) | 5.013 | 0.02515767 | 0.0251576744 | 0.0251607592 | **1.7e−7** | 1.2e−4 |
| biomath / quantpsy (Yates) | 3.683 | 0.05496986 | 0.0549698601 | 0.0549743287 | **1.8e−9** | 8.1e−5 |
| VassarStats (Pearson) | 5.01 | 0.025201 | 0.0252013073 | 0.0251607592 | **1.2e−5** | 1.6e−3 |
| VassarStats (Yates) | 3.68 | 0.055069 | 0.0550688501 | 0.0549743287 | **2.7e−6** | 1.7e−3 |
| Statskingdom (Pearson) | 5.012787723785166 | 0.0251607592 | 0.0251607592 | 0.0251607592 | 1.6e−11 | 1.6e−11 |

The residuals in the second-to-last column are nothing more than the sites' own
rounding of the *printed p*. A match to nine significant figures is not a
coincidence, and it rules out the competing explanation — that these sites use an
approximate tail algorithm — which would leave a messy residual against both
columns rather than an exact match against one.

**Magnitude.** *(Corrected 13 Aug 2026 — the July draft of this paragraph was
wrong in both direction and size, because it modelled the rounding as being to a
fixed number of significant figures. The affected sites round to a fixed number
of **decimal places**: biomath and quantpsy print 5.013 / 3.683 / 2.558, all 3 dp;
VassarStats prints 5.01 / 3.68, both 2 dp. The 13 Aug collection settles this
independently: quantpsy printed χ² as 0.009, 0.175, 3.125, 17.238 and 20.395
across the eleven tables — exactly 3 decimal places at every magnitude, where a
4-significant-figure rule would have printed 0.1746 and 20.39.)*

Rounding to a fixed decimal place removes a fixed *absolute* amount from the
statistic, so the resulting error in p is the chi-square density at that point
times that amount. The density is largest near zero. The error is therefore
largest for **small** chi-square values — tables whose p is nowhere near
significance — and smallest for the large-chi-square, tiny-p tables where
intuition expects the opposite.

Across the project's current data sets the largest relative errors are:

| display precision | worst case | relative error | for contrast, Table A |
|---|---|---|---|
| 3 dp (biomath, quantpsy) | `probe_1` Yates, χ² = 0.0093 | **1.4e−3** | 1.2e−4 (Pearson) |
| 2 dp (VassarStats) | `probe_1` Pearson, χ² = 0.175 | **6.1e−3** | 1.6e−3 (Pearson) |

`dat_02`, with χ² = 20.4, gives only 1.4e−4 at 3 dp — among the *smallest* errors
in the set, not the largest. The error grows without bound as χ² approaches zero,
so there is no general ceiling; 6.1e−3 is simply the worst case among the tables
this project uses.

It flips a verdict at α = .05 only for a p within about 1e−4 of .05, but it is
large enough to be mistaken for a data inconsistency by anyone recomputing a
published p-value from reported counts.

**Why several rows said "not determinable" — and how that was fixed (13 Aug 2026).**
The July draft could not classify MedCalc, GraphPad QuickCalcs,
standarddeviationcalculator.io, Statulator or SocSciStatistics, because each printed
p to too few digits for the competing hypotheses to differ *on the tables tested so
far*. That is a property of the tables, not of the sites, so two tables were
constructed to break the deadlock — chosen so the hypotheses separate **in the digits
these sites actually print**, with every expected count above 7.6 (so small-count
gating cannot trigger) and both p-values far from .05 (so nothing invites a switch to
Fisher):

- **PROBE-1** `[[7, 11], [10, 12]]`, N = 40 — Pearson χ² = 0.17463638947.
  Exact **0.6760** · 4 dp **0.6761** · 3 dp **0.6757** · 2 dp **0.6801**.
- **PROBE-2** `[[6, 14], [12, 15]]`, N = 47 — Pearson χ² = 1.01443167305.
  Exact **0.3138** · 4 dp **0.3139** · 3 dp **0.3139** · 2 dp **0.3149**.

PROBE-1 is the sharp one: all four hypotheses separate at the 4th decimal, which
every one of these sites prints. Results:

| site | PROBE-1 Pearson | verdict |
|---|---|---|
| Statskingdom *(clean control)* | 0.6760237498 | exact ✓ control holds |
| quantpsy *(affected control)* | 0.67570585 | 3 dp ✓ control holds |
| GraphPad QuickCalcs | **0.6760** | **clean** |
| MedCalc (N−1 row) | **0.6799** | **clean** |
| SocSciStatistics (both pages) | **0.676024** | **clean** |
| Statulator (round-off at 10) | **0.6760237497** | **clean** |
| standarddeviationcalculator.io | **0.6761** | **AFFECTED, 4 dp** |
| statscalculators.com (Yates row) | **0.9232** | **clean** |
| GigaCalculator / Statology | **0.676024** | **clean** |
| iCalcu | **0.676023749765** | **clean** |

Both controls reproduced their predicted values exactly, on tables they had never
been run on, which is what licenses the rest of the column. Only
standarddeviationcalculator.io moved from "not determinable" to affected; the other
four moved to clean.

**Revised scope of the defect.** Of thirteen tools whose precision could be tested,
**eleven are clean and two are affected** — quantpsy (3 dp) and
standarddeviationcalculator.io (4 dp). The third pass added **LibreTexts** (clean,
excluding all three hypotheses at 13 decimal places) and **statpages.info JavaStat**
(clean; 3 dp and 2 dp excluded, 4 dp not testable at the precision it prints). biomath
was unreachable, and VassarStats and CUHK are gone, so none of those could be retested.
The defect is therefore real, reproducible and now evidenced on five tables rather than
one — but it is a minority behaviour, not a general property of web calculators.

**A note on which probe row does the work.** `probe_1` *Pearson* is the sharp
discriminator only for sites printing 4 or more decimal places. For a site printing 3 dp
it collapses — exact, 4 dp and 3 dp all render as `0.676`. The `probe_1` **Yates** row is
the one that still separates at 3 dp: exact **0.923**, 3 dp **0.924**, 2 dp **0.920**.
That is what classified statpages.info, and it is worth adding to the §5 protocol for
any low-precision tool.

Fisher's exact test is unaffected throughout: there is no test statistic to round.
VassarStats illustrates this directly — its Fisher P is correct to all 16 digits
it prints, while its chi-square p is wrong in the 4th.

*Established 13 August 2026 in the recalc-verification project, by comparing every
value in this document against R's `pchisq()` at full precision. See
`code/analysis.qmd` in that repository, which reproduces the table above.*

### The headline discrepancies
1. **Yates vs no-Yates is the dominant divergence** and it straddles 0.05 (Table A: 0.025 ↔ 0.055). Sites are genuinely split, and several (Statulator, GraphPad, Omni, biomath) make it a user choice that is easy to get wrong.
2. **MedCalc's N−1 is a distinct third value** (0.027) that will never exactly match a Pearson or Yates site — expected, not a bug.
3. **Edwards' correction (biomath)** is a fourth, even more conservative value (0.110). Nonstandard; flag any result citing it.
4. **Fisher two-sided is not one number**: minlike (0.035), doubling (0.049), mid-p (0.023) on Table B. Cross-tool Fisher comparisons need the convention pinned down.
5. **Silent-vs-warned small samples**: standarddeviationcalculator.io and the current SocSciStatistics give a bare Pearson p with no small-count caveat; biomath, Statskingdom, MedCalc and GraphPad steer users toward exact tests or warn.
6. **Category error**: a recurring reason two "chi-square calculators" disagree. Daniel Soper's *chi-square* entry is a distribution lookup (though the site does host a real Fisher table test), **appinio** takes user-supplied expecteds rather than a table, and **Omni's main chi-square tool** does the same. Three of the "calculators" in circulation are not table tests at all.
7. **Version drift and link rot**: SocSciStatistics has been rebuilt and its current output (Pearson) may not match what older papers cite (Yates) — and **VassarStats has now vanished entirely**, so results citing it can no longer be reproduced at source at all. For reproducibility work, the vintage *and the continued existence* of a cited tool both matter. **Sharpened 13 Aug, third pass:** three of the sites this document set out to characterise are now unreachable — VassarStats, biomath and **CUHK**, the last of which has been 404 since 2019 while statpages.info still links to it. The CUHK case is the worst of the three because the tool was **server-side**, so unlike a client-side JavaScript calculator it cannot be resurrected from a web archive by anyone. Link rot, not arithmetic, is the most common failure mode in this collection.
8. **Rounded-statistic p-values** (biomath, quantpsy, VassarStats, **and now standarddeviationcalculator.io at 4 dp**): the p is the tail of the *displayed*, rounded χ², not of the computed one. Unlike 1–4 this is not an analytic choice but an arithmetic defect, worth 1e−4 to 2e−2 relative depending on how few digits the site displays and how large χ² is. Small, but enough to look like a data inconsistency to anyone recomputing a published p from reported counts. **Now confirmed on five tables rather than one**, and bounded: nine of eleven testable tools are clean.
9. **Two tools return values that are not computed from the data at all** (added 13 Aug 2026). **TheCalcs** reports a constant `0.0500` in place of a Fisher p-value on every table, and a fabricated odds-ratio CI of [OR×0.3, OR×3]. **SocSciStatistics' Fisher page** returns 0.031541 on Table A where six other tools return 0.05355099 — flipping the verdict at α = .05 — while being correct on five other tables. These are categorically worse than items 1–8: not a defensible analytic choice, not a rounding artefact, but output that does not correspond to any test of the entered data. **A tool being popular, free and confidently presented is no evidence that its numbers are computed at all.**

---

## 5. Reproducible audit protocol (recommended before trusting any site)

Enter **Table A `[[15,5],[8,12]]`** and read the returned p-value:

- **0.0252** → uncorrected **Pearson** (no correction).
- **0.0550** → **Yates** continuity correction.
- **0.0271** → **N−1 / Campbell** (or Pearson with (N−1)/N).
- **0.0234** → **likelihood-ratio G**.
- **≈0.110** → an "Edwards"/1.0 continuity correction.
- **0.0536** → **Fisher exact two-sided**.
- **0.0426** → **Fisher mid-p**.

Then enter **Table B `[[8,2],[1,5]]`** to fingerprint the Fisher convention: **0.0350** = minlike, **0.0490** = doubling, **0.0232** = mid-p (minlike-based), **0.0253** = mid-p (doubling-based).

Optionally add a **zero-cell table `[[10,0],[2,8]]`** to see how each tool handles an empty cell (some refuse, some apply Yates, some drop to Fisher).

**Then add PROBE-1 `[[7,11],[10,12]]`** (added 13 Aug 2026) to test the arithmetic
pipeline rather than the analytic choice. Read the Pearson p:

- **0.6760** → p computed from the full-precision statistic (correct).
- **0.6761** → p is the tail of the statistic rounded to 4 dp.
- **0.6757** → rounded to 3 dp (the biomath/quantpsy defect).
- **0.6801** → rounded to 2 dp (the VassarStats defect).

**If the site prints only 3 decimal places, read PROBE-1's *Yates* row instead** (added
13 Aug, third pass). The Pearson row collapses at 3 dp — exact, 4 dp and 3 dp all print
`0.676` — whereas Yates still separates:

- **0.923** → correct (or 4 dp, indistinguishable at this precision).
- **0.924** → rounded to 3 dp.
- **0.920** → rounded to 2 dp.

This costs one extra table and is the only way to detect a defect that is otherwise
invisible: it does not change the method, only the last digits, and it is masked
entirely on tables where the site prints too few of them.

**Two further checks worth 30 seconds each**, prompted by what the 13 Aug pass found:

- **Change α and re-run.** If the reported p does not move, that is expected — but if
  the p *equals* α, suspect it is not being computed at all (TheCalcs returns a
  constant 0.0500).
- **Sanity-check any confidence interval against the point estimate.** If the bounds
  are a fixed multiple of the estimate (TheCalcs: [OR×0.3, OR×3]), they are
  decorative, not inferential.

This lets you classify any calculator in under two minutes and detect silent method
changes, arithmetic defects and outright non-computation.

---

## 6. Caveats on this document
- Entries marked **[Code]** and **[Output]** were verified directly. **[Docs]** entries quote the vendor's own manual or on-page controls. **[Inferred]** entries rest on the tool's labelling and well-established behaviour and were **not** re-run — the §5 protocol will confirm or refute each in seconds.
- Client-side source could not be bulk-extracted for every site (the browser tooling's safety filter blocks large code dumps, and some tools compute server-side where no client code exists). Where I could not see code or output, I have said so rather than guess.
- "Predicted" p-values come from an independent SciPy implementation, not from the sites; treat them as the *reference*, and any site that disagrees materially (beyond last-digit rounding) as either using a different method or containing an error.
- **MedCalc**, **GraphPad**, **VassarStats**, **standarddeviationcalculator.io** and **Statskingdom** were all confirmed via user-supplied screenshots (every value matched the reference). The only tool not output-run is **Daniel Soper** — and it is only a χ²→p distribution lookup, not a table test, so there is no table-test method to verify.

### Caveats added 13 August 2026

- **Every [Inferred] entry in the 9 July draft has now been resolved by live output.** Two were wrong (statscalculators = Yates not Pearson; appinio is not a table test), and one site turned out to have no relevant calculator at all (statisticscalculators.com). **[Inferred] proved to be a poor guide** — it was wrong or misleading in three of the five cases it was applied to. Treat remaining unverified claims accordingly.
- **The Daniel Soper caveat above is now only half right.** Its *chi-square* entry is indeed a distribution lookup, but the site also hosts a genuine 2×2 **Fisher exact test** (`calculator.aspx?id=29`) which has now been output-run. See §3a.
- **Two sites in this document can no longer be re-verified**: VassarStats is offline, and biomath.med.uth.gr was unreachable throughout 13 Aug (connection-level failure, not a 404 — possibly temporary). Their values here rest on the July pass alone. Since biomath and quantpsy are the two 3 dp cases and VassarStats the only 2 dp case, **the rounded-statistic finding now has exactly one live, re-runnable positive control: quantpsy.** Re-running the probes on biomath if it returns should be a priority.
- **Provenance of the 13 Aug values**: collected by driving a real Chrome session against each live site, reading either rendered page text or the site's own output fields, and cross-checking each result against the observed-counts table the site echoed back — several of these calculators will silently display a previous table's result, or compute on stale defaults when fields are set programmatically. Raw values in `web_calculator_raw_log.csv` (138 rows, 21 sources); method, entry quirks and open gaps in `web_calculator_collection_notes.md`. No value in that log was computed rather than read off a page.
- ~~**Not covered by the 13 Aug pass**: the CUHK 2×2 tool and the LibreTexts interactive chi-square were not attempted.~~ **Both were resolved in a third pass the same day; see §3b.** CUHK is offline and unrecoverable (server-side ASP, 404 since 2019); LibreTexts is live, clean, and now run on all eleven tables.
- **The likelihood-ratio / G test still has no independent confirmation.** The Statskingdom G-test referenced in the collection brief does not appear to exist; no such tool was found in its calculator index, its homepage link list, or via web search. The third pass added one named lead — statpages.info advertises SISA's *"Exhaustive analysis of 2-by-2 tables"* as including a *"Likelyhood Ratio Chi-Square"* — but every SISA content page renders blank, so the gap stands. **This remains the one {recalc} method with no external confirmation of any kind.**
- **Provenance of the third-pass values**: same method as above — real Chrome, values read from the rendered result fields, and on statpages the echoed observed-counts table (which prints row, column and grand totals) checked before every reading. statpages offers a "Download result as CSV" button which was deliberately **not** used; every value was read from the screen. The CUHK certificate interstitial was **not** bypassed, and the Wayback record independently establishes the 404, so nothing was lost by not bypassing it. Two new `analysis` names appear in the log and need adding to `mapping_web` in `code/analysis.qmd`: `fisher_one_tailed_left` and `fisher_one_tailed_right` (statpages reports the two one-sided tails separately, keyed by the direction of the odds ratio).

---

## 7. Live-verification log (9 July 2026)

> This section is the **first** verification pass and is preserved unchanged as a
> historical record. **Two further passes on 13 August 2026** brought the total to
> 26 sources and 216 values; the raw log is `web_calculator_raw_log.csv` and the method
> notes are `web_calculator_collection_notes.md`. Where they disagree, the August passes
> supersede — and note that two of the sites logged below (**VassarStats**,
> **biomath**) could not be reached in August at all.


Each site was given **Table A `[[15,5],[8,12]]`** in a real browser session; returned numbers below.

| Site | What it returned on Table A | Interpretation |
|---|---|---|
| **SocSciStatistics** (`/tests/chisquare2/calculator`) | χ² = 5.0128, p = 0.025161, Cramér's V = 0.3540 | Uncorrected **Pearson**; no Yates. |
| **biomath.med.uth.gr** | Pearson 5.013 / p 0.02515767; Yates 3.683 / p 0.05496986; **Edwards 2.558 / p 0.10973733** | All three corrections shown; "Edwards" = subtract 1.0 (confirmed vs SciPy). |
| **Statulator** | Default 0.025; Yates option 0.055 | Default **Pearson**; Yates is an opt-in radio. |
| **quantpsy.org** | Pearson 5.013 / p 0.02515767 **and** Yates 3.683 / p 0.05496986 | Reports **both** simultaneously. |
| **Omni "Chi-Square Calculator"** | (structure) Observed/Expected inputs → Σ(O−E)²/E | Manual accumulator; user supplies expecteds; no correction. |
| **GraphPad QuickCalcs** | Table A: Fisher 0.0536, Chi-sq-no-Yates χ²5.013/P 0.0252, Chi-sq-Yates χ²3.683/P 0.0550; Table B Fisher 0.0350 *(user-supplied screenshots)* | Default **Fisher two-tailed** (minlike); all three tests confirmed vs reference. |
| **MedCalc** — two-way χ² | Table A → 4.8875, df 1, P 0.0271; Table B → 5.7302, df 1, P 0.0167 *(user-supplied screenshots)* | **N−1** confirmed exactly, both tables. |
| **MedCalc** — comparison of proportions | 75%/20 vs 40%/20 → diff 35%, 95% CI 4.4423–57.7845%, χ² 4.887, P 0.0271 *(user)* | **N−1** confirmed; matches the table route. |
| **MedCalc** — Fisher exact | Table A → 0.05355099; Table B → 0.03496503 *(user)* | Two-sided **minlike** confirmed (rules out doubling). |
| **VassarStats** | Table A → Phi −0.35; Yates χ²3.68/P 0.055069; Pearson χ²5.01/P 0.025201; Fisher 1-tail 0.0267755, 2-tail 0.0535510 *(user)* | Shows **both** corrections + Fisher (minlike); Yates listed first. |
| **standarddeviationcalculator.io** | Table A → expecteds 11.5/8.5/11.5/8.5; χ² = 5.0128; p = 0.0252 *(user-supplied screenshot)* | Uncorrected **Pearson** confirmed; no Yates/Fisher/warning. |
| **Statskingdom** (Independence mode) | Table A → correction off: χ² 5.0127877, p 0.0251608; correction on: χ² 3.6828645, p 0.0549743 *(user)* | **Pearson** default, **Yates** via toggle — both confirmed to many decimals. |

**Net effect of the pass:** SocSciStatistics, biomath, Statulator, quantpsy, **MedCalc**, **GraphPad** and **VassarStats** are now output-confirmed against the reference (the last three via user screenshots covering every test and both tables). The one genuine correction to the earlier draft was **quantpsy** (it shows *both* Pearson and Yates, rather than defaulting to Yates). Sharpened findings: **GraphPad defaults to Fisher's exact** (so its out-of-the-box answer differs from every chi-square-defaulting tool); **MedCalc, GraphPad and VassarStats all use the minlike Fisher two-sided convention** (confirmed by Table B, where minlike 0.035 and doubling 0.049 diverge); and **VassarStats foregrounds the Yates value** (leftmost column). Every popular tool is now output-verified except **Daniel Soper**, which is merely a χ²→p distribution lookup (no table-test method to check). A late confirmation worth noting: **Statskingdom** matches Pearson (correction off) and Yates (correction on) to many decimals, and it is the only tool here that self-labels its output *"(validation)"*.
