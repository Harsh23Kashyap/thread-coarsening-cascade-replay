"""Compare results/eval with results/eval-rerun under the PROTOCOL.md rerun tolerance; writes results/rerun.json."""
import json
import os

import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B = os.path.join(PKG, "results", "eval"), os.path.join(PKG, "results", "eval-rerun")
PY = "./environment/.venv/bin/python"


def flat(d, prefix=""):
    for k, v in d.items():
        p = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            yield from flat(v, p)
        else:
            yield p, v


def main():
    diffs, compared = [], []
    key = ["device", "kernel", "seed", "method"]
    ra = pd.read_csv(os.path.join(A, "rows.csv")).sort_values(key).reset_index(drop=True)
    rb = pd.read_csv(os.path.join(B, "rows.csv")).sort_values(key).reset_index(drop=True)
    compared.append("rows.csv (1020 rows: keys, cf, oracle_cf, speedup, frac_oracle), exact")
    if not ra.equals(rb):
        diffs.append({"field": "rows.csv", "detail": "rows differ"})
    pa, pb = pd.read_csv(os.path.join(A, "per_case.csv")), pd.read_csv(os.path.join(B, "per_case.csv"))
    compared.append("per_case.csv (51 cases x 4 methods), exact")
    if not pa.equals(pb):
        diffs.append({"field": "per_case.csv", "detail": "cases differ"})
    with open(os.path.join(A, "summary.json")) as fh:
        sa = dict(flat(json.load(fh)))
    with open(os.path.join(B, "summary.json")) as fh:
        sb = dict(flat(json.load(fh)))
    for p in sorted(set(sa) | set(sb)):
        compared.append(f"summary.json:{p}")
        va, vb = sa.get(p), sb.get(p)
        if p == "primary_cascade_vs_oneshot.ratio":
            ok = va is not None and vb is not None and abs(va - vb) <= 0.01
        else:
            ok = va == vb
        if not ok:
            diffs.append({"field": f"summary.json:{p}", "eval": va, "rerun": vb})
    rec = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv from environment/uv.lock, no rebuild); "
                          "PYTHONDONTWRITEBYTECODE=1, python -B, PYTHONHASHSEED=0; fresh output directory results/eval-rerun",
           "commands": [f"mkdir -p {B}",
                        "cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 "
                        f"PYTHONHASHSEED=0 python3 -m prt heavy -- {PY} -B -W ignore::RuntimeWarning "
                        f"{PKG}/scripts/run_eval.py eval-rerun",
                        f"{PY} -B {PKG}/validate/validate_eval.py eval-rerun eval-rerun",
                        f"{PY} -B {PKG}/validate/compare_rerun.py"],
           "methods_rerun": ["cascade", "frozen", "oneshot", "unique"],
           "compared": compared,
           "excluded_fields": ["log.txt timings and heavy-wrapper lines", "progress.jsonl (only completion markers)"],
           "tolerances": {"summary.json:primary_cascade_vs_oneshot.ratio": 0.01,
                          "decision labels": "identical", "all other fields": "exact"},
           "first_attempt": "results/rerun-attempt-1-log.txt: the runner stopped with FileNotFoundError because "
                            "results/eval-rerun did not exist; the directory was created and the run started again "
                            "(no output had been written)",
           "validation": "results/eval-rerun-validation.json",
           "matched": not diffs,
           "differences": diffs}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as fh:
        json.dump(rec, fh, indent=1)
    print(f"matched={rec['matched']} compared {len(compared)} fields, differences {len(diffs)}")


if __name__ == "__main__":
    main()
