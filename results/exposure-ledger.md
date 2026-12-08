# Exposure ledger

Every look at outcome data before the seal, newest last.

| Date | Data looked at | Cases | What was computed | Why |
|---|---|---|---|---|
| 2026-12-05 | pact-2014-oracles.csv, all 4 devices | 68 oracle factors | Oracle factors compared with Table 5 (50 of 68 match) | Fidelity check during reading |
| 2026-12-06 | Fermi runtimes and oracles | 17 of 68 | Cascade, frozen cascade, Unique Model and one-shot speedups, 5 seeds | Baseline fidelity and discriminating-power check (development slice) |

| 2026-12-06 | Fermi runtimes and oracles, second attempt (results/dev-2) | 17 of 68 | Same predictors after the missing-runtime fix; SD of per-kernel log ratios | Discriminating-power check |

Kepler, Cypress and Tahiti runtimes were not used to compute any predictor's speedup before the seal.
