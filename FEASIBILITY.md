# Feasibility

Checked 2026-12-06 on this laptop: macOS 26.7.3 (sw_vers), arm64, 14 cores, CPU only.

## Tools and versions
- uv 0.11.31 (Homebrew), CPython 3.12.13 chosen by uv.
- numpy 2.2.6, pandas 2.2.3, scikit-learn 1.6.1, scipy 1.15.3, pytest 8.3.5 (pyproject.toml pins; full resolution of 16 packages in uv.lock).

## Install commands actually used
```
cd environment
uv lock
uv sync
```
uv lock resolved 16 packages in 121 ms; uv sync installed them in about 1.6 s from the shared wheel cache.

## Lockfiles and pinned inputs
- environment/uv.lock, sha256 a207eff2f2e87539f13b5b33357ca59e8fb9f9b291def7e3d6cb69f77675c2b5
- environment/pyproject.toml, sha256 4833f15b871308c0d34578cdaab2a50f13bd06f83b670b806209693d7490e6dc
- Data: ChrisCummins/paper-end2end-dl at df6fa690cbf18bdcab23f26c5832f36884f037b5 (GPL-3.0), data/case-study-b/pact-2014-runtimes.csv sha256 a939931e48a98fab3bf2a76079e9233f16045be39b3046288a228de88329ecaf and pact-2014-oracles.csv sha256 34f3ed943494bee8a030c5f8877ebcaa3d39a679154307f841e8c54e113005c1, kept in the shared cache and checked by src/coarsen.py on every load.

## Preflight results
- Unit tests: 7 of 7 passed (environment/.venv/bin/python -m pytest -q tests, 2.6 s).
- Data: 89 runtime rows and 17 oracle rows load; nbody has no runtime at factor 16 on Fermi and Kepler (2 missing cells of 356).
- Timing: the Fermi development slice (17 kernels, 5 seeds, 4 predictors, 85 cascade fits and 85 one-shot fits) took 24.1 s and 18.4 s in two runs through prt heavy. The sealed evaluation is 3 devices of the same size, so about 1 minute is expected.
- No GPU is needed: runtimes are replayed from the released measurements.
- Disk: the .venv is the only sizeable item in the package; the data stays in the shared cache.

## Limits
- The hyperparameter grid of the public reimplementation (48 settings x 16 inner folds) is not run; one fixed setting (64 hidden units, max_iter 1000) is used for every predictor.
- Raw LLVM features are not released, so only the 7 PCA components are available.
