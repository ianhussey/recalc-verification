# Divergences and open checks: other software

Where another package disagrees with {recalc}, that disagreement is the most informative part of this validation, so the items below are findings to investigate and explain, not values to tidy away. For each one, the aim is to establish whether it is a transcription slip, a different (documented) method, or a numerical limit of the other package, and to record that here. Do not overwrite a recorded value without saying why, here, in the same commit.

Values are from `data/results/output_of_other_software_1.2.csv`, compared with `data/results/output_of_recalc.csv` at the precision each value was recorded to. Logged 21 December 2026, when Michelle Bürki's merged results were added.

## Divergent values to investigate

| # | package | analysis | data set | recorded | {recalc} | status |
|---|---|---|---|---|---|---|
| 1 | OpenEpi | Pearson chi-square | `dat_14` | 0.3159 | 0.3138 (`recalc_pearson`) | open |
| 2 | NCSS | Fisher exact, two-sided | `dat_04` | 9.90e-12 | 1.58e-14 (`recalc_fisher`) | open |
| 3 | NCSS | Yates; Pearson / Wald z; Mantel-Haenszel | `dat_04` | 1.1126e-11; 1.53749e-12; 2.55967e-12 | 1.1352e-11; 1.53746e-12; 2.55963e-12 | open |
| 4 | NCSS | likelihood ratio | `dat_02`-`dat_04` | `NA` | 1.1e-06, 0.0515, 8.4e-17 | open |
| 5 | SAS | Fisher mid-p, two-sided | `dat_04`, `dat_05`, `dat_07`, `dat_12` | e.g. `dat_05` 0.5714 | 0.7857 (`recalc_fisher_midp_sas`, before 0.8.10) | resolved: {recalc} error, fixed |
| 1b | OpenEpi | Yates | `dat_03` | 0.3042 | 0.3024 (`recalc_yates`) | open |
| 6 | OpenEpi | Fisher exact, two-sided | all | doubling values | `recalc_fisher_central` | method identified |
| 7 | OpenEpi | Pearson, Yates, Mantel-Haenszel | `dat_03`, `dat_06`, `dat_07`, `dat_09`-`dat_12` | off by 1 in the 4th figure | e.g. `dat_03` 0.07711 vs 0.07710 | open |
| 8 | epitools | Yates; Fisher | `dat_07`; `dat_08` | 0.06; 0.04 | 0.0550; 0.0350 | likely display |
| 9 | jamovi, JASP | likelihood ratio | `dat_04` | 1E-16 | 8.39e-17 | display floor |

Notes:

1. **OpenEpi Pearson, `dat_14`.** Every other package (jamovi, JASP, SciPy, SAS, MATLAB, NCSS) gives 0.31384. OpenEpi's own Mantel-Haenszel value for `dat_14` (0.3190) does match {recalc}'s N-1 chi-square, so the table was entered correctly there. Most likely a transcription slip; re-run OpenEpi on `[[6,14],[12,15]]` and check. If it reproduces, work out what statistic gives 0.3159.
   **1b. OpenEpi Yates, `dat_03`.** 0.3042 against 0.3024 everywhere else (including epitools): looks like two transposed digits. Re-check.
2. **NCSS Fisher, `dat_04`.** `dat_04` is `[[25,0],[0,25]]`, the zero-variance table. NCSS's "Fisher exact" row is off by about three orders of magnitude, while its own "Fisher conditional exact" row gives 1.58e-14 and matches. Check whether the two NCSS outputs are different algorithms (e.g. a network or normal approximation), and whether the value was copied from the right line.
3. **NCSS asymptotic tests, `dat_04`.** Small but real differences (5th figure for Pearson, 3rd for Yates). Everywhere else NCSS matches to ~12 figures, so this looks like NCSS losing precision in the extreme tail. Worth confirming before it is described as such.
4. **NCSS likelihood ratio missing for `dat_02`-`dat_04`.** These are the tables with a zero cell. Check whether NCSS refuses the test there (and says so) or the values were just not recorded. A package that refuses is itself a result worth reporting.
5. **SAS mid-p. Resolved (December 2026).** SAS subtracts half the probability of every table that is exactly as probable as the observed one. {recalc} subtracted only half that of the observed table, so it differed on the four data sets that have such a tie (`dat_04`, `dat_05`, `dat_07`, `dat_12`). This was an error in {recalc}, fixed in 0.8.10. With the corrected values in `output_of_recalc.csv`, `recalc_fisher_midp_sas` equals `sas_fisher_midp_two_sided` on all 14 data sets.
6. **OpenEpi Fisher uses the doubling convention.** Its "Fisher exact" matches `recalc_fisher_central` on all 14 data sets, not `recalc_fisher` (minlike). This is a method difference rather than an error, and should be mapped as such when the rows enter `analysis.qmd`. Its mid-p row matches `recalc_fisher_midp`.
7. **OpenEpi chi-square family, last-digit differences.** Consistent with computing p from a rounded test statistic, the defect already documented for several web calculators in `README.md`. Confirm by recomputing p from OpenEpi's printed statistic, as `analysis.qmd` does for the web calculators.
8. **epitools double rounding.** The displayed p-values appear to be rounded to 3 decimals and then to 2 (0.0550 -> 0.055 -> 0.06; 0.0350 -> 0.035 -> 0.04). Its full-precision `rxc` Yates row matches {recalc} exactly. Confirm on the site, and note in the write-up that its default display can move a value across .05.
9. **jamovi / JASP likelihood ratio, `dat_04`.** `1E-16` is a display floor, not a value; it should be treated as censored like `< 0.0001`.

## Values `analysis.qmd` will drop as non-numeric

Not errors, but they disappear from any comparison unless handled:

- JASP Bayes factors on `dat_04` are written as `1.8367353072152918*10^13` etc. Rewrite as `1.8367353072152918E13` if they are ever compared.
- OpenEpi `<0.0000001` and `>0.9999999`, and epitools `<0.0001`, are censored values; kept as a record of what the program showed.

## Missing coverage and other open items

- [ ] GraphPad Prism: `dat_13` and `dat_14` not yet run.
- [ ] Stata: no access yet (see `other-software.md`).
- [ ] SPSS: not yet run.
- [ ] StatXact: no access yet.
- [ ] Map the new rows (jamovi, JASP, Python, OpenEpi, epitools, SAS, MATLAB, NCSS) onto {recalc}'s methods in `mapping_other` so they enter the comparison, including the divergent ones above.
- [ ] Re-render `code/analysis.qmd` so `analysis.html` reflects `output_of_other_software_1.2.csv`, then update the counts in `README.md`.
- [ ] Michelle posted a second, unnamed file in Slack with the 1 October 2026 results; it could not be retrieved. Ask her what it was.
