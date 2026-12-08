"""Thread-coarsening factor prediction on the released PACT 2014 measurements.

Reimplements three predictors under leave-one-kernel-out cross-validation:
cascade (Magni, Dubach, O'Boyle 2014), unique factor (the paper's baseline)
and a one-shot classifier that sees only the uncoarsened kernel's features.
"""
import hashlib
import os
import warnings

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPClassifier

warnings.filterwarnings("ignore", category=ConvergenceWarning)

CFS = [1, 2, 4, 8, 16, 32]
DEVICES = ["Fermi", "Kepler", "Cypress", "Tahiti"]
FEATURES = [f"PCA{i}" for i in range(1, 8)]
DATA_DIR = os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "cache", "repos", "paper-end2end-dl", "data", "case-study-b"
)
SHA256 = {
    "pact-2014-runtimes.csv": "a939931e48a98fab3bf2a76079e9233f16045be39b3046288a228de88329ecaf",
    "pact-2014-oracles.csv": "34f3ed943494bee8a030c5f8877ebcaa3d39a679154307f841e8c54e113005c1",
}
HIDDEN = (64,)
MAX_ITER = 1000


def load(data_dir=DATA_DIR):
    for name, digest in SHA256.items():
        with open(os.path.join(data_dir, name), "rb") as f:
            got = hashlib.sha256(f.read()).hexdigest()
        if got != digest:
            raise ValueError(f"{name}: sha256 {got} != {digest}")
    runtimes = pd.read_csv(os.path.join(data_dir, "pact-2014-runtimes.csv"))
    oracles = pd.read_csv(os.path.join(data_dir, "pact-2014-oracles.csv"))
    return runtimes, oracles


def kernel_table(runtimes, oracles, device):
    """Per kernel: features per available factor, runtimes per factor, oracle factor."""
    out = {}
    for kernel in sorted(set(runtimes["kernel"])):
        rows = runtimes[runtimes["kernel"] == kernel].sort_values("cf")
        cfs = [int(c) for c in rows["cf"]]
        assert cfs == CFS[: len(cfs)], (kernel, cfs)
        oracle_cf = int(oracles.loc[oracles["kernel"] == kernel, f"cf_{device}"].iloc[0])
        out[kernel] = {
            "cfs": cfs,
            "X": rows[FEATURES].to_numpy(float),
            "runtime": {c: t for c, t in zip(cfs, rows[f"runtime_{device}"].astype(float)) if not np.isnan(t)},
            "oracle": oracle_cf,
        }
    return out


def _mlp(seed):
    return MLPClassifier(hidden_layer_sizes=HIDDEN, max_iter=MAX_ITER, random_state=seed, shuffle=True)


def cascade_fit(table, train, seed):
    X = np.concatenate([table[k]["X"] for k in train])
    y = np.concatenate([[1 if c < table[k]["oracle"] else 0 for c in table[k]["cfs"]] for k in train])
    return _mlp(seed).fit(X, y)


def cascade_walk(model, X, cfs, frozen=False):
    """Coarsen while the classifier says so. frozen=True reuses the factor-1 features at every step."""
    for i in range(len(cfs)):
        x = X[0] if frozen else X[i]
        if not model.predict(x.reshape(1, -1))[0]:
            return cfs[i]
    return cfs[-1]


def unique_factor(table, train):
    """Factor with the best arithmetic mean speedup over the training kernels, capped per kernel."""
    best, best_mean = 1, -1.0
    for cf in CFS:
        s = [speedup(table[k], cap(cf, table[k]["cfs"])) for k in train]
        if np.mean(s) > best_mean:
            best, best_mean = cf, float(np.mean(s))
    return best


def oneshot_fit(table, train, seed):
    X = np.stack([table[k]["X"][0] for k in train])
    y = np.array([table[k]["oracle"] for k in train])
    if len(set(y)) == 1:
        return int(y[0])
    return _mlp(seed).fit(X, y)


def oneshot_predict(model, X):
    if isinstance(model, int):
        return model
    return int(model.predict(X[0].reshape(1, -1))[0])


def cap(cf, cfs):
    return min(cf, cfs[-1])


def measured(entry, cf):
    """Largest factor at or below cf with a released runtime (nbody at factor 16 has none on Fermi and Kepler)."""
    return max(c for c in entry["runtime"] if c <= cf)


def speedup(entry, cf):
    return entry["runtime"][1] / entry["runtime"][measured(entry, cf)]


def loocv(table, device, seed, methods=("cascade", "frozen", "unique", "oneshot")):
    """One row per (kernel, method): predicted factor, speedup over factor 1, fraction of oracle speedup."""
    kernels = sorted(table)
    rows = []
    for test in kernels:
        train = [k for k in kernels if k != test]
        e = table[test]
        preds = {}
        if "cascade" in methods or "frozen" in methods:
            m = cascade_fit(table, train, seed)
            if "cascade" in methods:
                preds["cascade"] = cascade_walk(m, e["X"], e["cfs"])
            if "frozen" in methods:
                preds["frozen"] = cascade_walk(m, e["X"], e["cfs"], frozen=True)
        if "unique" in methods:
            preds["unique"] = cap(unique_factor(table, train), e["cfs"])
        if "oneshot" in methods:
            preds["oneshot"] = cap(oneshot_predict(oneshot_fit(table, train, seed), e["X"]), e["cfs"])
        oracle_s = speedup(e, e["oracle"])
        for method, cf in preds.items():
            cf = measured(e, cf)
            s = speedup(e, cf)
            rows.append({"device": device, "kernel": test, "seed": seed, "method": method,
                         "cf": int(cf), "oracle_cf": e["oracle"], "speedup": s, "frac_oracle": s / oracle_s})
    return rows


def geomean(x):
    x = np.asarray(x, float)
    return float(np.exp(np.mean(np.log(x))))


def per_case(df):
    """Geometric mean over seeds for each (device, kernel, method)."""
    g = df.groupby(["device", "kernel", "method"])["speedup"].apply(lambda s: geomean(s.to_numpy()))
    return g.unstack("method")


def cluster_bootstrap_ratio(cases, a, b, reps=10000, seed=0):
    """Geomean of a/b over cases with a 95% CI from resampling kernels (all devices of a kernel move together)."""
    logr = np.log(cases[a] / cases[b])
    kernels = sorted(set(cases.index.get_level_values("kernel")))
    by_kernel = {k: logr.xs(k, level="kernel").to_numpy() for k in kernels}
    rng = np.random.default_rng(seed)
    stats = []
    for _ in range(reps):
        pick = rng.choice(len(kernels), size=len(kernels), replace=True)
        stats.append(np.mean(np.concatenate([by_kernel[kernels[i]] for i in pick])))
    lo, hi = np.percentile(stats, [2.5, 97.5])
    return {"ratio": float(np.exp(logr.mean())), "ci_low": float(np.exp(lo)), "ci_high": float(np.exp(hi)),
            "n_cases": int(len(logr)), "n_kernels": len(kernels),
            "a_better": int((logr > 1e-12).sum()), "b_better": int((logr < -1e-12).sum())}
