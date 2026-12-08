# Data and licenses

## Data used
- Released thread-coarsening measurements: data/case-study-b/pact-2014-runtimes.csv (sha256 a939931e48a98fab3bf2a76079e9233f16045be39b3046288a228de88329ecaf) and pact-2014-oracles.csv (sha256 34f3ed943494bee8a030c5f8877ebcaa3d39a679154307f841e8c54e113005c1) from https://github.com/ChrisCummins/paper-end2end-dl at commit df6fa690cbf18bdcab23f26c5832f36884f037b5. License: GPL-3.0. They are not copied into this repository; the environment README and codex-tasks.json fetch them into ../../cache/repos/paper-end2end-dl, and src/coarsen.py refuses to run if either sha256 differs.
- Only these two CSVs are read. The repository's pickled models and predictions are never loaded.
- Paper: Magni, Dubach and O'Boyle, PACT 2014, https://doi.org/10.1145/2628071.2628087. Read only; not redistributed.

## Derived files
- results/ (per-row and per-case speedups) and website/public/data.json are computed from the GPL-3.0 runtimes, so they stay under GPL-3.0.

## Our code and text
- MIT (LICENSE): src/, scripts/, tests/, validate/, website/ source and the documents.

## Personal data
- None. The measurements are kernel runtimes; no person is described in the data.

## Third-party notices
- THIRD_PARTY_NOTICES.md lists the data source, the design-review checklist (CC BY 4.0) and the build tools.
