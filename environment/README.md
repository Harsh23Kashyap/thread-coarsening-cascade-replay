# Environment

Python 3.12 with numpy, pandas, scikit-learn, scipy and pytest, pinned in pyproject.toml and locked in uv.lock. CPU only; no GPU, no network after setup.

Fresh machine:

```
cd environment
uv sync --frozen
cd ..
git clone https://github.com/ChrisCummins/paper-end2end-dl ../../cache/repos/paper-end2end-dl
git -C ../../cache/repos/paper-end2end-dl checkout df6fa690cbf18bdcab23f26c5832f36884f037b5
environment/.venv/bin/python -m pytest -q tests
```

The data path is fixed in src/coarsen.py (DATA_DIR) relative to this package; coarsen.load() refuses to run if the sha256 of either CSV differs from SOURCES.md. Only the two CSVs in data/case-study-b are read. The pickled models and predictions in that repository are never loaded.

Runs:
- Development slice (Fermi, already done): `environment/.venv/bin/python scripts/baseline_dev.py <out-dir-name>`
- Sealed evaluation (Kepler, Cypress, Tahiti): `environment/.venv/bin/python -W ignore::RuntimeWarning scripts/run_eval.py`. It exits if results/freeze.json does not match the files on disk, and it never overwrites an existing results directory.

The RuntimeWarning filter hides "overflow encountered in matmul" warnings from numpy's Accelerate backend on this Mac during MLP fitting; the first development attempt shows them in results/dev/log.txt and the results did not contain NaN or infinite speedups apart from the missing-runtime case explained in BASELINE_FIDELITY.md.
