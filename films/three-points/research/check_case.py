"""Reproduce the numeric inserts in Three Points from the public study workbook.

Run python check_case.py path/to/distillation_tower_noise_paper.xlsx
See Research-notes.txt for dependencies, authors and limitations.
"""
import sys
import numpy as np
import openpyxl
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

rows = list(openpyxl.load_workbook(sys.argv[1], data_only=True).active.values)
header, rows = rows[0], rows[1:]
def col(name):
    j = header.index(name)
    return np.asarray([row[j] for row in rows], dtype=float)
def table(names):
    return np.column_stack([col(name) for name in names])
assert len(rows) == 253
assert all(a[0] < b[0] for a, b in zip(rows, rows[1:]))
temp = np.round((col('Temp1') - 32) * 5 / 9, 5)
flow = np.round(col('FlowC1') * 1000 * 0.3048**3 / 24, 5)
pressure = col('PressureC1')
yield_pct = np.round(col('yield'), 5)
for i in [65, 29]:
    print('Previous and current date, temperature, flow, yield, pressure change (%)')
    print(rows[i-1][0].date(), rows[i][0].date(), temp[i], flow[i], yield_pct[i],
          100 * (pressure[i] / pressure[i-1] - 1))
print('Yield gap (points)', yield_pct[65] - yield_pct[29])

# Descriptive screen and simplified decision rule on the full teaching case.
for noise in [False, True]:
    names = list(header[4:27]) + (['Random Normal Noise'] if noise else [])
    forest = RandomForestRegressor(n_estimators=400, random_state=42,
                                    max_features=.65, min_samples_leaf=3)
    forest.fit(table(names), col('yield'))
    print('Relative feature importance, percent')
    for imp, name in sorted(zip(forest.feature_importances_, names), reverse=True):
        print(name, round(imp*100, 2))
cool = temp < 66.47194
means = [yield_pct[mask].mean() for mask in [
    ~cool, cool & (flow < 371.89801),
    cool & (flow >= 371.89801) & (flow < 507.17065),
    cool & (flow >= 507.17065)]]
print('Mean yields, warm / cool-low / cool-mid / cool-high', means)
print('Illustrative kg of feed per tonne saved at fixed yield basis',
      100000 / means[1] - 100000 / means[2])

# Time-ordered model comparison. Only earlier samples determine standardization.
X = np.column_stack((temp[1:], flow[1:], np.abs(np.diff(pressure))))
y = yield_pct[1:]
cut = int(0.7 * len(y))
scaler = StandardScaler().fit(y[:cut, None])
errors = []
for k in (2, 3):
    Z = StandardScaler().fit(X[:cut, :k]).transform(X[:, :k])
    model = MLPRegressor(hidden_layer_sizes=(5,), activation='tanh', solver='lbfgs',
                         alpha=.1, tol=1e-6, max_iter=2000, random_state=42)
    model.fit(Z[:cut], scaler.transform(y[:cut, None]).ravel())
    predictions = scaler.inverse_transform(model.predict(Z[cut:])[:, None]).ravel()
    errors.append(np.sqrt(mean_squared_error(y[cut:], predictions)))
print('Train / test', cut, len(y) - cut)
print('Test RMSE before / after pressure (yield points)', errors)
print('Relative error reduction (%)', 100 * (1 - errors[1] / errors[0]))

# Hold temperature, flow and pressure-change magnitude at the film's illustrated values.
settings = np.array([[53., 420., .13]])
Z_trial = StandardScaler().fit(X[:cut, :3]).transform(settings)
estimate = scaler.inverse_transform(model.predict(Z_trial)[:, None])[0, 0]
print('Scenario forecast (%)', round(float(estimate), 4))
