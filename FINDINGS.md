# Findings

An independent replay of Magni, Dubach and O'Boyle, "Automatic Optimization of Thread-Coarsening for Graphics Processors" (PACT 2014), on the thread-coarsening measurements released in the ChrisCummins/paper-end2end-dl repository at df6fa69. No GPU was timed; every speedup is read from the released runtimes.

## Primary result

On 51 kernel and device cases (17 kernels on Kepler, Cypress and Tahiti), the cascade model's speedup over the one-shot control has a geomean ratio of 1.032, with a 95% kernel-cluster bootstrap CI of 0.903 to 1.224 (17 kernel clusters, 10,000 replicates). The interval straddles 1 and is wider than the sealed tie margin of 0.87 to 1.15, so by the pre-registered rule the result is inconclusive. The target was a CI lower bound above 1.0, and the run missed it.

The two predictors chose differently in 31 of 51 cases, which clears the floor of 20 discordant cases. The cascade was better in 16 and the one-shot classifier in 15.

## Control beside it

The one-shot control is a multiclass classifier trained on the same factor-1 features, the same 16 training kernels, the same oracle labels, the same network size and the same seeds. Its geomean speedup over no coarsening is 0.902, against 0.931 for the cascade, over the same 51 cases.

The paper's own baseline, the Unique Model, has a geomean of 1.031. The cascade over Unique Model ratio is 0.903, CI 0.795 to 1.057, which is also inconclusive. The Unique Model was better in 33 of 51 cases and the cascade in 18.

## Mechanism check

When the cascade reads the factor-1 features at every step (the frozen cascade), its geomean falls to 0.776. Cascade over frozen is 1.200, CI 1.041 to 1.450. The frozen cascade chose a different factor in 86 of 255 seed rows. Under the protocol, the mechanism counts as supported only if both the primary CI and this one sit above 1. The primary CI does not, so the mechanism is not supported. Re-reading coarsened-kernel features does help the cascade compared with its own frozen version. It does not separate the cascade from a one-shot predictor that never re-reads them.

## Difference from the paper

The paper reports cascade mean speedups of 1.11x on Kepler, 1.33x on Cypress and 1.30x on Tahiti. In this setup the cascade's geomeans are 0.819 on Kepler, 0.966 on Cypress and 1.020 on Tahiti. This is a difference in setup, not a test of the paper's GPU measurements:
- the released oracle factors match the paper's Table 5 in 50 of 68 cells;
- only the 7 released PCA feature components are available, not the raw features;
- the network uses one hidden layer of 64 units with no inner hyperparameter search, because the paper does not state its setting.

None of these causes was tested on its own. On the Fermi development slice (17 cases, used before the seal and excluded from the evaluation), the cascade geomean was 0.872 against the reported 1.16. A later public reimplementation on the same released data reports 0.86x on that GPU (Cummins et al., PACT 2017).

## What failed

- The primary target, a CI lower bound above 1.0 for cascade over one-shot, was not met.
- The baseline fidelity check stayed outside tolerance on absolute speedup (Fermi geomean 0.872 against a band of 1.01 to 1.31) and on worst case (0.299 against a floor of 0.85). The ordering criterion, cascade above Unique Model on Fermi by geomean, held at 0.872 against 0.829, and it flips by arithmetic mean.
- The cascade's worst single case in the evaluation is a speedup of 0.101. The paper reports a worst case of about 5% slower.
- The first development run gave NaN, because two runtime cells are missing (nbody, factor 16, Fermi and Kepler). The fix maps a predicted factor that has no runtime to the largest measured factor below it. Both attempts are kept.
- The first clean-rerun attempt stopped with FileNotFoundError before writing anything, because the output directory did not exist. The second attempt ran to exit 0.

## Checks

- An independent validator, which shares no code with the runner, recomputed every row, the 51 per-case geomeans, the three ratios, the sign counts, the labels and its own bootstrap. It passed 53 of 53 checks and rejected 9 of 9 planted corruptions (results/eval-validation.json).
- A clean rerun into a fresh directory matched on 59 of 59 compared fields with 0 differences, and the decision labels were identical (results/rerun.json). The same validator passed on the rerun output with 53 of 53 checks.
- The per-case log-ratio SD on the evaluation cohort is 0.498, against 0.443 on the development slice.

## Limits

- 17 kernels are the independent units. Each kernel appears on 3 devices, so the 51 cases are not independent. The detectable effect at 80% power lies between a ratio of about 1.19 and about 1.35.
- These are replays of released runtimes. No kernel was re-timed and no raw feature was re-extracted.
- The paper's hyperparameters and its 48-setting inner grid search were not used.
- The result covers these three GPUs and these 17 kernels only.

## Unrun

- The 48-setting inner grid search of the public reimplementation.
- Ideas 3 to 5 in IDEAS.md: cross-device transfer, non-unimodal speedup curves and a nearest-neighbour control.
- A novelty search, skipped at quick depth.
