# Analytic path coverage: what {recalc} allows vs what software uses

Working notes, 21 December 2026. Speculative: these are ideas for discussion, not decisions, and nothing in {recalc} has been changed on the basis of them.

The question: if {recalc} accommodates analytic paths that no common software is found to use, should those paths carry less weight than common ones, i.e. should there be tiers of allowed flexibility? And conversely, are there paths used in the wild that {recalc} does not accommodate?

## Evidence so far (2x2 tests)

Each of {recalc}'s nine 2x2 methods was compared with every two-sided p-value row in `data/results/output_of_other_software_1.2.csv` and `data/results/output_of_web_calculators.csv`. A source counts as using a method if at least 75% of its comparable values match {recalc} at the precision the source recorded (see `analysis.qmd` for the matching rule). Counts are sources, i.e. rows, so one package can count more than once if it offers the same test under two names.

| {recalc} method | sources matching | which |
|---|---|---|
| `recalc_pearson` | 22 | Prism, jamovi (incl. its "z test"), JASP, SciPy, epitools, SAS, MATLAB, NCSS (incl. its "Wald z"), and 12 web calculators |
| `recalc_fisher` (minlike) | 19 | Prism, jamovi, JASP, SciPy, epitools, SAS, MATLAB, NCSS, and 7 web calculators |
| `recalc_yates` | 15 | Prism, jamovi, JASP, SciPy, epitools, SAS, NCSS, and 5 web calculators |
| `recalc_n1_chisq` | 7 | SAS, NCSS, OpenEpi (all three label it "Mantel-Haenszel"), MedCalc, statpages |
| `recalc_likelihood_ratio` | 6 | jamovi, JASP, SciPy, SAS, NCSS; no web calculator |
| `recalc_fisher_central` (doubling) | 4 | OpenEpi, statpages |
| `recalc_fisher_midp` | 2 | OpenEpi only |
| `recalc_fisher_midp_sas` | 0 (software) | only our own SciPy reference matches on all data sets. SAS matches on 10 of 14 and equals `recalc_fisher_midp` on the other 4; unresolved, see `other-software-divergences.md` |
| `recalc_wald_z` (unpooled) | 0 | nothing. jamovi's "z test" and NCSS's "Wald z" are the pooled z, identical to Pearson. Also the most extreme path: 3.7e-19 on `dat_03` where all others give about 0.08; `NA` on `dat_04` |

## Accommodated by {recalc} but not observed in the wild

- **Unpooled Wald z** (`recalc_wald_z`). No package or calculator tested returns it as a test of a 2x2 table. The unpooled SE is standard for a confidence interval on a risk difference, so an author could plausibly have computed it by hand, but nothing tested makes it the default or even an option.
- **SAS-style mid-p** (`recalc_fisher_midp_sas`). Not confirmed by any software yet, including SAS itself. Depends on resolving item 5 in `other-software-divergences.md`.
- Near-misses: the plain mid-p (OpenEpi only) and Fisher doubling (OpenEpi, statpages) are observed, but rarely.

## Used in the wild but not accommodated by {recalc}

Candidates to consider adding, or at least to detect and name:

- **Edwards-corrected chi-square** (continuity correction of 1.0 rather than 0.5). Used by biomath.med.uth.gr. See `online-calculators-chisquare-method-comparison.md`.
- **p computed from a rounded test statistic.** Several web calculators (quantpsy most clearly) print a rounded chi-square and compute p from it. `analysis.qmd` already demonstrates this for the web calculators; OpenEpi's last-digit differences may be the same thing.
- **Double rounding of the displayed p** (epitools: 0.0550 -> 0.055 -> 0.06). A display defect rather than a method, but one that can move a reported value across .05.
- **Fisher point probability** (the probability of the observed table alone) is printed by danielsoper and statpages and could be mistaken by an author for the p-value.
- One-sided values (Fisher one-tailed; Prism's halved chi-square) reported as if two-sided. {recalc} reports two-sided p only.

## Possible tiers

1. **Common practice**: what common software returns by default or prominently. Probably Pearson, Yates, Fisher minlike.
2. **Available in software**: an option in at least one real package. N-1 / Mantel-Haenszel chi-square, likelihood ratio G, Fisher doubling, plain mid-p.
3. **Defensible but not observed**: would need hand computation. Unpooled Wald z; probably SAS-style mid-p.
4. **Known defects observed in the wild** (if added): rounded-statistic p, double rounding, Edwards correction, point probability.

Why this might matter: every extra path widens the range of p-values {recalc} treats as consistent, which lowers its sensitivity to genuine errors. A reported p that is reproducible only by a tier 3 path is much weaker reassurance than a Pearson or Fisher match, and could be reported as such (e.g. "consistent only under an unusual analytic path") rather than as a clean pass. A tier 4 match is arguably evidence *of* an error, just an explainable one.

## Caveats and what would firm this up

- The software set was chosen by us, so "not observed" means not observed in this set. Stata, SPSS and StatXact are still missing; StatXact is the most likely home for exotic exact and mid-p variants.
- The data record which methods a package *offers*, not which it shows by default or which authors actually pick. Tier 1 needs defaults recorded systematically: worth adding to the protocol for whoever runs the remaining packages (record the default output, and the menu path to every other option).
- Ideally, tier membership would also be informed by what is reported in published trials (e.g. how often "Yates" or "mid-p" appears in methods sections), not only by what software offers.
- This covers the 2x2 tests only. The same exercise could be repeated for the t-test paths.
