# Gap

## Demonstrated

Magni, Dubach and O'Boyle (PACT 2014) predict the OpenCL thread-coarsening factor with a cascade of binary neural-network decisions. At each step the model sees 7 PCA components of static LLVM features of the current, already coarsened kernel, and answers "coarsen further or stop". Over 17 kernels on 4 GPUs (68 cases), leave-one-kernel-out, they report mean speedups over no coarsening of 1.16x (Fermi), 1.11x (Kepler), 1.33x (Cypress) and 1.30x (Tahiti), with the worst case about 5% slower. The control is the single factor with the best average speedup on the training kernels, which slows kernels down on average on both Nvidia GPUs. Assumptions: speedup rises to the best factor and then falls (Figure 2), and features of the coarsened kernel can be computed statically before running it.

## Reproducible here

The runtimes and PCA features for all 68 cases are released (GPL-3.0, paper-end2end-dl at df6fa69), so every predictor can be replayed on a CPU without a GPU. On the Fermi development slice (17 of 68 cases) our scikit-learn reimplementation gives a cascade geomean speedup of 0.872 against 0.829 for the Unique Model (BASELINE_FIDELITY.md). The ordering holds by geomean; the paper's absolute speedup does not reproduce. The later public reimplementation on the same data reports 0.86x on the GTX 480. Raw LLVM features are not released, so feature-level changes cannot be tested; only the 7 components can.

## Weakness

The paper's selling point is that the cascade re-reads the features of each coarsened version, so the delta features (change in instructions, divergence and arithmetic intensity after coarsening) guide each step. The paper never compares the cascade with a model that predicts the factor once from the uncoarsened kernel, so the value of the per-step features is asserted, not measured. Its own failure analysis (mt and mtLocal on AMD) blames those same delta features. The only control is a fixed factor, which uses no kernel features at all.

## Prior work

The paper itself has no one-shot control. The later DeepTune study (Cummins, Petoumenos, Wang, Leather, PACT 2017) predicts the factor in one shot from source tokens and compares with the cascade, but it changes the input representation and the model family at once, so it cannot say whether the gain or loss comes from the cascade structure. No novelty search was run at quick depth (IDEAS.md).

## Outcomes

- Useful: the cascade beats a one-shot classifier on the same 7 factor-1 components, with the kernel bootstrap 95% CI of the geomean ratio above 1, and the frozen-feature cascade loses that gain. This would measure the per-step features' value for the first time.
- Also useful: the one-shot classifier matches or beats the cascade (CI below 1, or inside the tie margin), which would mean the cascade's structure adds cost without measured gain on this data.
- Tie: the CI lies inside the equivalence margin set in PROTOCOL.md.
- Failure: the CI straddles 1 and leaves the margin (inconclusive), or the sealed pipeline cannot run.
