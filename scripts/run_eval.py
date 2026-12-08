"""Sealed evaluation: Kepler, Cypress, Tahiti (51 cases). Checks the seal and writes results/eval/ once."""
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

EVAL_DEVICES = ["Kepler", "Cypress", "Tahiti"]
SEEDS = range(5)
TIE_LOW, TIE_HIGH = 0.87, 1.15
DISCORDANT_FLOOR = 20


def decide(r):
    if r["ci_low"] > 1.0:
        return "a better"
    if r["ci_high"] < 1.0:
        return "b better"
    if TIE_LOW <= r["ci_low"] and r["ci_high"] <= TIE_HIGH:
        return "tie"
    return "inconclusive"


def summarise(df):
    cases = coarsen.per_case(df)
    out = {"per_method": {m: {"geomean": coarsen.geomean(cases[m]), "arith_mean": float(cases[m].mean()),
                              "min": float(cases[m].min())} for m in cases.columns}}
    out["per_device"] = {d: {m: coarsen.geomean(cases.xs(d, level="device")[m]) for m in cases.columns}
                         for d in sorted(set(cases.index.get_level_values("device")))}
    for a, b, key in (("cascade", "oneshot", "primary_cascade_vs_oneshot"),
                      ("cascade", "frozen", "mechanism_cascade_vs_frozen"),
                      ("cascade", "unique", "secondary_cascade_vs_unique")):
        r = coarsen.cluster_bootstrap_ratio(cases, a, b)
        r["decision"] = decide(r)
        r["discordant"] = r["a_better"] + r["b_better"]
        r["discordant_floor_met"] = r["discordant"] >= DISCORDANT_FLOOR
        out[key] = r
    c, f = df[df.method == "cascade"], df[df.method == "frozen"]
    out["frozen_differs_from_cascade"] = int((c.cf.to_numpy() != f.cf.to_numpy()).sum())
    out["frozen_rows"] = int(len(f))
    return cases, out


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    out = os.path.join(PKG, "results", sys.argv[1] if len(sys.argv) > 1 else "eval")
    if os.path.exists(os.path.join(out, "rows.csv")):
        sys.exit(f"{out}/rows.csv exists; refusing to overwrite")
    runtimes, oracles = coarsen.load()
    rows = []
    for device in EVAL_DEVICES:
        table = coarsen.kernel_table(runtimes, oracles, device)
        for seed in SEEDS:
            rows += coarsen.loocv(table, device, seed)
            integrity.append_progress(os.path.join(out, "progress.jsonl"), {"device": device, "seed": seed, "done": True})
    df = pd.DataFrame(rows)
    with integrity.open_new(os.path.join(out, "rows.csv")) as fh:
        df.to_csv(fh, index=False)
    cases, summary = summarise(df)
    summary["sd_log_cascade_over_oneshot"] = float(np.log(cases["cascade"] / cases["oneshot"]).std(ddof=1))
    with integrity.open_new(os.path.join(out, "per_case.csv")) as fh:
        cases.to_csv(fh)
    with integrity.open_new(os.path.join(out, "summary.json")) as fh:
        json.dump(summary, fh, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
