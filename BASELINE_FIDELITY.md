# Baseline fidelity

Written 2026-12-06 before the baseline ran. The Verdict section is appended after the run.

## Reported

Magni, Dubach, O'Boyle, PACT 2014, Section 7 and Figure 10:
- Cascade NN model, mean speedup over no coarsening, leave-one-kernel-out over 17 kernels: 1.16x on Fermi (GTX 480), 1.11x on Kepler (K20c), 1.33x on Cypress (HD5900), 1.30x on Tahiti (HD7970). Figure 10's summary bar is labelled geomean.
- The Unique Model (single best average factor from the training kernels) gives a slowdown on average on both Nvidia GPUs.
- The NN model never slows a kernel down by much; the worst of 68 cases is binarySearch on Kepler at about 5% slower.

## Ours

- Development slice only: Fermi, 17 of 68 kernel and device cases. Kepler, Cypress and Tahiti are not touched before the seal.
- Released measurements replayed, no GPU timed: data/case-study-b/pact-2014-runtimes.csv and pact-2014-oracles.csv from the paper-end2end-dl repository at df6fa69 (sha256 in SOURCES.md). The released oracle factors match Table 5 in 50 of 68 cells; on Fermi the speedups can differ from Figure 10 for that reason.
- Features: the 7 released PCA components only (the raw LLVM features are not released).
- Classifier: scikit-learn 1.6.1 MLPClassifier, one hidden layer of 64 units, max_iter 1000, no inner grid search (the public reimplementation searches 48 settings with 16 inner folds; the paper does not give its setting). 5 seeds (0 to 4); per-kernel speedup is the geometric mean over seeds.
- Unique Model: the factor with the highest arithmetic mean speedup over the 16 training kernels, capped at the largest factor measured for each kernel.
- A released-output check is not possible: the repository's predictions/*.result files are Python pickles, which this package does not load, and the notebook ships without outputs.
- Code: src/coarsen.py, scripts/baseline_dev.py.

## Tolerance

Stated before running. The baseline reproduces the paper on Fermi if all four hold:
1. Ordering: cascade geomean speedup is greater than the Unique Model geomean speedup.
2. Cascade geomean speedup lies in [1.01, 1.31], the reported 1.16 plus or minus 0.15. The band is wide because 18 of 68 oracle cells differ from the paper and the hyperparameters are not the paper's.
3. Unique Model geomean speedup is at most 1.05 (the paper reports a slowdown).
4. Worst single-kernel cascade speedup is at least 0.85.

If 1 fails the baseline does not reproduce, and the extension is not run on this pipeline. If only 2, 3 or 4 fail, the discrepancy is recorded here and the extension proceeds with that caveat.

## Verdict

Appended 2026-12-06 after the run. Logs and gzip receipts: results/dev/ (first attempt) and results/dev-2/ (counted run). Evidence label: actual local execution, development slice only.

The first attempt (results/dev/) gave NaN for one predictor because the released data has no runtime for nbody at factor 16 on Fermi and Kepler. The fix maps a predicted factor without a runtime to the largest measured factor below it (src/coarsen.py, measured). Cascade, Unique Model and one-shot numbers were the same in both attempts; only the frozen-cascade check changed. Both attempts are kept.

Fermi, 17 kernels, 5 seeds, geometric mean over seeds per kernel:

| Predictor | Geomean speedup | Arithmetic mean | Worst kernel |
|---|---|---|---|
| Cascade (paper's model) | 0.872 | 0.917 | 0.299 (mvCoal) |
| Unique Model | 0.829 | 1.012 | 0.158 |
| One-shot, factor-1 features | 0.816 | 0.915 | 0.163 |
| Frozen cascade (mechanism check) | 0.705 | 0.859 | 0.047 |

Against the tolerance:
1. Ordering by geomean: holds, 0.872 against 0.829 (cascade over Unique ratio 1.053, kernel bootstrap 95% CI 0.847 to 1.367, cascade better on 7 of 17 kernels, Unique better on 10). By arithmetic mean the ordering flips (0.917 against 1.012), so the ordering is weak on this slice.
2. Cascade geomean in [1.01, 1.31]: fails, 0.872.
3. Unique Model geomean at most 1.05: holds, 0.829.
4. Worst kernel at least 0.85: fails, 0.299 on mvCoal.

Discrepancy decision: criterion 1 holds, so by the rule stated above the extension proceeds, with the caveat that this pipeline does not reproduce the paper's Fermi speedup. Found after the run, not part of the tolerance: the later public reimplementation on the same released data reports the Magni et al. model at 0.86x average on the GTX 480 (Cummins et al., PACT 2017, Section on Case Study B, paper.pdf at df6fa69). Our arithmetic mean of 0.917 and geomean of 0.872 sit near that figure, so the gap to the paper's 1.16x is shared by both reimplementations on the released data. Likely causes, none tested: the 18 of 68 oracle cells that differ from Table 5, the missing raw features, and hyperparameters. Verdict: outside tolerance on criteria 2 and 4; ordering reproduced on the letter of criterion 1; the replication claim is limited to the comparison of predictors on the released data, not to the paper's absolute speedups.
