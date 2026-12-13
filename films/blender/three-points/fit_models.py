"""Refit the teaching models and export the numbers used in the Blender film's charts."""

import json
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np
import openpyxl
from scipy.spatial import ConvexHull
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
FILM = ROOT.parents[1] / "three-points"
sys.path.insert(0, str(ROOT.parents[2] / "scripts"))
from column_units import SPLITS, celsius, gas_flow


def fit_network(features, y, n, reference):
    """Match the training-only scaling in the film and check every holdout prediction."""
    k = features.shape[1]
    scale = StandardScaler().fit(y[:n, None])
    inputs = StandardScaler().fit(features[:n])
    model = MLPRegressor(
        hidden_layer_sizes=(5,),
        activation="tanh",
        solver="lbfgs",
        alpha=0.1,
        tol=1e-6,
        max_iter=2000,
        random_state=42,
    )
    model.fit(inputs.transform(features[:n]), scale.transform(y[:n, None]).ravel())

    def predict(values):
        raw = model.predict(inputs.transform(values))
        return scale.inverse_transform(raw[:, None]).ravel()

    # Fold the two standardizations into the coefficients for canvas evaluation.
    weights = model.coefs_[0] / inputs.scale_[:, None]
    bias = model.intercepts_[0] - inputs.mean_ @ weights
    output = model.coefs_[1].ravel() * scale.scale_[0]
    offset = (model.intercepts_[1] * scale.scale_ + scale.mean_).item()
    fitted = np.tanh(features @ weights + bias) @ output + offset
    np.testing.assert_allclose(fitted, predict(features), atol=1e-10, rtol=0)
    np.testing.assert_allclose(fitted[n:], reference, atol=0.01, rtol=0)
    network = {
        "weights": weights.tolist(),
        "bias": bias.tolist(),
        "output": output.tolist(),
        "offset": offset,
    }
    print(k, "inputs, holdout RMSE", np.sqrt(np.mean((fitted[n:] - y[n:]) ** 2)))
    return network, predict


def fit():
    book = FILM / "research/distillation_tower_noise_paper.xlsx"
    rows = openpyxl.load_workbook(book, read_only=True, data_only=True).active.values
    names = next(rows)
    records = list(rows)
    assert len(records) == 253 and all(a[0] < b[0] for a, b in pairwise(records))

    def column(name):
        index = names.index(name)
        return np.array([r[index] for r in records], dtype=float)

    temp = celsius(column("Temp1")).round(5)
    flow = gas_flow(column("FlowC1")).round(5)
    observed = column("yield").round(5)
    # The editor already has these arrays. Check order and units before indexing them.
    film = json.loads((FILM / "source/graph/res.json").read_text())
    for key, values in zip("tfy", (temp, flow, observed)):
        np.testing.assert_array_equal(values, film[key])

    # Same four leaves as research/check_case.py, including three boundary records.
    warm, low, high = SPLITS
    leaf = np.select([temp >= warm, flow < low, flow < high], [0, 1, 2], default=3)
    means = np.bincount(leaf, weights=observed) / np.bincount(leaf)
    np.testing.assert_array_equal(means.round(2), [67.37, 69.03, 70.65, 69.43])
    residual = observed - means[leaf]
    mad = np.median(np.abs(residual - np.median(residual)))
    cutoff = round(2 * 1.4826 * float(mad), 1)
    pair = [65, 29]
    assert all(leaf[i] == 1 for i in pair)
    assert abs(residual[pair[0]]) < cutoff <= abs(residual[pair[1]])
    print(
        "Tree means", means, "cutoff", cutoff, "flagged", sum(abs(residual) >= cutoff)
    )
    result = {
        "tree": {
            "splits": SPLITS,
            "means": means.tolist(),
            "cutoff": cutoff,
            "pair": pair,
        },
        "trial": [53, 420, 0.13],
    }

    # Keep full precision for PressureC1. The archived screen trace rounds to 3 decimals.
    X = np.column_stack((temp[1:], flow[1:], np.abs(np.diff(column("PressureC1")))))
    y = observed[1:]
    n = 176
    train = X[:n]
    result["hull"] = train[ConvexHull(train[:, :2]).vertices, :2].tolist()
    result["net2"], _ = fit_network(X[:, :2], y, n, film["pred"][2])
    result["net3"], predict = fit_network(X, y, n, film["pred"][3])

    # Three-input partial dependence. Average over the other inputs, keeping each
    # pair of observed values together. The network sees magnitude for either sign.
    curves = []
    for axis, (lo, hi) in enumerate([(44, 76), (200, 600), (-20, 20)]):
        grid = np.linspace(lo, hi, 121)
        samples = np.tile(train, (len(grid), 1))
        samples[:, axis] = np.repeat(abs(grid), n)
        values = predict(samples).reshape(len(grid), n).mean(axis=1)
        curves.append({"range": [lo, hi], "values": values.round(5).tolist()})
    result["profiles"] = curves
    trial = predict([result["trial"]])[0]
    assert round(trial, 1) == 70.7
    print("Forecast", trial)
    return result


if __name__ == "__main__":
    (ROOT / "assets/yield-models.json").write_text(json.dumps(fit(), indent=2) + "\n")
