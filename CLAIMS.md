# Claims

Every sentence and number for the site or the email, with its evidence. Labels: actual local execution, separately implemented local validation, clean rerun, reported by the paper, authored analysis plan.

## C1 (primary)

On 51 kernel and device cases, the cascade over one-shot geomean speedup ratio was 1.032, 95% CI 0.903 to 1.224, so the pre-registered result is inconclusive.

- Label: actual local execution; separately implemented local validation; clean rerun
- Evidence: results/eval/summary.json#/primary_cascade_vs_oneshot/ratio, results/eval/summary.json#/primary_cascade_vs_oneshot/ci_low, results/eval/summary.json#/primary_cascade_vs_oneshot/ci_high, results/eval/summary.json#/primary_cascade_vs_oneshot/decision, results/eval-validation.json#/recomputed/primary_cascade_vs_oneshot, results/rerun.json#/matched
- Display values: 51, 1.032, 95, 0.903, 1.224

## C2 (primary)

The cascade and the one-shot classifier chose differently in 31 of 51 cases: the cascade was better in 16 and the one-shot classifier in 15.

- Label: actual local execution; separately implemented local validation; clean rerun
- Evidence: results/eval/summary.json#/primary_cascade_vs_oneshot/discordant, results/eval/summary.json#/primary_cascade_vs_oneshot/a_better, results/eval/summary.json#/primary_cascade_vs_oneshot/b_better, results/rerun.json#/matched
- Display values: 31, 51, 16, 15

## C3 (control)

Geomean speedup over no coarsening: cascade 0.931, one-shot control 0.902, frozen cascade 0.776, Unique Model 1.031.

- Label: actual local execution; separately implemented local validation; clean rerun
- Evidence: results/eval/summary.json#/per_method/cascade/geomean, results/eval/summary.json#/per_method/oneshot/geomean, results/eval/summary.json#/per_method/frozen/geomean, results/eval/summary.json#/per_method/unique/geomean, results/rerun.json#/matched
- Display values: 0.931, 0.902, 0.776, 1.031

## C4 (control)

Cascade over Unique Model was 0.903, CI 0.795 to 1.057, inconclusive; the Unique Model was better in 33 of 51 cases.

- Label: actual local execution; separately implemented local validation; clean rerun
- Evidence: results/eval/summary.json#/secondary_cascade_vs_unique/ratio, results/eval/summary.json#/secondary_cascade_vs_unique/b_better, results/eval-validation.json#/recomputed/secondary_cascade_vs_unique, results/rerun.json#/matched
- Display values: 0.903, 0.795, 1.057, 33, 51

## C5 (mechanism)

Cascade over frozen cascade was 1.200, CI 1.041 to 1.450, and the frozen cascade chose a different factor in 86 of 255 seed rows; the mechanism is not supported because the primary CI includes 1.

- Label: actual local execution; separately implemented local validation; clean rerun
- Evidence: results/eval/summary.json#/mechanism_cascade_vs_frozen/ratio, results/eval/summary.json#/mechanism_cascade_vs_frozen/ci_low, results/eval/summary.json#/mechanism_cascade_vs_frozen/ci_high, results/eval/summary.json#/frozen_differs_from_cascade, results/eval/summary.json#/frozen_rows, results/rerun.json#/matched
- Display values: 1.200, 1.041, 1.450, 86, 255

## C6 (limits)

The paper reports cascade speedups of 1.11x on Kepler, 1.33x on Cypress and 1.30x on Tahiti; this setup gives geomeans of 0.819, 0.966 and 1.020, a difference in setup (50 of 68 oracle cells match Table 5, 7 PCA features only, no inner hyperparameter search).

- Label: reported by the paper; actual local execution
- Evidence: BASELINE_FIDELITY.md, SOURCES.md, results/eval/summary.json#/per_device/Kepler/cascade, results/eval/summary.json#/per_device/Cypress/cascade, results/eval/summary.json#/per_device/Tahiti/cascade
- Display values: 1.11, 1.33, 1.30, 0.819, 0.966, 1.020, 50, 68, 7

## C7 (limits)

On the Fermi development slice (17 of 68 cases, before the seal) the cascade geomean was 0.872 against the reported 1.16; a later public reimplementation on the same data reports 0.86x.

- Label: actual local execution, development slice only; reported by Cummins et al. PACT 2017
- Evidence: BASELINE_FIDELITY.md, results/dev-2
- Display values: 17, 68, 0.872, 1.16, 0.86

## C8 (limits)

The cascade's worst single case was a speedup of 0.101.

- Label: actual local execution; separately implemented local validation; clean rerun
- Evidence: results/eval/summary.json#/per_method/cascade/min, results/rerun.json#/matched
- Display values: 0.101

## C9 (evidence)

An independent validator passed 53 of 53 checks and rejected 9 of 9 planted corruptions; a clean rerun matched on 59 compared fields with 0 differences.

- Label: separately implemented local validation; clean rerun
- Evidence: results/eval-validation.json#/passed, results/eval-rerun-validation.json#/passed, results/rerun.json#/matched
- Display values: 53, 9, 59, 0

## C10 (limits)

17 kernels are the independent units; each appears on 3 devices, so the detectable effect at 80% power lies between a ratio of about 1.19 and about 1.35.

- Label: authored analysis plan
- Evidence: PROTOCOL.md
- Display values: 17, 3, 80, 1.19, 1.35
