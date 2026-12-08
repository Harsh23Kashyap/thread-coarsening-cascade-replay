"""Independent validator for results/eval (and a rerun comparison).

Built from PROTOCOL.md and the released data only; it does not import src/ or scripts/.
Usage: python validate/validate_eval.py [results_subdir] [record_name]
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "..", "..", "cache", "repos", "paper-end2end-dl", "data", "case-study-b")
DATA_SHA = {
    "pact-2014-runtimes.csv": "a939931e48a98fab3bf2a76079e9233f16045be39b3046288a228de88329ecaf",
    "pact-2014-oracles.csv": "34f3ed943494bee8a030c5f8877ebcaa3d39a679154307f841e8c54e113005c1",
}
DEVICES = ["Kepler", "Cypress", "Tahiti"]
SEEDS = [0, 1, 2, 3, 4]
METHODS = ["cascade", "frozen", "oneshot", "unique"]
PAIRS = {"primary_cascade_vs_oneshot": ("cascade", "oneshot"),
         "mechanism_cascade_vs_frozen": ("cascade", "frozen"),
         "secondary_cascade_vs_unique": ("cascade", "unique")}
TOL = 1e-9
CI_TOL = 1e-6


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_data():
    for name, digest in DATA_SHA.items():
        if sha(os.path.join(DATA, name)) != digest:
            raise SystemExit(f"data hash mismatch: {name}")
    rt = pd.read_csv(os.path.join(DATA, "pact-2014-runtimes.csv"), usecols=lambda c: not c in ("src", "seq"))
    orc = pd.read_csv(os.path.join(DATA, "pact-2014-oracles.csv"))
    return rt, orc


def geomean(x):
    return float(np.exp(np.mean(np.log(np.asarray(x, float)))))


def bootstrap(logr_by_kernel, reps=10000, seed=0):
    """Kernel-cluster bootstrap as written in PROTOCOL.md: resample 17 kernels with replacement."""
    kernels = sorted(logr_by_kernel)
    rng = np.random.default_rng(seed)
    stats = np.empty(reps)
    for i in range(reps):
        pick = rng.integers(0, len(kernels), len(kernels))
        stats[i] = np.mean(np.concatenate([logr_by_kernel[kernels[j]] for j in pick]))
    return float(np.exp(np.percentile(stats, 2.5))), float(np.exp(np.percentile(stats, 97.5)))


def decide(lo, hi):
    if lo > 1.0:
        return "a better"
    if hi < 1.0:
        return "b better"
    if 0.87 <= lo and hi <= 1.15:
        return "tie"
    return "inconclusive"


def check(rows, per_case, summary, rt, orc, do_bootstrap=True):
    """Return (checks, recomputed). rows/per_case are DataFrames, summary a dict."""
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    rec = {}
    # identities and splits
    add("row count 3 devices x 17 kernels x 5 seeds x 4 methods = 1020", len(rows) == 1020, len(rows))
    keys = rows[["device", "kernel", "seed", "method"]]
    add("unique (device, kernel, seed, method) keys", not keys.duplicated().any(), int(keys.duplicated().sum()))
    add("devices are the evaluation cohort only (no Fermi)", sorted(set(rows.device)) == sorted(DEVICES),
        sorted(set(rows.device)))
    kernels = sorted(set(rt.kernel))
    add("17 released kernels, each present", sorted(set(rows.kernel)) == kernels and len(kernels) == 17,
        len(set(rows.kernel)))
    add("seeds 0 to 4", sorted(set(rows.seed)) == SEEDS, sorted(set(rows.seed)))
    add("methods", sorted(set(rows.method)) == sorted(METHODS), sorted(set(rows.method)))
    full = pd.MultiIndex.from_product([DEVICES, kernels, SEEDS, METHODS])
    have = pd.MultiIndex.from_frame(keys)
    add("full factorial membership", have.sort_values().equals(full.sort_values()), "")
    if not passed(out):
        return out, rec  # later checks assume the cohort structure

    # row-level recomputation from the released runtimes
    bad_cf = bad_oracle = bad_s = bad_frac = 0
    for r in rows.itertuples():
        k = rt[rt.kernel == r.kernel].sort_values("cf")
        times = {int(c): float(t) for c, t in zip(k.cf, k[f"runtime_{r.device}"]) if not math.isnan(t)}
        if r.cf not in times:
            bad_cf += 1
            continue
        ocf = int(orc.loc[orc.kernel == r.kernel, f"cf_{r.device}"].iloc[0])
        if ocf != r.oracle_cf:
            bad_oracle += 1
        s = times[1] / times[r.cf]
        if abs(s - r.speedup) > TOL * max(1, s):
            bad_s += 1
        om = max(c for c in times if c <= ocf)
        if abs(s / (times[1] / times[om]) - r.frac_oracle) > TOL:
            bad_frac += 1
    add("every chosen factor has a released runtime", bad_cf == 0, bad_cf)
    add("oracle factor matches the released oracle file", bad_oracle == 0, bad_oracle)
    add("speedup = runtime(cf 1) / runtime(cf), all rows", bad_s == 0, bad_s)
    add("frac_oracle = speedup / oracle speedup, all rows", bad_frac == 0, bad_frac)

    # per-case geomean over seeds
    pc = rows.groupby(["device", "kernel", "method"])["speedup"].apply(geomean).unstack("method")
    given = per_case.set_index(["device", "kernel"])[METHODS].sort_index()
    pc = pc[METHODS].sort_index()
    same_index = list(pc.index) == list(given.index)
    add("per_case.csv has the 51 cases", same_index and len(given) == 51, len(given))
    if same_index:
        diff = float(np.abs(pc.to_numpy() - given.to_numpy()).max())
        add("per_case.csv = geomean over 5 seeds of rows.csv", diff < TOL, diff)
    # summary statistics
    for m in METHODS:
        g = summary["per_method"][m]
        ok = (abs(geomean(pc[m]) - g["geomean"]) < TOL and abs(pc[m].mean() - g["arith_mean"]) < TOL
              and abs(pc[m].min() - g["min"]) < TOL)
        add(f"per_method {m} geomean, arith mean, min", ok, round(geomean(pc[m]), 6))
        for d in DEVICES:
            add(f"per_device {d} {m}", abs(geomean(pc.xs(d, level="device")[m]) - summary["per_device"][d][m]) < TOL)
    for key, (a, b) in PAIRS.items():
        s = summary[key]
        logr = np.log(pc[a] / pc[b])
        ratio = float(np.exp(logr.mean()))
        ab, bb = int((logr > 1e-12).sum()), int((logr < -1e-12).sum())
        rec[key] = {"ratio": ratio, "a_better": ab, "b_better": bb, "discordant": ab + bb}
        add(f"{key} ratio", abs(ratio - s["ratio"]) < TOL, ratio)
        add(f"{key} counts (a better, b better, discordant, floor 20)",
            (ab, bb, ab + bb, ab + bb >= 20) == (s["a_better"], s["b_better"], s["discordant"], s["discordant_floor_met"]),
            (ab, bb))
        add(f"{key} n_cases 51, n_kernels 17", (s["n_cases"], s["n_kernels"]) == (51, 17))
        add(f"{key} decision label follows its CI", decide(s["ci_low"], s["ci_high"]) == s["decision"], s["decision"])
        add(f"{key} CI brackets ratio", s["ci_low"] <= s["ratio"] <= s["ci_high"])
        if do_bootstrap:
            lo, hi = bootstrap({k: logr.xs(k, level="kernel").to_numpy() for k in kernels})
            rec[key].update({"ci_low": lo, "ci_high": hi, "decision": decide(lo, hi)})
            add(f"{key} CI recomputed (10,000 kernel resamples, seed 0)",
                abs(lo - s["ci_low"]) < CI_TOL and abs(hi - s["ci_high"]) < CI_TOL, (round(lo, 6), round(hi, 6)))
            add(f"{key} decision recomputed", decide(lo, hi) == s["decision"], decide(lo, hi))
    c = rows[rows.method == "cascade"].set_index(["device", "kernel", "seed"]).sort_index()
    f = rows[rows.method == "frozen"].set_index(["device", "kernel", "seed"]).sort_index()
    nd = int((c.cf != f.cf).sum())
    rec["frozen_differs_from_cascade"] = nd
    add("frozen differs from cascade (of 255 seed rows)",
        nd == summary["frozen_differs_from_cascade"] and len(f) == 255 == summary["frozen_rows"], nd)
    sd = float(np.log(pc["cascade"] / pc["oneshot"]).std(ddof=1))
    add("SD of per-case log ratio cascade over oneshot", abs(sd - summary["sd_log_cascade_over_oneshot"]) < TOL, sd)
    rec["sd_log_cascade_over_oneshot"] = sd
    rec["primary_endpoint"] = rec["primary_cascade_vs_oneshot"]["ratio"]
    return out, rec


def passed(checks):
    return all(c["ok"] for c in checks)


def corruptions(rows, per_case, summary, rt, orc):
    tests = []

    def run(name, r, p, s):
        ch, _ = check(r, p, s, rt, orc, do_bootstrap=False)
        tests.append({"name": name, "rejected": not passed(ch),
                      "failed_checks": [c["name"] for c in ch if not c["ok"]][:4]})

    r = rows.copy()
    r["speedup"] = r["speedup"].sample(frac=1, random_state=1).to_numpy()
    run("reorder: speedup column permuted against its keys", r, per_case, summary)
    p = per_case.copy()
    p.loc[[0, 1], "cascade"] = p.loc[[1, 0], "cascade"].to_numpy()
    run("reorder: two cases' cascade scores swapped in per_case.csv", rows, p, summary)
    r = rows.copy()
    r.loc[0, "speedup"] *= 1.05
    run("score change: one row speedup x 1.05", r, per_case, summary)
    s = copy.deepcopy(summary)
    s["primary_cascade_vs_oneshot"]["ratio"] += 0.01
    run("score change: primary ratio + 0.01 in summary.json", rows, per_case, s)
    r = rows[~((rows.kernel == rows.kernel.iloc[0]) & (rows.device == "Tahiti"))]
    run("membership change: one Tahiti kernel dropped", r.reset_index(drop=True), per_case, summary)
    r = rows.copy()
    r.loc[r.device == "Kepler", "device"] = "Fermi"
    run("membership change: Kepler rows relabelled as the development device", r, per_case, summary)
    s = copy.deepcopy(summary)
    s["primary_cascade_vs_oneshot"]["decision"] = "a better"
    run("label flip: primary decision inconclusive to a better", rows, per_case, s)
    r = rows.copy()
    key = ["device", "kernel", "seed"]
    both = r[r.method == "cascade"].merge(r[r.method == "oneshot"].reset_index(), on=key, suffixes=("_c", "_o"))
    pick = both[both.speedup_c != both.speedup_o].iloc[0]
    i = r.index[(r.method == "cascade") & (r.device == pick.device) & (r.kernel == pick.kernel)
                & (r.seed == pick.seed)][0]
    j = int(pick["index"])
    r.loc[i, "method"], r.loc[j, "method"] = "oneshot", "cascade"
    run("label flip: cascade and oneshot method labels swapped on two rows", r, per_case, summary)
    r = rows.copy()
    r.loc[0, "oracle_cf"] = 32 if r.loc[0, "oracle_cf"] != 32 else 1
    run("label flip: one oracle factor changed", r, per_case, summary)
    return tests


def main():
    sub = sys.argv[1] if len(sys.argv) > 1 else "eval"
    name = sys.argv[2] if len(sys.argv) > 2 else sub
    d = os.path.join(PKG, "results", sub)
    paths = {f"results/{sub}/{n}": os.path.join(d, n) for n in ("rows.csv", "per_case.csv", "summary.json")}
    rt, orc = load_data()
    rows = pd.read_csv(paths[f"results/{sub}/rows.csv"])
    per_case = pd.read_csv(paths[f"results/{sub}/per_case.csv"])
    with open(paths[f"results/{sub}/summary.json"]) as fh:
        summary = json.load(fh)
    checks, rec = check(rows, per_case, summary, rt, orc)
    checks.insert(0, {"name": "released data sha256 match FEASIBILITY.md", "ok": True, "detail": "2 of 2"})
    tests = corruptions(rows, per_case, summary, rt, orc)
    record = {"validator": "validate/validate_eval.py",
              "inputs": {k: sha(v) for k, v in paths.items()},
              "data_inputs": DATA_SHA,
              "passed": passed(checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests, "recomputed": rec}
    target = os.path.join(PKG, "results", f"{name}-validation.json")
    with open(target, "x") as fh:
        json.dump(record, fh, indent=1)
    n_ok = sum(c["ok"] for c in checks)
    n_rej = sum(t["rejected"] for t in tests)
    print(f"{target}: passed={record['passed']} checks {n_ok}/{len(checks)} corruptions rejected {n_rej}/{len(tests)}")


if __name__ == "__main__":
    main()
