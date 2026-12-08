"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import csv
import hashlib
import json
import os
from collections import defaultdict

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RELEASED = os.path.join(PKG, "..", "..", "cache", "repos", "paper-end2end-dl", "data", "case-study-b")
CFS = [1, 2, 4, 8, 16, 32]
DEVICES = ["Kepler", "Cypress", "Tahiti"]
METHODS = ["cascade", "oneshot", "unique", "frozen"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def ladders():
    """Measured speedup over factor 1 at each released factor, per device and kernel."""
    out = defaultdict(dict)
    with open(os.path.join(RELEASED, "pact-2014-runtimes.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    for device in DEVICES:
        by_kernel = defaultdict(dict)
        for r in rows:
            t = r[f"runtime_{device}"]
            if t not in ("", "nan", "NaN"):
                by_kernel[r["kernel"]][int(r["cf"])] = float(t)
        for kernel, times in by_kernel.items():
            out[device][kernel] = {str(cf): times[1] / times[cf] for cf in CFS if cf in times}
    return out


def build():
    validations = sorted(f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json"))
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
        for rel, digest in rec.get("data_inputs", {}).items():
            assert sha256(os.path.join(RELEASED, rel)) == digest, f"released {rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    with open(os.path.join(PKG, "results", "eval", "rows.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    with open(os.path.join(PKG, "results", "eval", "per_case.csv"), newline="") as f:
        per_case = list(csv.DictReader(f))
    lad = ladders()
    picks = defaultdict(lambda: defaultdict(list))
    oracle = {}
    for r in rows:
        key = (r["device"], r["kernel"])
        picks[key][r["method"]].append({"seed": int(r["seed"]), "cf": int(r["cf"]), "speedup": float(r["speedup"])})
        oracle[key] = int(r["oracle_cf"])
    cases = []
    for pc in per_case:
        key = (pc["device"], pc["kernel"])
        cases.append({
            "id": f"{pc['device']}/{pc['kernel']}",
            "device": pc["device"],
            "kernel": pc["kernel"],
            "oracle_cf": oracle[key],
            "ladder": lad[pc["device"]][pc["kernel"]],
            "geomean": {m: float(pc[m]) for m in METHODS},
            "picks": {m: sorted(picks[key][m], key=lambda p: p["seed"]) for m in METHODS},
        })
    cases.sort(key=lambda c: (DEVICES.index(c["device"]), c["kernel"]))
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "source": "results/eval (validated by results/eval-validation.json, matched by results/rerun.json); ladders from the released pact-2014-runtimes.csv",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "case_claim_ids": ["C1", "C2", "C3"],
        "cases": cases,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
