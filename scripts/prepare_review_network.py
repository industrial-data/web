"""Rebuild the teaching fits for the review film from the pinned column extract."""
import json
from pathlib import Path

import numpy as np
from column_units import gas_flow, SPLITS

DATA = Path(__file__).parent / 'figure_data'


def main():
    dataset = json.loads((DATA / 'noise-tower.json').read_text())
    temperatures, flows = [view['points'] for view in dataset['views'][:2]]
    # These two complete views have one unique row per sampling date.
    dates = [row[2] for row in temperatures]
    if dates != sorted(set(dates)) or [row[2] for row in flows] != dates:
        raise ValueError('Column tags must be aligned on distinct, chronological sample dates.')

    # Preserve the time window of the cooler training records used in the film.
    # The first snapshot was excluded because it has no preceding pressure reading.
    split = int(.7 * (len(dates)-1))
    flow = np.array([row[0] for row in flows[1:split+1]])
    temp = np.array([row[0] for row in temperatures[1:split+1]])
    y = np.array([row[1] for row in temperatures[1:split+1]])

    # Show how two weighted, smooth transitions can form a hump. The flow splits
    # supply the centers of these illustrative hidden units. Fit the output weights.
    cool = temp < SPLITS[0]
    cf, cy = flow[cool], y[cool]
    grid = np.linspace(cf.min(),cf.max(),81)
    curves = []
    for centers in ([], SPLITS[1:2], SPLITS[1:]):
        def features(values):
            terms = [np.tanh((values-center)/gas_flow(40)) for center in centers] or [(values-gas_flow(350))/gas_flow(100)]
            return np.column_stack([np.ones(len(values)),*terms])
        weights = np.linalg.lstsq(features(cf),cy,rcond=None)[0]
        curves.append((features(grid)@weights).round(5).tolist())
    result = dict(source=dataset['source'], flowGrid=grid.round(3).tolist(), curves=curves,
                  coolRecords=np.column_stack([cf,cy]).round(5).tolist())
    (DATA/'review-network.json').write_text(json.dumps(result,separators=(',',':'),allow_nan=False))


if __name__ == '__main__':
    main()
