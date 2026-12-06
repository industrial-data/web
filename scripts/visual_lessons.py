"""Illustrate the written articles with the same scenes and data used by the films."""
from functools import lru_cache
from html import escape
import json
from pathlib import Path
from urllib.parse import unquote

from paper_films import storyboard

SCENES = lru_cache(maxsize=3)(storyboard)
VISUALS = {}
for row in (Path(__file__).parent/'sections/visuals.txt').read_text().splitlines():
    paper, index, label, caption = row.split('|')
    VISUALS[paper, int(index)] = (label, caption)

# Additional pairings where a comparison spans sections of the same publication.
PAIRS = {
    'review': {'1':[2], '2.1':[6,9], '3.1.1':[6,7,8], '3.3.3.1':[10,11]},
    'batch': {'1':[2,12], '2':[2,3], '2.2':[3,4,5], '2.3':[6,10], '3':[12],
              '3.1':[7,8,12], '3.2':[9,10,11], 'A':[3,4], 'A.2':[3,4], 'A.2.2':[3,4]},
    'noise': {'1':[2,8,10], '1.2':[2,3], '2':[2,3], '3':[7,8], '3.1':[7], '3.3':[8],
              '4':[9,11], '4.1':[9], '4.3':[11,12], '5':[4,8,12]},
}

def lesson_visuals(paper, section):
    indexes = PAIRS[paper].get(section)
    if indexes is None:
        indexes = [i for i, scene in enumerate(SCENES(paper), 1)
                   if scene['section']==section and (paper,i) in VISUALS]
    return gallery(paper, indexes, '../../', section)


def point(x, y):
    # Film stills use a 2:1 orthographic frame, x = −6…6 and y = −3…3.
    return [round(100*(x+6)/12, 3), round(100*(3-y)/6, 3)]


def readouts(scene):
    """Coordinates follow the corresponding film axes. Values come from the scene."""
    if scene['kind']=='partitions':
        hot, low, high = scene['splits']
        groups = [[],[],[],[]]
        for flow,temp,yield_value in scene['rows']:
            leaf = 0 if temp >= hot else 1 if flow < low else 2 if flow < high else 3
            groups[leaf].append((flow,temp,yield_value))
        cases = []
        for rows,leaf in zip(groups,scene['leaves']):
            flow,temp,actual = rows[len(rows)//2]
            label = f'{flow:.1f} MSCFD · {temp:.1f} °F'
            result = (f'The tree assigns this record to a group of {leaf["count"]} samples with '
                      f'mean yield {leaf["value"]:.2f}%. The record’s constructed yield is {actual:.2f}%.')
            mark = point(-4.75+8.24*(flow-150)/380, -1.51+3.35*(temp-103)/73)
            cases.append((label,result,[mark]))
        return 'Locate a column record by flow and temperature', cases
    if scene.get('xlabel')=='Aligned phase index' and [s['name'] for s in scene['series']]==['Batch 1','Batch 12']:
        traces = [dict(s['points']) for s in scene['series']]
        all_values = [value for series in scene['series'] for _,value in series['points']]
        bottom,top = min(all_values),max(all_values)
        cases = []
        for x,label in [(1.5,'Cake break-up'),(2.5,'Heating'),(3.5,'Cooling')]:
            a,b = [trace[x] for trace in traces]
            marks = [point(-4.25+9.25*(x-1)/3, -1.50+3.12*(v-bottom)/(top-bottom)) for v in (a,b)]
            cases.append((label, f'At 50% of this phase, dryer temperature is {a:.1f} °C in batch 1 and {b:.1f} °C in batch 12.',marks))
        return 'Compare temperatures halfway through a phase', cases
    if scene['kind']=='responseProfiles':
        low,high = scene['domains'][3]
        large,small = [profiles[3] for profiles in scene['profiles']]
        cases = []
        for noise in range(low,high+1):
            fraction = (noise-low)/(high-low)
            i = round(fraction*(len(large)-1))
            marks = [point(1.27+4.05*fraction, -1.24+2.47*(v-70)/2) for v in (large[i],small[i])]
            cases.append((str(noise), f'Approximate predicted yield at noise {noise} is {large[i]:.1f}% for the larger network and {small[i]:.1f}% for the compact network.',marks))
        return 'Change the random normal input', cases


def source_link(url, prefix):
    if url.startswith('../papers/'):
        filename = url.split('/')[-1]
        paper,page = filename.split('.pdf#page=')
        label = f'{ {"review":"Review","batch":"Chapter","noise":"Noise paper"}[paper]} · p. {page}'
        href = prefix+'papers/'+filename
    else:
        href = url
        name = unquote(url.rsplit('/',1)[1])
        if name.endswith('.ipynb'):
            label = 'Analysis notebook'
        elif name.endswith('.csv') and 'pdp' in name:
            label = 'Network response data'
        elif 'dryer_dataset' in name:
            label = 'Dryer records'
        elif 'dist_tower' in name or 'distillation_tower' in name:
            label = 'Distillation data'
        elif 'Tennesse' in name:
            label = 'Process monitoring data'
        else:
            label = 'Study data'
    return f'<a href="{escape(href,quote=True)}">{escape(label)}</a>'


def gallery(paper, indexes, prefix, key, lesson_paths=None):
    if not indexes:
        return ''
    figures, buttons = [], []
    for index in indexes:
        scene = SCENES(paper)[index-1]
        label,caption = VISUALS[paper,index]
        ident = f'view-{paper}-{key}-{index}'
        src = f'{prefix}assets/film-stills/{paper}-{index}.webp'
        buttons.append(f'<button type="button" aria-controls="{ident}" aria-pressed="{str(not figures).lower()}">{escape(label)}</button>')
        control = ''
        markers = ''
        examples = readouts(scene)
        if examples:
            prompt, cases = examples
            options = []
            for name, result, positions in cases:
                options.append(f'<option data-result="{escape(result,quote=True)}" data-marks="{json.dumps(positions)}">{escape(name)}</option>')
            markers = ''.join('<i aria-hidden="true" class="view-mark" hidden></i>' for _ in cases[0][2])
            control = (f'<div class="view-inspect" hidden><label>{escape(prompt)}<select>{"".join(options)}</select></label>'
                       f'<output aria-live="polite">{escape(cases[0][1])}</output></div>')
        sources = ' · '.join(source_link(url,prefix) for url in scene['sources'])
        lesson_link = ''
        if lesson_paths:
            section = scene['section']
            target = f'{lesson_paths[section]}#view-{paper}-{section}-{index}'
            lesson_link = f'<a href="{target}">Explore the lesson →</a> · '
        figures.append(f'''<figure class="study-view" id="{ident}">
<div class="view-image"><img src="{src}" width="1200" height="600" alt="{escape(scene['title'],quote=True)}" loading="lazy" decoding="async">{markers}</div>
<figcaption><strong>{escape(label)}</strong><p>{escape(caption)}</p>{control}
<div class="view-links"><span>{sources}</span><span>{lesson_link}<a href="{src}" aria-label="Enlarge diagram: {escape(label,quote=True)}">Enlarge diagram ↗</a></span></div></figcaption></figure>''')
    chooser = ''
    if len(buttons)>1:
        chooser = '<div class="view-choices" role="group" aria-label="Choose a diagram" hidden>'+''.join(buttons)+'</div>'
    return '<div class="visual-study">'+chooser+'\n'.join(figures)+'</div>'
