# Ideas

## Candidates

1. One-shot control. Train a multiclass MLP on the factor-1 components to predict the oracle factor directly, and compare it with the cascade under the same folds and seeds. Tests whether the per-step coarsened-kernel features carry the gain. Runs on the released data in under a minute.
2. Frozen cascade. Keep the trained cascade but feed it the factor-1 features at every step. A mechanism check for idea 1: if the per-step features matter, freezing them should change predictions and lower speedup.
3. Cross-device transfer. Train the cascade on one GPU and test on another (for example Fermi to Kepler) to measure how device-specific the learned decisions are. Runs on the released data.
4. Non-unimodal curves. Count how many of the 68 speedup curves violate the rise-then-fall shape the cascade assumes, and score a model that evaluates every factor instead of stopping at the first "no".
5. Stronger fixed control. Replace the Unique Model with a nearest-neighbour rule in the 7-component space (copy the oracle factor of the closest training kernel).

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Cummins, Petoumenos, Wang, Leather, "End-to-end Deep Learning of Optimization Heuristics", PACT 2017 (https://github.com/ChrisCummins/paper-end2end-dl), which predicts the factor in one shot but from source tokens with an LSTM, not from the paper's own features. It does not isolate the cascade structure, which is what ideas 1 and 2 do.

## Chosen hypothesis

Ideas 1 and 2 together. Hypothesis: the cascade beats a one-shot classifier that sees only the factor-1 components because it re-reads the components of each coarsened kernel. Mechanism link: the frozen cascade (same trained model, factor-1 components at every step) removes exactly that input. Outcomes that can be told apart on the 51 evaluation cases:
- Mechanism supported: cascade over one-shot geomean ratio CI above 1, and cascade over frozen ratio CI above 1.
- Gain without this mechanism: cascade beats one-shot but not the frozen cascade, so the gain comes from the cascade's stopping rule or labels, not the per-step features.
- No gain: ratio CI below 1 or inside the tie margin.
- Inconclusive: the CI straddles 1 and leaves the margin.
