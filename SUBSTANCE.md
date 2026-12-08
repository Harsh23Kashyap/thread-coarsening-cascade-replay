# Substance

## What an expert learns

On the released PACT 2014 coarsening data with only the 7 PCA features, the cascade's step-by-step re-reading of coarsened-kernel features beats its own frozen version (ratio 1.200, CI 1.041 to 1.450) but cannot be told apart from a one-shot classifier on factor-1 features (ratio 1.032, CI 0.903 to 1.224, 51 cases, 17 kernels).

## Strongest objection

The setup is not the paper's: 18 of 68 released oracle cells differ from Table 5, the raw features are not released, and the network has no inner hyperparameter search. The cascade's absolute speedups (0.819 to 1.020 per device) fall well below the reported 1.11x to 1.33x. A weakened cascade could hide a real advantage over the one-shot control. With 17 kernel clusters the study can only detect a ratio of about 1.19 to 1.35.

## Auditor verdict

Accept. All 10 claims in claims.json resolve to their evidence (results/eval/summary.json, eval-validation.json, rerun.json, BASELINE_FIDELITY.md, PROTOCOL.md) and the shown numbers match. The result is a null on the primary question with a stated power limit (detectable ratio about 1.19 to 1.35 over 17 kernel clusters), a control, a passing mechanism contrast against the frozen cascade (1.200, CI 1.041 to 1.450, its pairwise decision "a better"), an independent validator (53 of 53, 9 of 9 corruptions rejected) and a matched rerun (59 fields, 0 differences). The setup gap from the paper is disclosed, not hidden. Thin in one way: absolute speedups sit below the paper's, so the study says nothing about the paper's own numbers, only about the cascade against a one-shot control on the released data.
