"""Reproduce the yield tree and digitize the published, fixed-input ANN profiles."""
import io
import json

import fitz
import lightgbm as lgb
import numpy as np
from PIL import Image

from research_sources import N, ROOT, rows, url


def yield_tree():
    folder = '01_supervised/results/python/trees/'
    scan = list(rows(N, folder + 'outputs/figure_4_selected_variable_split_scan.csv'))
    records = sorted((r for r in rows(N, '01_supervised/distillation_tower_noise_paper.xlsx')
                      if r['yield'] is not None), key=lambda r: r['Date'])
    features = ['Delta[PressureC1]', 'FlowC1', 'Temp1', 'Random Uniform Noise']
    inputs = np.array([[r[k] for k in features] for r in records], dtype=float)
    target = np.array([r['yield'] for r in records])
    # One tree, with the growth parameters and row order of the repository notebook.
    params = dict(objective='regression', metric='rmse', verbosity=-1, seed=2026,
                  feature_fraction_seed=2026, bagging_seed=2026, data_random_seed=2026,
                  deterministic=True, force_col_wise=True, learning_rate=1.0,
                  num_leaves=int(scan[-1]['actual_splits'])+1, min_data_in_leaf=3, num_threads=1)
    model = lgb.train(params, lgb.Dataset(inputs, label=target), num_boost_round=1)
    splits = [None] * (params['num_leaves']-1)

    def save(node):
        if 'leaf_index' in node:
            return -1
        i = node['split_index']
        splits[i] = [node['split_feature'], save(node['left_child']), save(node['right_child'])]
        return i

    save(model.dump_model()['tree_info'][0]['tree_structure'])
    # LightGBM's split index is chronological. Check the complete noise history.
    noise = [feature == features.index('Random Uniform Noise') for feature, _, _ in splits]
    np.testing.assert_array_equal(np.cumsum(noise), [int(r['noise_splits']) for r in scan])
    return dict(splits=splits, noiseFeature=features.index('Random Uniform Noise'),
                source=url(N, folder + 'figure_4_tree_regularization.ipynb'))


def response_profiles():
    # Pixel coordinates of labeled ticks in the original embedded 1800 × 800 plot.
    # For each input use the same physical interval for both networks.
    domains = [(-30, 30), (200, 500), (110, 165), (-3, 2)]
    with fitz.open(ROOT/'papers/noise.pdf') as pdf:
        image = pdf.extract_image(pdf[5].get_images()[0][0])
    rgb = np.asarray(Image.open(io.BytesIO(image['image'])).convert('RGB')).astype(int)
    assert rgb.shape == (800, 1800, 3)
    models = [
        (604, 479.5, [(168, 283), (337, 450), (478, 601.75), (640, 756.5)]),
        (612.5, 473, [(1059, 1187), (1248, 1375), (1405, 1545), (1586, 1717)]),
    ]
    profiles = []
    for y66, y72, intervals in models:
        curves = []
        for left, right in intervals:
            xs = np.arange(round(left), round(right)+1)
            # Recover the dark curve within the axes, excluding the red crosshairs.
            # Interpolate short gaps where the horizontal or vertical guide covers it.
            top = int(y72)-5
            samples = rgb[top:int(y66), xs]
            darkest_channel = samples.min(axis=2)
            lightest_channel = samples.max(axis=2)
            neutral = (lightest_channel-darkest_channel < 45) & (lightest_channel < 220)
            # Weight the antialiased edge pixels too, for a subpixel centre line.
            weights = np.where(neutral, 255-lightest_channel, 0)
            visible = weights.sum(axis=0) > 0
            assert visible.mean() > .83 and np.diff(xs[visible]).max() <= 7
            ys = top + (np.arange(samples.shape[0]) @ weights[:,visible]) / weights[:,visible].sum(axis=0)
            sampled = np.interp(np.linspace(left, right, 81), xs[visible], ys)
            curves.append((66 + 6*(y66-sampled)/(y66-y72)).round(2).tolist())
        profiles.append(curves)
    return dict(domains=domains, profiles=profiles)


if __name__ == '__main__':
    result = dict(tree=yield_tree(), profiler=response_profiles())
    (ROOT/'scripts/figure_data/noise-supervised-film.json').write_text(
        json.dumps(result, separators=(',', ':'), allow_nan=False))
