"""
Runs the 14 verification data sets through Python / SciPy.

Usage (from the repository root):
    python code/run_python.py

It reads data/raw/dat_NN_counts.csv and writes data/results/output_of_python.csv
in the same semicolon-delimited layout as the other results files.

Written by Michelle Bürki (September 2026).
"""

import csv
import sys
from pathlib import Path

import numpy as np
import scipy
from scipy import stats

DATA_DIR = Path("data/raw")
OUT_FILE = Path("data/results/output_of_python.csv")
DATASETS = [f"dat_{i:02d}" for i in range(1, 15)]


def read_table(name):
    """Read dat_NN_counts.csv and return the 2x2 table as [[a, b], [c, d]]."""
    path = DATA_DIR / f"{name}_counts.csv"
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    table = [[int(r["cond_2_0"]), int(r["cond_2_1"])] for r in rows]
    return np.array(table)


def analyse(t):
    """Return the p-values SciPy provides natively for a 2x2 table."""
    pearson = stats.chi2_contingency(t, correction=False)
    yates = stats.chi2_contingency(t, correction=True)
    lr = stats.chi2_contingency(t, lambda_="log-likelihood", correction=False)
    fisher = stats.fisher_exact(t, alternative="two-sided")
    return {
        "python_scipy_chi_square_two_sided": float(pearson.pvalue),
        "python_scipy_chi_square_continuity_correction_two_sided": float(yates.pvalue),
        "python_scipy_likelihood_ratio_two_sided": float(lr.pvalue),
        "python_scipy_fisher_exact_two_sided": float(fisher.pvalue),
    }


def main():
    results = {}
    for name in DATASETS:
        t = read_table(name)
        print(f"{name}  {t.tolist()}")
        results[name] = analyse(t)

    analyses = list(results[DATASETS[0]].keys())
    with open(OUT_FILE, "w", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["analysis"] + DATASETS)
        for a in analyses:
            w.writerow([a] + [repr(results[d][a]) for d in DATASETS])

    print(f"\nPython {sys.version.split()[0]}, SciPy {scipy.__version__}")
    print(f"Written: {OUT_FILE.resolve()}")


if __name__ == "__main__":
    main()
