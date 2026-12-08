# validate

- validate_eval.py <results-dir> <name>: recomputes every row, case, ratio, label and the bootstrap from the released runtimes, without importing src/ or scripts/, then plants 9 corruptions and checks each is rejected. Writes results/<name>-validation.json and refuses to overwrite.
- compare_rerun.py: compares results/eval with results/eval-rerun and writes results/rerun.json.
