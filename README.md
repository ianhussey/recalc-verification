# Verification of {recalc} against other software packages

[{recalc}](https://github.com/ianhussey/recalc) recalculates statistical tests
from reported summary statistics. This repository checks that the p-values it
returns match those returned by other, independent implementations of the same
tests — a commercial package (GraphPad Prism), and the free online calculators
that authors of low-quality trials are most likely to have used.

For a 2x2 table there is no single "chi-square test". Implementations differ in
whether they apply a continuity correction, whether they use the N-1 (Campbell)
adjustment, and which of several definitions of a two-sided Fisher exact test
they use. These choices are invisible on well-behaved data and decisive on edge
cases, so most of the test data sets here are edge cases: near-zero cells,
structural zeros, extreme imbalance, degenerate variance.
[`data/results/online-calculators-chisquare-method-comparison.md`](data/results/online-calculators-chisquare-method-comparison.md)
documents how far the popular web calculators diverge, and supplies the results
used in the second comparison below.

## Results

60 comparisons in total. {recalc} matches every other implementation to the
precision that implementation reports, with six exceptions that are traced
below to rounding in the *other* tool. Nothing disagrees about significance at
alpha = .05.

| comparison | sources | tests | data sets | comparisons | disagreements |
|---|---|---|---|---|---|
| GraphPad Prism | 1 | 3 | 8 edge cases | 24 | 0 |
| Online calculators | 11 | 7 | Tables A and B | 36 | 6 |

### 1. GraphPad Prism

Prism was run on the eight edge-case data sets. Three tests exist in both
packages and are compared: Pearson chi-square, Yates-corrected chi-square, and
Fisher's exact test (two-sided). **No disagreements.**

Prism's one-sided results are excluded because {recalc} reports two-sided
p-values only — and its one-sided chi-square and Yates values are simply the
two-sided value halved, in all eight data sets, which `analysis.qmd` checks and
shows.

### 2. Online calculators

Eleven sources, from the comparison document, on the two reference tables it
uses. Seven tests could be matched, including three that Prism does not offer:
the N-1 (Campbell) chi-square, the likelihood-ratio G test, and the doubling
and mid-p conventions for a two-sided Fisher test.

Which of {recalc}'s Fisher outputs is which convention was established
empirically from Table B, where the conventions diverge: `fisher` = minlike,
`fisher_central` = doubling, `fisher_midp_sas` = the mid-p value used in that
document.

Six disagreements, all on the chi-square tests, from three sites:
`biomath.med.uth.gr`, quantpsy, and VassarStats. All are explained by the same
thing, and it is not a {recalc} error: those sites compute the p-value from a
*rounded* test statistic. biomath and quantpsy print χ² to four significant
digits (5.013) and report the tail probability of that rounded value rather
than of 5.012787724; VassarStats prints three (5.01) and does the same.
Statskingdom, which prints the statistic in full, agrees with {recalc} to ten
significant digits. `analysis.qmd` demonstrates this by recomputing the tail
probability from each site's own printed statistic.

The differences are small — 1.7e-03 relative at worst — and none of them flips
significance at alpha = .05.

## Test data sets

All are 2x2: an `id` column plus binary `cond_1` and `cond_2`. Data sets 01-10
are numerical edge cases; 11 and 12 are the reference tables from the online
calculator document, which are ordinary tables chosen to separate *methods*
rather than to stress the arithmetic.

| data set | n | why |
|---|---|---|
| `dat_01_near_zero_cell` | 50 | 46 vs 4 split, one cell = 1; expected counts well below 5 |
| `dat_02_structural_zero_cell` | 50 | perfect separation; one cell structurally empty |
| `dat_03_unbalanced_48_2` | 50 | extreme group imbalance (48 vs 2) |
| `dat_04_heteroscedastic` | 50 | one group near-constant, the other ~50/50 |
| `dat_05_zero_variance_both` | 50 | `cond_2` constant within each group; zero variance in both |
| `dat_07_tiny_n8_yates` | 8 | small N, small expected counts in every cell |
| `dat_09_duplicated_ids` | 50 | every participant duplicated; N inflated without information |
| `dat_10_near_perfect_assoc` | 50 | ~90% concordant; large but numerically unstable effect |
| `dat_11_table_a` | 40 | `[[15,5],[8,12]]`; Pearson (.025) and Yates (.055) straddle .05 |
| `dat_12_table_b` | 16 | `[[8,2],[1,5]]`; the three two-sided Fisher conventions diverge |

Two further data sets are defined in `code/generate_datasets.qmd` but unused:
`dat_06` (a single level of `cond_1`) is not a 2x2 table, and `dat_08` reduces
to the same table as `dat_05`.

## Repository structure

```
code/
  generate_datasets.qmd   generates the test data sets, writes them to data/raw/,
                          runs recalc::recalc_chisq() on each, writes the p-values
                          to data/results/output_of_recalc.csv
  analysis.qmd            reads the results files and compares them
data/
  raw/                    one csv per test data set
  results/
    output_of_recalc.csv           p-values from {recalc}
    output_of_other_software.csv   p-values from GraphPad Prism, entered by hand
    output_of_web_calculators.csv  p-values reported by online calculators,
                                   transcribed from the document below
    online-calculators-chisquare-method-comparison.md
```

All three results files share a layout: semicolon delimited, one column per data
set (column names prefixed `dat_`), one row per analysis. The web calculator
file has an extra `source` column because it covers eleven tools. Its
`scipy_reference` rows are not a web calculator — they are the independent
Python/SciPy values the document uses as its own ground truth.

## Reproducing

Requires R with `tidyverse`, `janitor`, `easystats`, `knitr`, `kableExtra`, and
[`recalc`](https://github.com/ianhussey/recalc) (verified against version
0.6.0). Render the two documents in order:

```bash
quarto render code/generate_datasets.qmd
quarto render code/analysis.qmd
```

`generate_datasets.qmd` is self-verifying in two respects. The data sets are
generated from fixed seeds and written to `data/raw/`; if a file already exists,
the freshly generated data is compared against it and the script stops rather
than overwriting a file it does not reproduce. Each file is then read back and
checked against what was generated.

## How agreement is judged

Every comparison value was read off another program's output and recorded to
however many significant digits that program printed — as few as 2 in places.
Exact equality would therefore be meaningless, and a fixed tolerance would be
wrong at one end of the range of p-values or the other.

Instead, `analysis.qmd` counts the significant digits actually present in each
recorded value and treats the two as agreeing if {recalc}'s p-value rounded to
*that* precision is identical to it. Absolute and relative differences are
reported alongside, as is whether the two agree about significance at
alpha = .05.

This cuts both ways, and the analysis says so: agreement can only be
established to the precision a source reported. A tool that prints two
significant digits cannot distinguish a correct implementation from a slightly
wrong one, so agreement with it is weak evidence. Agreement with Statskingdom,
MedCalc's Fisher, or VassarStats' Fisher — all reported to seven significant
digits or more — is strong.

## License

CC BY 4.0 (see `LICENSE`).
