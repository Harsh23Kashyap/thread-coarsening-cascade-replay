# Paper selection: Michael O'Boyle, Edinburgh

Speed-first rule (1 Dec): at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 failed on authorship, candidate 2 passed, so no more were looked at.

## Candidate 1: End-to-end Deep Learning of Optimization Heuristics (DeepTune)
- Venue and year: PACT 2017.
- Authors (from the PDF title block): Chris Cummins, Pavlos Petoumenos (Edinburgh), Zheng Wang (Lancaster), Hugh Leather (Edinburgh). Michael O'Boyle is not an author.
- Open access: https://github.com/ChrisCummins/paper-end2end-dl/raw/master/paper.pdf
- Code: https://github.com/ChrisCummins/paper-end2end-dl at df6fa690cbf18bdcab23f26c5832f36884f037b5, GPL-3.0 (LICENSE file read).
- Gate: fails authorship. Not scored.

## Candidate 2: Automatic Optimization of Thread-Coarsening for Graphics Processors
- Venue and year: PACT 2014, pp. 455-466, DOI 10.1145/2628071.2628087.
- Authors (from the PDF title block): Alberto Magni, Christophe Dubach, Michael O'Boyle, all School of Informatics, University of Edinburgh. O'Boyle is last (senior) author, 3 of 3.
- Open access: Edinburgh Research Explorer accepted version, https://www.research.ed.ac.uk/files/19958629/magni14pact.pdf (Cloudflare blocks scripts; the copy used is the Wayback Machine capture of 2022-11-27). Copyright retained by the authors; read only, not redistributed.
- Code: the paper releases no code. A later public reimplementation of its cascade model sits in the DeepTune repository above (notebook code/Case Study B.ipynb, class Magni), GPL-3.0. It uses scikit-learn MLPClassifier.
- Data: data/case-study-b/pact-2014-runtimes.csv (89 rows: 17 kernels, coarsening factors 1 to 32, seven precomputed PCA features, runtimes on Fermi, Kepler, Cypress, Tahiti) and pact-2014-oracles.csv (17 rows), in the same GPL-3.0 repository. There is no separate data license file, so the repository LICENSE is the only grant.
- Feasibility gate:
  - authorship: pass
  - access: pass (archived accepted version)
  - artifact: pass, pip only (scikit-learn, numpy, pandas); I will rewrite the notebook path in my own code, because the notebook imports CLgen and Keras, which the Magni path does not need
  - data: pass, public CSVs, 0.22 MB
  - compute fit: pass on estimate, not timed. CPU only, no GPU. The notebook's full grid is 48 MLP settings x 16 inner folds x 68 outer folds, about 52,000 fits on about 80 rows each. A reduced grid, or a fixed setting, keeps one run well under 15 minutes.
  - scale: the paper's full scale is 17 kernels x 4 devices = 68 cases, and that scale runs here. Runtimes are replayed from the released measurements; no GPU is timed.
- Fidelity caveat found while checking: the released oracle coarsening factors match the "Best" column of Table 5 in 50 of 68 cells, and 18 differ. Per-kernel speedups may therefore not match Figure 10 exactly. The replication target is the paper's comparison (cascade NN against the single best average factor, and no large slowdowns), not the exact bars.
- Substance scores:

| Criterion | Max | Score |
|---|---|---|
| Scientific value | 30 | 21 |
| Centrality to O'Boyle's work | 25 | 22 |
| Headroom for a follow-up | 20 | 14 |
| Scale invariance | 15 | 13 |
| Application and fit | 10 | 8 |
| Total | 100 | 78 |

## Chosen paper
Chosen paper: Automatic Optimization of Thread-Coarsening for Graphics Processors (Magni, Dubach, O'Boyle, PACT 2014). It is the first candidate with O'Boyle as an author that passes the gate. It is on a released compiler-optimisation dataset, runs on scikit-learn, and fits in minutes on a CPU at the paper's full 68-case scale.
