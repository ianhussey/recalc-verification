# Verification of {recalc} against other software packages

[{recalc}](https://github.com/ianhussey/recalc) recalculates statistical tests from reported summary statistics. This repository checks that the p-values it returns match those returned by other, independent implementations of the same tests — a commercial package (GraphPad Prism), and the free online calculators that authors of low-quality trials are most likely to have used.

For a 2x2 table there is no single "chi-square test". Implementations differ in whether they apply a continuity correction, whether they use the N-1 (Campbell) adjustment, and which of several definitions of a two-sided Fisher exact test they use. These choices are invisible on well-behaved data and decisive on edge cases, so most of the test data sets here are edge cases: near-zero cells, structural zeros, extreme imbalance, degenerate variance. [`data/results/online-calculators-chisquare-method-comparison.md`](data/results/online-calculators-chisquare-method-comparison.md) documents how far the popular web calculators diverge, and supplies the results used in the second comparison below.

## Results

206 comparisons in total. {recalc} matches every other implementation to the precision that implementation reports, with 26 exceptions, traced below: 25 to rounding in the *other* tool, and one to a different definition of the mid-p in our own SciPy reference. **Nothing disagrees about significance at alpha = .05.**

| comparison | sources | tests | data sets | comparisons | disagreements |
|---|---|---|---|---|---|
| GraphPad Prism | 1 | 3 | `dat_01`-`dat_12` | 36 | 1 |
| Online calculators | 24 | 8 | `dat_01`-`dat_08`, `dat_13`, `dat_14` | 170 | 25 |

### 1. GraphPad Prism

Prism was run on the twelve edge-case data sets. Three tests exist in both packages and are compared: Pearson chi-square, Yates-corrected chi-square, and Fisher's exact test (two-sided). The single flagged difference is on `dat_10`, where the two values differ by 2.3e-09 relative — floating-point representation at the 8th significant digit, not a disagreement about the test.

Prism's one-sided results are excluded because {recalc} reports two-sided p-values only — and its one-sided chi-square and Yates values are simply the two-sided value halved, which `analysis.qmd` checks and shows.

`output_of_other_software_1.2.csv` also carries jamovi, JASP, Python/SciPy, OpenEpi, epitools, SAS, MATLAB and NCSS rows, and jamovi and JASP now cover `dat_13` and `dat_14` (Prism still does not). These are not yet mapped onto {recalc}'s method names in `mapping_web`/`mapping_other`, so they do not enter the comparison; `analysis.qmd` lists them as unmatched.

### 2. Online calculators

24 sources on the tables each was run against. Eight tests could be matched, including three that Prism does not offer: the N-1 (Campbell) chi-square, the likelihood-ratio G test, and the doubling and mid-p conventions for a two-sided Fisher test.

Which of {recalc}'s Fisher outputs is which convention was established empirically from Table B (`dat_08`), where the conventions diverge: `fisher` = minlike, `fisher_central` = doubling, `fisher_midp_sas` = the mid-p value used in the comparison document.

All but one of the disagreements are on the chi-square tests, and none is a {recalc} error. The exception is our SciPy reference's mid-p on Table A, which subtracts half the probability of the observed table only, not of the table tied with it, as SAS and {recalc} do. For the rest, those sites compute the p-value from a *rounded* test statistic rather than from the one they computed. `analysis.qmd` demonstrates this directly by recomputing the chi-square tail probability from each site's own printed statistic, and classifies every source as computing p from the full-precision statistic or from the rounded statistic it displays. quantpsy is the clearest case; libretexts and statskingdom come out "mixed" and are the extreme-tail approximation discussed in the analysis rather than the rounding defect.

## Test data sets

Each data set is written to `data/raw/` in two forms. `dat_NN.csv` is individual-level — an `id` column plus binary `cond_1` and `cond_2`, one row per participant. `dat_NN_counts.csv` is the same data reduced to its 2x2 table of counts, for the packages and web calculators that take a contingency table and cannot read individual-level rows:

```
cond_1,cond_2_0,cond_2_1
0,23,23
1,1,3
```

`cond_1` is the row variable and `cond_2` the columns, so the file reads in the same cell order as the `[[a,b],[c,d]]` tables quoted in the table below and throughout the methods documents — the example above is `dat_01`, `[[23,23],[1,3]]`. Both forms are generated and verified by `code/generate_datasets.qmd` in the same pass, so they cannot drift apart.

The data sets are named sequentially, `dat_01` ... `dat_14`. `dat_01`-`dat_06` are numerical edge cases; `dat_07` and `dat_08` are the two reference tables from the online calculator document; `dat_09`-`dat_12` were built to separate method pairs that no earlier table separates by verdict; `dat_13` and `dat_14` are the precision probes. The last eight are ordinary tables chosen to separate *methods* rather than to stress the arithmetic.

| data set | 2x2 | n | why |
|---|---|---|---|
| `dat_01` | `[[23,23],[1,3]]` | 50 | 46 vs 4 split, one cell = 1; expected counts well below 5 |
| `dat_02` | `[[10,9],[0,31]]` | 50 | perfect separation; one cell structurally empty |
| `dat_03` | `[[30,18],[0,2]]` | 50 | extreme group imbalance (48 vs 2), zero cell |
| `dat_04` | `[[25,0],[0,25]]` | 50 | `cond_2` constant within each group; zero variance in both |
| `dat_05` | `[[2,2],[1,3]]` | 8 | small N, small expected counts in every cell |
| `dat_06` | `[[4,14],[16,16]]` | 50 | exactly twice its base table; G alone falls below .05 |
| `dat_07` | `[[15,5],[8,12]]` | 40 | Table A; Pearson (.025) and Yates (.055) straddle .05 |
| `dat_08` | `[[8,2],[1,5]]` | 16 | Table B; the three two-sided Fisher conventions diverge |
| `dat_09` | `[[3,9],[10,6]]` | 28 | N-1 (Campbell) and Pearson straddle .05 |
| `dat_10` | `[[3,9],[11,7]]` | 30 | likelihood-ratio G and Pearson straddle .05 |
| `dat_11` | `[[4,4],[12,1]]` | 21 | both Fisher conventions, and both mid-p conventions, straddle .05 |
| `dat_12` | `[[3,8],[8,3]]` | 22 | max method disagreement with all expected counts >= 5; symmetric margins |
| `dat_13` | `[[7,11],[10,12]]` | 40 | precision probe: separates p-from-full-statistic from p-from-displayed-statistic |
| `dat_14` | `[[6,14],[12,15]]` | 47 | second precision probe, confirmatory |

## Repository structure

```
code/
  generate_datasets.qmd   generates the test data sets, writes them to data/raw/,
                          runs recalc::recalc_chisq() on each, writes the p-values
                          to data/results/output_of_recalc.csv
  analysis.qmd            reads the results files and compares them
  run_python.py           runs the data sets through Python/SciPy, writes
                          data/results/output_of_python.csv
data/
  raw/                    two csvs per test data set:
                          dat_01.csv ... dat_14.csv               individual-level
                          dat_01_counts.csv ... dat_14_counts.csv  2x2 of counts
  results/
    output_of_recalc.csv                 p-values from {recalc}
    output_of_other_software_1.2.csv     p-values from GraphPad Prism, jamovi, JASP,
                                         Python/SciPy, OpenEpi, epitools, SAS,
                                         MATLAB and NCSS, entered by hand
    output_of_other_software_1.1.csv     superseded earlier versions of the above
    output_of_other_software_1.0.csv
    output_of_python.csv                 Python/SciPy p-values, written by
                                         code/run_python.py (also merged into 1.2)
    output_of_web_calculators.csv        p-values reported by online calculators
    output_of_web_calculators_statistics.csv  the test statistics those sites printed
    online-calculators-chisquare-method-comparison.md
    web_calculator_collection_notes.md
methods/
  web-calculators.md                     the collection brief, kept as a record
  web-calculator-collection-provenance.csv  URL, date, settings and notes behind
                                         every collected web-calculator value
  other-software.md                      which packages are covered, and how
  other-software-divergences.md          divergent values and open checks to investigate
  analytic-path-coverage.md              which recalc methods software actually uses;
                                         possible tiers of allowed flexibility
```

The results files share a layout: semicolon delimited, one column per data set (column names `dat_01` ... `dat_14`), one row per analysis. The web calculator files have an extra `source` column because they cover many tools. Their `scipy_reference` rows are not a web calculator — they are the independent Python/SciPy values the document uses as its own ground truth.

## Reproducing

Requires R with `tidyverse`, `janitor`, `easystats`, `knitr`, `kableExtra`, and [`recalc`](https://github.com/ianhussey/recalc) (verified against version 0.6.0). Render the two documents in order:

```bash
quarto render code/generate_datasets.qmd
quarto render code/analysis.qmd
```

`generate_datasets.qmd` is self-verifying. The data sets are generated from fixed seeds and written to `data/raw/`; if a file already exists, the freshly generated data is compared against it and the script stops rather than overwriting a file it does not reproduce. Each file is then read back and checked against what was generated. The 2x2 counts files get the same treatment, plus a check that they account for every row of the individual-level data set they summarise. Finally, any csv in `data/raw/` that the manifest no longer names is reported, in either form, so a retired or renamed data set cannot linger unnoticed.

## How agreement is judged

Every comparison value was read off another program's output and recorded to however many significant digits that program printed — as few as 2 in places. Exact equality would therefore be meaningless, and a fixed tolerance would be wrong at one end of the range of p-values or the other.

Instead, `analysis.qmd` counts the significant digits actually present in each recorded value and treats the two as agreeing if {recalc}'s p-value rounded to *that* precision is identical to it. Absolute and relative differences are reported alongside, as is whether the two agree about significance at alpha = .05.

This cuts both ways, and the analysis says so: agreement can only be established to the precision a source reported. A tool that prints two significant digits cannot distinguish a correct implementation from a slightly wrong one, so agreement with it is weak evidence. Agreement with Statskingdom, MedCalc's Fisher, or VassarStats' Fisher — all reported to seven significant digits or more — is strong.

## License

CC BY 4.0 (see `LICENSE`).
