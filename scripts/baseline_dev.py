"""Development-slice baseline: Fermi only, before the seal. Writes results/dev/ once."""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import coarsen  # noqa: E402
from prt import integrity  # noqa: E402

DEV_DEVICE = "Fermi"
SEEDS = range(5)


def main():
    out = os.path.join(PKG, "results", sys.argv[1] if len(sys.argv) > 1 else "dev")
    if os.path.exists(os.path.join(out, "rows.csv")):
        sys.exit(f"{out}/rows.csv exists; refusing to overwrite")
    runtimes, oracles = coarsen.load()
    table = coarsen.kernel_table(runtimes, oracles, DEV_DEVICE)
    rows = []
    for seed in SEEDS:
        rows += coarsen.loocv(table, DEV_DEVICE, seed)
        integrity.append_progress(os.path.join(out, "progress.jsonl"), {"device": DEV_DEVICE, "seed": seed, "done": True})
    df = pd.DataFrame(rows)
    with integrity.open_new(os.path.join(out, "rows.csv")) as f:
        df.to_csv(f, index=False)
    cases = coarsen.per_case(df)
    summary = {m: {"geomean": coarsen.geomean(cases[m]), "arith_mean": float(cases[m].mean()),
                   "min": float(cases[m].min())} for m in cases.columns}
    summary["cascade_vs_unique"] = coarsen.cluster_bootstrap_ratio(cases, "cascade", "unique")
    summary["cascade_vs_oneshot"] = coarsen.cluster_bootstrap_ratio(cases, "cascade", "oneshot")
    for a, b in (("cascade", "unique"), ("cascade", "oneshot")):
        summary[f"sd_log_{a}_over_{b}"] = float(np.log(cases[a] / cases[b]).std(ddof=1))
    summary["frozen_differs_from_cascade"] = int(
        (df[df.method == "cascade"].cf.to_numpy() != df[df.method == "frozen"].cf.to_numpy()).sum())
    summary["frozen_rows"] = int((df.method == "frozen").sum())
    with integrity.open_new(os.path.join(out, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    with integrity.open_new(os.path.join(out, "per_case.csv")) as f:
        cases.to_csv(f)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
