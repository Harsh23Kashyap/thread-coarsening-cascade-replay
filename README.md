# Thread-coarsening cascade replay

[Study website](https://harsh23kashyap.github.io/thread-coarsening-cascade-replay/)

An independent replay of Magni, Dubach and O'Boyle, "Automatic Optimization of Thread-Coarsening for Graphics Processors" (PACT 2014), on the runtimes and oracle factors released in https://github.com/ChrisCummins/paper-end2end-dl at commit df6fa69. No GPU was timed; every speedup is read from the released runtimes.

## Question
The paper's cascade picks a coarsening factor by asking, one step at a time, whether to coarsen further, and it re-reads the features of the coarsened kernel at each step. Does that re-reading beat a one-shot classifier trained on the factor-1 features alone?

## Finding
- On 51 kernel and device cases (17 kernels on Kepler, Cypress and Tahiti, 5 seeds), the cascade over one-shot geomean ratio is 1.032, 95% kernel-cluster bootstrap CI 0.903 to 1.224 (10,000 replicates). By the sealed rule this is inconclusive; the target, a lower bound above 1.0, was missed.
- Control: the one-shot classifier uses the same features, training kernels, labels, network size and seeds. Geomean speedups over no coarsening: cascade 0.931, one-shot 0.902.
- The paper's Unique Model baseline has a geomean of 1.031; cascade over Unique Model is 0.903, CI 0.795 to 1.057, also inconclusive.
- Mechanism check: a frozen cascade that reads factor-1 features at every step has a geomean of 0.776; cascade over frozen is 1.200, CI 1.041 to 1.450. This does not count as support under the protocol, because the primary CI includes 1.
- The cascade's per-device geomeans (0.819 Kepler, 0.966 Cypress, 1.020 Tahiti) are below the paper's 1.11x, 1.33x and 1.30x. The setup differs: only 7 PCA feature components are released, the released oracle factors match the paper's Table 5 in 50 of 68 cells, and the network has no inner hyperparameter search. None of these causes was tested on its own.

FINDINGS.md has the full write-up, and CLAIMS.md and claims.json trace every number above to its source file.

## What was reproduced, extended and built
- Reproduced (released-output replay): the cascade and the Unique Model with leave-one-kernel-out training, reimplemented in scikit-learn (src/coarsen.py).
- Extended and measured: the one-shot control and the frozen-cascade mechanism check, under a protocol sealed before the evaluation ran (PROTOCOL.md, results/freeze.json).
- Application (website/): pick any of the 51 cases, compare the cascade with the one-shot classifier, the Unique Model or the frozen cascade, read the factor ladder for that case, and export the case as JSON.

## Install and run
Python 3.12 with uv; Node.js and npm for the site.

```
cd environment && uv sync --frozen && cd ..
git clone https://github.com/ChrisCummins/paper-end2end-dl ../../cache/repos/paper-end2end-dl
git -C ../../cache/repos/paper-end2end-dl checkout df6fa690cbf18bdcab23f26c5832f36884f037b5
environment/.venv/bin/python -B -m pytest -q tests
```

- Validator on the saved evaluation: `environment/.venv/bin/python -B validate/validate_eval.py eval <new-name>` writes results/<new-name>-validation.json (it refuses to overwrite).
- Rerun: `mkdir -p results/<new-dir> && environment/.venv/bin/python -B -W ignore::RuntimeWarning scripts/run_eval.py <new-dir>`, then compare results/<new-dir>/summary.json with results/eval/summary.json.
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1). Set SITE_BASE to the serving path before building if it is not the site root.

## Evidence labels
- released-output replay: every speedup and oracle factor.
- actual local execution: the sealed evaluation (results/eval/, exit 0, 43.8 s).
- locally frozen: PROTOCOL.md and the code it names (results/freeze.json).
- separately implemented local validation: validate/validate_eval.py, 53 of 53 checks, 9 of 9 planted corruptions rejected (results/eval-validation.json).
- clean rerun: results/eval-rerun/, 59 of 59 compared fields with 0 differences (results/rerun.json).
- locally QA checked: the website, 40 of 40 checks (qa/qa-report.json).
- awaiting deployment: the hosted site.

## Limits
- 17 kernels are the independent units; each appears on 3 GPUs, so the 51 cases are not independent. Only a ratio of about 1.19 to 1.35 is detectable at 80% power.
- No kernel was re-timed and no raw feature was re-extracted.
- The result covers these three GPUs and these 17 kernels only.

## Licenses and credits
- Our code and text: MIT (LICENSE).
- Released runtimes and oracle factors: GPL-3.0, from ChrisCummins/paper-end2end-dl. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.
- Paper: Alberto Magni, Christophe Dubach and Michael O'Boyle, PACT 2014.

## Assistance and affiliation
Written by Harsh Kashyap with help from AI coding assistants; every number was produced by the scripts in this repository and checked by the validator. This is an independent study. It is not affiliated with, reviewed or endorsed by the paper's authors or the University of Edinburgh.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
