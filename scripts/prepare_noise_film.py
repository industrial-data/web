"""Rebuild the PCA, response-surface and Bayesian examples for the noise film."""
from collections import defaultdict
import json

import numpy as np
from research_sources import N, ROOT, rows, url


def pca():
    path = '02_unsupervised/01_density_dataset/results/densitiy_PCs_loadings_noise_explanation.xlsx'
    return dict(variance=[round(r['Percent'],4) for r in rows(N,path)], source=url(N,path))


def rsm():
    plan = '03_DoE/DoEs_results_bootstrap_analysis.xlsx'
    results = '03_DoE/results/Doe_rossenbrock_contributions_1000_sims.xlsx'
    cells = defaultdict(list)
    for r in rows(N,plan):
        if r['Design'] == 'RSM (I-optimal)':
            cells[r['X2 (Rosenbrock)'],r['X1 (Rosenbrock)']].append(r['Y (Rosenbrock)'])
    sites = [[x,y,len(values),round(float(np.mean(values)),6)] for (x,y),values in sorted(cells.items())]
    fits = defaultdict(dict)
    for r in rows(N,results):
        if r['Design'] == 'RSM (I-optimal)':
            fits[int(r['n_simulation'])][r['Factor']] = 100*r['Portion']
    factors = ['X2','X1','X3 (non-informative)','Random Normal']
    assert len(fits) == 1000 and sum(p[2] for p in sites) == 16
    distributions = []
    for key in factors:
        values = [fit[key] for fit in fits.values()]
        counts,_ = np.histogram(values, bins=50, range=(0,100))
        distributions.append(dict(name=key,bins=counts.tolist(),median=round(float(np.median(values)),3)))
    wins = sum(fit['X2'] > fit['Random Normal'] for fit in fits.values())
    return dict(sites=sites,distributions=distributions,refits=len(fits),wins=wins,
                planSource=url(N,plan),refitSource=url(N,results))


def bayesian():
    path = '04_Act_Learning/2025-05-28-normal-noisy-test_functions_standarized_paper_parallel_length-results_z_noise_zero.xlsx'
    fields = ['run','x1','x2','x3_fake_var','y_new','x1_length_scale','x2_length_scale','x3_fake_var_length_scale']
    data=[]
    for r in rows(N,path):
        if (r['selected_benchmark']=='rosenbrock' and r['n_sim']==1 and r['acq_func']=='PI'
            and r['xi']==0 and r['z_noise_factor']==0 and r['low_length_scale_bound']==.1
            and r['high_length_scale_bound']==10):
            data.append([round(r[k],6) for k in fields])
            if len(data)==100:
                break
    data.sort()
    assert [r[0] for r in data] == list(range(1,101))
    return dict(rows=data,source=url(N,path))


if __name__ == '__main__':
    data=dict(pca=pca(),rsm=rsm(),bayes=bayesian())
    (ROOT/'scripts/figure_data/noise-film.json').write_text(json.dumps(data,separators=(',',':'),allow_nan=False))
