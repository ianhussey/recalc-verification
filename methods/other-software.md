# Software to be tested with the datasets in `data/raw/`

Results go in `data/results/output_of_other_software_1.2.csv` (one row per package and analysis, one column per data set, `dat_01` ... `dat_14`). This list mirrors the "Other software" canvas in the #validation-recalc Slack channel, as last updated on 1 October 2026.

Divergent values and open checks are logged in [`other-software-divergences.md`](other-software-divergences.md).

## To Do

- Stata: find local access to Stata, or failing this ask Ian to contact Jack Wilkinson / Erik Reinbergs to get someone on their team to do it. (No free access found as of September 2026.)
- SPSS: use a laptop from the MMZ (Uni Bern has a license); failing this, contact Jack Wilkinson.
- StatXact:
  - Ian tried emailing the vendor; no reply.
  - Ask Ian to post on LinkedIn/Bluesky about it again?
  - Possibly the MMZ could purchase a license (the Uni might pay for it). Contact MMZ and ask how much a licence is and whether they'll cover it; we need only very brief access.

## Done

Data sets covered are listed for each package. Where a package is missing `dat_13` and `dat_14`, those columns are `NA`.

- GraphPad Prism (Uni Bern license): `dat_01`-`dat_12`; `dat_13` and `dat_14` still to run.
- JASP (open source): all 14 data sets.
- jamovi (open source): all 14 data sets.
- Python / SciPy (open source): all 14 data sets, produced by `code/run_python.py`. Covers Pearson, Yates, likelihood-ratio and Fisher (two-sided); SciPy has no N-1 chi-square.
- OpenEpi (online calculator, https://www.openepi.com/): all 14 data sets. OpenEpi values for `dat_07` and `dat_08` also appear in `output_of_web_calculators.csv` and match.
- epitools (online calculator, https://epitools.ausvet.com.au/): all 14 data sets.
- SAS (free online for academics, https://www.sas.com/en_us/software/on-demand-for-academics.html): all 14 data sets.
- MATLAB (Uni Bern student version): all 14 data sets.
- NCSS: all 14 data sets.
