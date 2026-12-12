"""Build the homepage data from the same pinned workbooks as the lessons."""
from collections import defaultdict
import json
from statistics import correlation, mean, stdev

from column_units import celsius, gas_flow, LIQUID_RATE
from research_sources import N, P, ROOT, rows, url

TOWER = '01_supervised/distillation_tower_noise_paper.xlsx'
FOREST = '01_supervised/results/dist_tower_predictor_model_comaprison_nodiff.xlsx'
DRYER = 'data/dryer_dataset_imanol_et_al_2022.csv'
PHASES = ['Deagglomerate', 'Heat', 'Cooldown']


def metric(name, values):
    if name == 'Temp11':  # Temperature rise across the reboiler
        return 'K', [v * 5 / 9 for v in values]
    if name.startswith('Temp'):
        return '°C', list(map(celsius, values))
    if name == 'FlowC1':
        return 'std m³/h', list(map(gas_flow, values))
    if name in ('FlowC3', 'FlowC4'):
        return 'm³/h', [v * LIQUID_RATE for v in values]
    if name in ('PressureC1', 'VapourPressure'):
        return 'bar', values
    # OpenMV gives no engineering unit for these workbook columns.
    avg, sd = mean(values), stdev(values)
    return 'z-score', [(v - avg) / sd for v in values]


def tower():
    data = list(rows(N, TOWER))
    columns = list(data[0])
    names = columns[columns.index('OC1'):columns.index('VapourPressure')+1]
    dates = [str(r['Date'])[:10] for r in data]
    assert len(names) == 23 and dates == sorted(set(dates)) and len(dates) == 253
    target = [r['yield'] for r in data]
    # Rank process variables only. Percentages retain all model terms, including noise.
    importance = {r['Term']: 100*r['Portion'] for r in rows(N, FOREST)
                  if r['model']=='Bootstrap forest' and r['target (Y)']=='yield' and r['Term'] in names}
    ranking = sorted(names, key=importance.get, reverse=True)
    tags = {}
    for name in names:
        unit, values = metric(name, [r[name] for r in data])
        tags[name] = dict(unit=unit, r=round(correlation(values, target), 5),
                          rank=1+ranking.index(name), importance=round(importance[name], 2),
                          values=[round(x, 3) for x in values])
    return dict(source=url(N, TOWER), forest=url(N, FOREST), dates=dates, tags=tags,
                noise=[round(r['Random Normal Noise'], 4) for r in data],
                target=[round(y, 4) for y in target])


def minutes(clock):
    h, m = map(int, clock.split(':'))
    return 60*h + m


def dryer():
    batches = defaultdict(list)
    for row in rows(P, DRYER):
        batches[int(row['BatchID'])].append(row)
    result = []
    for batch, records in sorted(batches.items()):
        first = records[0]
        phases = []
        for phase in PHASES:
            points = [[minutes(r['Batch time [h:min]']), round(float(r['Dryer Temp PV [degC]']), 2)]
                      for r in records if r['Phase'] == phase and r['Dryer Temp PV [degC]']]
            assert len(points) >= 2 and all(a[0] < b[0] for a, b in zip(points, points[1:]))
            phases.append(points)
        result.append(dict(id=batch, charge=round(float(first['Z (Initial cake weight) [kg]'])),
                           solvent=float(first['Y (Final solvent concentration) [%]']),
                           minutes=minutes(first['Total batch duration']), phases=phases))
    return dict(source=url(P, DRYER), runs=result)


if __name__ == '__main__':
    data = dict(tower=tower(), dryer=dryer())
    (ROOT/'scripts/figure_data/home.json').write_text(
        json.dumps(data, ensure_ascii=False, separators=(',', ':'), allow_nan=False))
