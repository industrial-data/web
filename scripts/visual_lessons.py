"""Connect inline article figures to the publications and their pinned data."""
from functools import lru_cache
from html import escape
import json
from pathlib import Path
from urllib.parse import unquote

from paper_films import storyboard
from figure_links import source_anchors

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
    return source_anchors(href, label)


def article_graphic(paper, index, use_film_data=False):
    data = ''
    if not use_film_data:
        scene = SCENES(paper)[index-1]
        # The metric caption accompanies each standalone figure.
        values = json.dumps({k:v for k,v in scene.items() if k not in ('description','captions')}, ensure_ascii=False, separators=(',', ':'), allow_nan=False).replace('<', '\\u003c')
        data = f'<script type="application/json">{values}</script>'
    return f'<div class="article-graphic" data-paper="{paper}" data-study="{index}">{data}</div>'


def article_scripts(prefix, film_paper=None):
    names = []
    if film_paper:
        names.extend(['vendor/three-0.160.1.min', 'industrial-equipment'])
        if film_paper in ('noise', 'review'):
            names.append(f'{film_paper}-film')
        names.extend(['paper-scene', 'paper-film'])
    names.extend(['article-plots', 'article-figures'])
    return ''.join(f'<script defer src="{prefix}assets/{name}.js"></script>' for name in names)


def gallery(paper, indexes, prefix, key, lesson_paths=None):
    figures = []
    for index in indexes:
        scene = SCENES(paper)[index-1]
        label, caption = VISUALS[paper,index]
        ident = f'view-{paper}-{key}-{index}'
        sources = ' · '.join(source_link(url,prefix) for url in scene['sources']+scene.get('exampleSources', []))
        lesson_link = ''
        if lesson_paths:
            section = scene['section']
            target = f'{lesson_paths[section]}#view-{paper}-{section}-{index}'
            lesson_link = f'<a href="{target}">Explore the lesson →</a>'
        figures.append(f'''<figure class="study-view" id="{ident}" aria-labelledby="{ident}-title">
<figcaption><h3 id="{ident}-title">{escape(label)}</h3><p>{escape(caption)}</p></figcaption>
{article_graphic(paper, index, use_film_data=bool(lesson_paths))}
<div class="view-links"><span>{sources}</span>{lesson_link}</div></figure>''')
    return '\n'.join(figures)
