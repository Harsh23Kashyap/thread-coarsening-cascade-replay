import os
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import coarsen  # noqa: E402
import run_eval  # noqa: E402


class Always:
    def __init__(self, answer):
        self.answer = answer

    def predict(self, x):
        return [self.answer]


class FirstFeaturePositive:
    def predict(self, x):
        return [int(x[0][0] > 0)]


def test_cascade_walk_stops_at_first_no():
    X = np.array([[1.0], [1.0], [-1.0], [1.0]])
    cfs = [1, 2, 4, 8]
    assert coarsen.cascade_walk(FirstFeaturePositive(), X, cfs) == 4
    assert coarsen.cascade_walk(FirstFeaturePositive(), X, cfs, frozen=True) == 8
    assert coarsen.cascade_walk(Always(0), X, cfs) == 1
    assert coarsen.cascade_walk(Always(1), X, cfs) == 8


def test_measured_falls_back_below_missing_factor():
    entry = {"runtime": {1: 10.0, 2: 5.0, 4: 4.0, 32: 2.0}}
    assert coarsen.measured(entry, 16) == 4
    assert coarsen.speedup(entry, 16) == pytest.approx(2.5)
    assert coarsen.speedup(entry, 32) == pytest.approx(5.0)


def test_unique_factor_picks_best_mean():
    table = {
        "a": {"cfs": [1, 2, 4], "runtime": {1: 1.0, 2: 0.5, 4: 2.0}},
        "b": {"cfs": [1, 2], "runtime": {1: 1.0, 2: 0.8}},
    }
    assert coarsen.unique_factor(table, ["a", "b"]) == 2


def test_released_data_loads_and_hashes():
    runtimes, oracles = coarsen.load()
    assert len(runtimes) == 89 and len(oracles) == 17
    table = coarsen.kernel_table(runtimes, oracles, "Kepler")
    assert len(table) == 17
    assert 16 not in table["nbody"]["runtime"]


def test_cluster_bootstrap_identity():
    idx = pd.MultiIndex.from_product([["D1", "D2"], ["k1", "k2", "k3"]], names=["device", "kernel"])
    cases = pd.DataFrame({"x": [1.0, 2.0, 1.5, 1.2, 0.9, 1.1]}, index=idx)
    cases["y"] = cases["x"]
    r = coarsen.cluster_bootstrap_ratio(cases, "x", "y", reps=200)
    assert r["ratio"] == pytest.approx(1.0) and r["ci_low"] == pytest.approx(1.0)
    assert r["a_better"] == 0 and r["b_better"] == 0


def test_decide_rules():
    assert run_eval.decide({"ci_low": 1.01, "ci_high": 1.3}) == "a better"
    assert run_eval.decide({"ci_low": 0.7, "ci_high": 0.99}) == "b better"
    assert run_eval.decide({"ci_low": 0.9, "ci_high": 1.1}) == "tie"
    assert run_eval.decide({"ci_low": 0.8, "ci_high": 1.2}) == "inconclusive"


def test_runner_refuses_without_valid_seal(tmp_path):
    seal = os.path.join(PKG, "results", "freeze.json")
    if os.path.exists(seal):
        pytest.skip("sealed package: the runner's seal check is exercised by the real run")
    proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_eval.py"), "test-should-not-exist"],
                          capture_output=True, text=True)
    assert proc.returncode != 0
    assert not os.path.exists(os.path.join(PKG, "results", "test-should-not-exist"))
