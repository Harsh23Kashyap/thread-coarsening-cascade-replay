# scripts

- baseline_dev.py <out-name>: the Fermi development slice (17 cases), run before the seal.
- run_eval.py <out-name>: the sealed evaluation on Kepler, Cypress and Tahiti. It exits if results/freeze.json does not match the files on disk and refuses to overwrite an existing rows.csv. Create results/<out-name> first.
