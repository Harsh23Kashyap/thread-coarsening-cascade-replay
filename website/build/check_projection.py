"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import build  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    shipped = json.load(open(DIST))
    fresh = build()
    problems = []
    for key in sorted(set(shipped) | set(fresh)):
        if shipped.get(key) != fresh.get(key):
            problems.append(f"field {key} differs from a fresh projection of claims.json and results/")
    for case in shipped.get("cases", []):
        for method, picks in case["picks"].items():
            for p in picks:
                cf = p["cf"]
                ladder = case["ladder"]
                while str(cf) not in ladder and cf > 1:
                    cf //= 2
                if abs(ladder[str(cf)] - p["speedup"]) > 1e-9:
                    problems.append(f"{case['id']} {method} seed {p['seed']}: speedup {p['speedup']} != ladder {ladder[str(cf)]}")
    if len(shipped.get("cases", [])) != 51:
        problems.append(f"expected 51 cases, found {len(shipped.get('cases', []))}")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(shipped.get('cases', []))} cases)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
