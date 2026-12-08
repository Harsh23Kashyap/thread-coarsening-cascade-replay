# Protocol: does the cascade's per-step feature reading beat a one-shot factor prediction?

## Status at registration

UNRUN; locally frozen on 2026-12-06 by prt seal over this file, the runner, the library, the tests and the lockfiles (results/freeze.json). Before the seal only the Fermi development slice (17 of 68 cases) was used; see results/exposure-ledger.md.

## Question

On the released PACT 2014 thread-coarsening measurements, does the cascade model of Magni, Dubach and O'Boyle choose better coarsening factors than a one-shot classifier that sees only the uncoarsened kernel's features, and if so, is the gain due to re-reading the features of each coarsened version?

## Hypothesis

The cascade's geomean speedup is higher than the one-shot classifier's on the evaluation cohort, and the gain disappears when the cascade is fed the factor-1 features at every step (frozen cascade). Direction stated before the run: cascade over one-shot ratio above 1.

## Data

data/case-study-b/pact-2014-runtimes.csv and pact-2014-oracles.csv, ChrisCummins/paper-end2end-dl at df6fa690cbf18bdcab23f26c5832f36884f037b5, GPL-3.0, sha256 in FEASIBILITY.md and checked on load. 17 kernels, factors 1 to 32 (89 kernel and factor rows), 7 PCA feature columns, runtimes on 4 GPUs. Oracle factor per kernel and device from the oracle file (which differs from the paper's Table 5 in 18 of 68 cells). Two runtime cells are missing (nbody, factor 16, Fermi and Kepler); a predicted factor with no runtime maps to the largest measured factor below it.

## Evaluation cohort

Rule fixed now: all 17 kernels on Kepler, Cypress and Tahiti, 51 kernel and device cases. Development slice used before the seal: Fermi, 17 cases, excluded from the evaluation. 51 is the smallest cohort that clears the precision floor: with the development SD of per-kernel log ratios of 0.443 (cascade over one-shot), the 95% half-width of the mean log ratio is 1.96 x 0.443 / sqrt(n), which is 0.211 at 17 cases, 0.149 at 34 and 0.122 at 51. The precision floor is a half-width of at most 0.15 (about 16% on the ratio scale). 34 cases clear it only if the cases are independent; because each kernel appears once per device, the cases are clustered by kernel, so 51 is used. No larger cohort exists without the development slice.

## Methods

Per device, leave-one-kernel-out over 17 kernels, seeds 0 to 4. All neural predictors use scikit-learn 1.6.1 MLPClassifier with one hidden layer of 64 units, max_iter 1000, shuffle on, the seed as random_state, no feature scaling, no inner search (src/coarsen.py).
- Cascade (paper's model): binary classifier trained on every measured version of the 16 training kernels, label 1 if the version's factor is below the oracle factor. At test time, start at factor 1 and coarsen while the classifier says 1, reading the features of the current version; stop at the first 0 or at the largest measured factor.
- Frozen cascade (mechanism check): the same trained cascade, but every step reads the factor-1 features.
- One-shot: multiclass classifier from the 16 training kernels' factor-1 features to their oracle factor; prediction capped at the largest factor measured for the test kernel. If all 16 training labels are equal, predict that factor.
- Unique Model (paper's baseline): the factor with the highest arithmetic mean speedup over the 16 training kernels, capped per kernel.
Per-case speedup is runtime at factor 1 over runtime at the predicted factor, then the geometric mean over the 5 seeds.

## Control

The one-shot classifier: same features of the uncoarsened kernel, same training kernels, same oracle labels, same network size and seeds. It is the strongest predictor here with the same information minus the per-step coarsened-kernel features, which is the input the hypothesis is about. The Unique Model is kept as the paper's own control (secondary).

## Primary endpoint

Geomean over the 51 cases of the ratio cascade speedup over one-shot speedup, with a 95% CI from a kernel-cluster bootstrap (resample the 17 kernels with replacement, all 3 devices of a kernel together, 10,000 replicates, numpy default_rng seed 0). Numerical target for "cascade better": CI lower bound above 1.0.

## Analysis plan

- Independent unit: the kernel (17 clusters); the case (kernel and device, 51) is the analysis row.
- Minimum detectable effect: with SD 0.443 from the development slice, 80% power and two-sided alpha 0.05, 2.80 x 0.443 / sqrt(51) = 0.174 on the log scale, a ratio of about 1.19, if cases were independent; with kernel clustering it is larger, up to 2.80 x 0.443 / sqrt(17) = 0.301 (ratio about 1.35) if the 3 devices of a kernel were perfectly correlated.
- Discordant-pair floor: at least 20 of 51 cases must differ between cascade and one-shot (by more than 1e-12 in log ratio) for the sign counts to be reported as informative; otherwise the sign counts are marked uninformative. The development slice had 13 discordant of 17.
- Decision rules (scripts/run_eval.py, decide): CI lower bound above 1, cascade better; CI upper bound below 1, one-shot better; CI inside [0.87, 1.15], tie (equivalence margin); otherwise inconclusive. The margin was widened before the seal from a first plan of 3% because the development SD makes a 3% tie impossible to show at 51 cases (a full CI width of about 0.24 on the log scale).
- Mechanism check: the same bootstrap on cascade over frozen cascade, plus the count of seed rows (of 255) where the frozen cascade picks a different factor. Mechanism supported only if both the primary and this ratio have CI lower bounds above 1.
- Seeds 0 to 4; bootstrap seed 0. One run only.
- Inconclusive: any CI that straddles 1 and is not inside the margin. That is reported as inconclusive, not as a tie or a trend.

## Secondary measures

- Cascade over Unique Model ratio with the same bootstrap and decision rule (the paper's comparison).
- Per-device geomean speedup of each predictor, and arithmetic means.
- Worst single-case speedup per predictor.
- SD of the per-case log ratio cascade over one-shot on the evaluation cohort, to compare with the development 0.443.

## Costs

About 1 minute of CPU on this laptop (the development slice took 18 to 24 s for 17 cases). No GPU, no network, no paid service.

## Rerun tolerance

A clean rerun in a fresh results directory with the same lockfile must reproduce the primary ratio within 0.01 and the same decision label. scikit-learn MLP training with a fixed random_state is deterministic on one machine; across BLAS backends small differences are possible, hence the 0.01 tolerance.

## Failure handling

If the runner fails, its log and partial progress.jsonl are kept; a fix is written as AMENDMENT-1.md and run into a new results directory, never over the old one. If the seal check fails, nothing runs. If a speedup is NaN or infinite, the run is reported as failed for that predictor, not dropped.

## Validation scope

Validates only that, on the released measurements and the 7 released PCA components, one predictor's choices replay to higher or lower measured speedups than another's under leave-one-kernel-out. It does not re-time kernels on GPUs, does not use the paper's raw features or hyperparameters, and does not reproduce the paper's absolute speedups (the development slice gave a cascade geomean of 0.872 on Fermi against the reported 1.16, BASELINE_FIDELITY.md).

## Unrun

- The sealed evaluation itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -W ignore::RuntimeWarning ./scripts/run_eval.py`
- The 48-setting inner grid search of the public reimplementation.
- Ideas 3 to 5 in IDEAS.md (cross-device transfer, non-unimodal curves, nearest-neighbour control).
- A novelty search (quick depth).
