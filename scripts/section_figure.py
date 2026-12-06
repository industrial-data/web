"""Static markup and embedded, repository-derived views for each section."""
from figure_links import source_anchors
import json
from html import escape as h
from pathlib import Path
from functools import lru_cache

ROOT=Path(__file__).resolve().parent
LOOKUP={}
for row in (ROOT/'sections/experiments.txt').read_text().splitlines():
    paper,number,key,prompt=row.split('|')
    LOOKUP[paper,number]=(key,prompt)

CONTROL_LABELS = {}
for row in (ROOT/'sections/controls.txt').read_text().splitlines():
    key, *labels = row.split('|')
    CONTROL_LABELS[key] = labels

DISPLAY_NAMES = {
    'clock': 'Elapsed minutes', 'aligned': 'Aligned phases',
    '1 sensor(s)': 'Temperature', '2 sensor(s)': 'Temperature + tank level',
    'yield': 'Constructed yield', 'shuffled yield': 'Shuffled yield',
    'Dryer Temp PV [degC]': 'Dryer temperature', 'Dryer Temp SP [degC]': 'Temperature setpoint',
    'Tank level [%]': 'Tank level', 'gp_hedge': 'GP-Hedge',
    '5a Oversized ANN': 'Oversized network', '5b Compact ANN': 'Compact network',
    'ξ=0': 'ξ = 0', 'ξ=0.1': 'ξ = 0.1', 'Random Normal': 'Random noise',
    'X1': 'X1 · active', 'X2': 'X2 · active', 'X3 (non-informative)': 'X3 · inert',
}

def controls(key, views):
    choices = [v['name'].split(' · ') for v in views]
    if key == 'design':
        choices = [[name] for name, *_ in views[0]['points'] if name.startswith('X')]
    labels = CONTROL_LABELS[key]
    assert all(len(choice) == len(labels) for choice in choices)
    groups = []
    for i, label in enumerate(labels):
        values = list(dict.fromkeys(choice[i] for choice in choices))
        options = []
        for j, value in enumerate(values):
            display = DISPLAY_NAMES.get(value, value.replace('1 component(s)', '1 component').replace('component(s)', 'components'))
            if key == 'warp' and i == 2:
                display = value.split()[-1] + ' samples'
            options.append(f'<label><input type="radio" name="{key}-{i}" value="{h(value, quote=True)}"'
                           + (' checked' if j == 0 else '') + f'><span>{h(display)}</span></label>')
        groups.append(f'<fieldset><legend>{h(label)}</legend>{"".join(options)}</fieldset>')
    return ''.join(groups)

@lru_cache(maxsize=None)
def record(key):
    return json.loads((ROOT/'figure_data'/(key+'.json')).read_text())

def render_figure(paper,number,prefix):
    key,prompt=LOOKUP[paper,number]
    data=record(key)
    views=data['views']
    first=views[0]
    scenario_controls = controls(key, views)
    def val(value):
        return h(f'{value:.5g}' if isinstance(value,(int,float)) else str(value))
    rows=''.join('<tr><td>'+val(point[0])+'</td><td>'+val(point[1])+'</td></tr>' for point in first['points'][:6])
    values=json.dumps(views,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c')
    source=data['source']
    label='Simulation source on GitHub' if ('REINFORCE-PSE/' in source or 'or-gym/' in source) else 'Source data on GitHub'
    return f'''<section class="evidence" data-explorer="{key}">
<h2>{h(data['title'])}</h2><p class="caption">{h(prompt)}</p>
<div class="data-controls" hidden><div class="scenario-controls">{scenario_controls}</div>
<div class="axis-caption"></div><div class="evidence-plot"></div>
<p class="chart-legend"></p><p class="interpretation" role="status"></p></div>
<p>{h(data['method'])}</p>
<details><summary>Data preview · {h(first['name'])}</summary>
<div class="data-scroll" tabindex="0" aria-label="Chart data"><table><thead><tr><th>{h(first['x'])}</th><th>{h(first['y'])}</th></tr></thead><tbody>{rows}</tbody></table></div></details>
<p class="data-source">{source_anchors(source,label+' ↗')} · <a href="{prefix}credits.html">Sources and reuse</a></p>
<script type="application/json">{values}</script></section>'''
