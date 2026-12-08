"""Check a case export from the site against the shipped data.json and claims.json.

Usage: python3 website/tools/check_export.py <export.json>   (run from the package folder)
Exit 0 when every field ties back to the data the page loaded; exit 1 with the reasons otherwise.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PKG = os.path.dirname(SITE)


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no data.json in website/dist or website/public")


def close(a, b):
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def check(exp, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data["data_sha256"]:
        problems.append("shipped data.json does not match its own data_sha256")
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the shipped data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for cid in exp.get("claim_ids", []):
        if cid not in known:
            problems.append(f"claim id {cid} not in claims.json")
    if not exp.get("claim_ids"):
        problems.append("no claim ids")
    case = next((c for c in data["cases"] if c["id"] == exp.get("case_id")), None)
    if case is None:
        return problems + [f"case {exp.get('case_id')} not in data"]
    other = exp.get("compared_with")
    if other not in ("oneshot", "unique", "frozen"):
        return problems + [f"compared_with {other} is not a known predictor"]
    if exp.get("oracle_cf") != case["oracle_cf"]:
        problems.append("oracle_cf differs")
    if exp.get("ladder") != case["ladder"]:
        problems.append("ladder differs")
    for m in ("cascade", other):
        if exp["picks"].get(m) != case["picks"][m]:
            problems.append(f"picks for {m} differ")
        if not close(exp["geomean"][m], case["geomean"][m]):
            problems.append(f"geomean for {m} differs")
        recomputed = math.exp(sum(math.log(p["speedup"]) for p in case["picks"][m]) / len(case["picks"][m]))
        if not math.isclose(recomputed, case["geomean"][m], rel_tol=1e-6):
            problems.append(f"geomean for {m} does not match its seed rows")
    if not close(exp["ratio_cascade_over_other"], case["geomean"]["cascade"] / case["geomean"][other]):
        problems.append("ratio does not recompute")
    return problems


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    exp = json.load(open(sys.argv[1]))
    problems = check(exp, load_data())
    for p in problems:
        print("FAIL", p)
    if not problems:
        print(f"PASS export {exp['case_id']} against {exp['compared_with']}: ratio {exp['ratio_cascade_over_other']:.3f}, data {exp['data_sha256'][:12]}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
