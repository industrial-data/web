"""Render publication lessons as plain HTML for GitHub Pages. Run with Python 3."""
from dataclasses import dataclass
from editions import LANGUAGES, build_editions
from film_pages import releases
from datetime import date
from section_figure import render_figure
from paper_films import render_film
from visual_lessons import gallery, lesson_visuals, article_scripts
from process_art import process_topic, thumbnail
from html import escape
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://industrialdata.org/"
GITHUB = "https://github.com/industrial-data/"
TITLES = {"review": "Industrial data science review", "batch": "Industrial data science for batch manufacturing processes", "noise": "All you need is noise"}
REPOS = {
    'review': ('predictor-explainer/blob/main/code/python-only/Dist_column_SHAP.ipynb', 'SHAP notebook on GitHub ↗'),
    'batch': ('predictor-explainer', 'Predictor Explainer on GitHub ↗'),
    'noise': ('all-you-need-is-noise', 'Data and code on GitHub ↗'),
}
READING_ORDER = {
    'review': ('Process applications', 'Review', 'Industrial data science – a review',
               'At lower temperatures, yield peaks in the middle flow range. Explore how the review uncovers this nonlinear relationship in 253 column records.'),
    'batch': ('Batch manufacturing', 'Book chapter · preprint', 'Industrial Data Science for Batch Manufacturing Processes',
              'Compare dryer temperatures at the same stage of two batches. See what phase duration and agitator torque can tell you about residual solvent.'),
    'noise': ('Synthetic noise', 'Research article', 'All you need is noise',
              'How much of a model’s signal could arise by chance? A synthetic noise filter gives sensor rankings a reference point. Try it with forests, neural networks and experimental designs.'),
}


def home_publications():
    cards, items = [], []
    for position,(paper,(topic,kind,title,lead)) in enumerate(READING_ORDER.items(),1):
        source = (ROOT/'publications'/f'{paper}.html').read_text()
        meta = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',source,re.S)[1])
        published = date.fromisoformat(meta['datePublished'])
        display_date = published.strftime('%d %b %Y').lstrip('0')
        url = f'publications/{paper}.html'
        cards.append(f'''<li class="card" data-year="{published.year}"><a href="{url}">
<div class="art {paper}">{thumbnail(paper)}<span>{position} · {escape(topic)}</span></div>
<div class="pad"><small><time datetime="{published.isoformat()}">{display_date}</time> · {escape(kind)}</small><h3>{escape(title)}</h3>
<p>{escape(lead)}</p><b>Read the {'chapter' if paper=='batch' else 'paper'} <span>→</span></b></div></a>{repository(paper)}
<a class="film-link" href="{url}#summary" aria-label="Watch the two-minute summary of {escape(title,quote=True)}"><span aria-hidden="true">▷</span> Watch the two-minute summary</a></li>''')
        items.append({'@type':'ListItem','position':position,'url':BASE+url,'name':meta['headline']})
    metadata = {'@context':'https://schema.org','@type':'ItemList','name':'Industrial data science publications',
                'itemListOrder':'https://schema.org/ItemListOrderAscending','itemListElement':items}
    return '<ol class="cards publication-order">'+''.join(cards)+'</ol><script type="application/ld+json">'+json.dumps(metadata)+'</script>'


def reading_path(paper):
    links = []
    for i,(slug,(topic,*_)) in enumerate(READING_ORDER.items(),1):
        current = ' aria-current="page"' if slug==paper else ''
        links.append(f'<li><a href="{slug}.html"{current}>{i} · {escape(topic)}</a></li>')
    return ('<div class="reading-path" role="navigation" aria-label="Publication reading order"><ol>'+''.join(links)+'</ol></div>'
            +f'<p class="paper-bridge">{escape(READING_ORDER[paper][3])}</p>'
            +'<div class="guide-links"><a href="#illustrated-guide">Read the illustrated guide ↓</a><a href="#sections">Browse sections ↓</a>'
            +repository(paper)+'</div>')


def replace_block(source, name, content):
    pattern = rf'<!-- {name} -->.*?<!-- /{name} -->'
    if not re.search(pattern, source, re.S):
        raise ValueError(f'Missing {name} in page template')
    return re.sub(pattern, lambda _: f'<!-- {name} -->\n{content}\n<!-- /{name} -->', source, flags=re.S)

@dataclass
class Section:
    number: str
    page: str
    title: str
    question: str
    explanation: str
    implication: str

    @property
    def filename(self):
        slug = re.sub(r"[^a-z0-9]+", "-", self.title.lower()).strip("-")
        return f"{self.number.lower().replace('.', '-')}-{slug}.html"

def knowledge_check(paper, number, index):
    for line in (ROOT / 'scripts/sections/checks.txt').read_text().splitlines():
        subject, numbers, prompt, correct, alternative, explanation = line.split('|')
        if subject != paper or number not in numbers.split():
            continue
        answers = [(correct, 'yes'), (alternative, 'no')]
        if index % 2:
            answers.reverse()
        buttons = ''.join(f'<button data-answer="{value}">{escape(label)}</button>' for label,value in answers)
        return f'''<section class="workbench check" data-check hidden>
<small>Check your understanding</small><h2>{escape(prompt)}</h2>
<div class="choices">{buttons}</div>
<p aria-live="polite" class="feedback" data-explanation="{escape(explanation, quote=True)}"></p>
</section>'''
    return ''

def groups(sections):
    grouped = {}
    for section in sections:
        grouped.setdefault(section.number.split('.')[0], []).append(section)
    return grouped.values()

def section_link(section, prefix=''):
    return f'<a href="{prefix}{section.filename}">{section.number} · {escape(section.title)}</a>'

def contents(paper, sections):
    blocks = []
    for group in groups(sections):
        chapter, *rest = group
        links = ''.join(f'<li>{section_link(item, paper+"/")}</li>' for item in group)
        blocks.append(f'<details><summary>{chapter.number} · {escape(chapter.title)}</summary><ul>{links}</ul></details>')
    source_notes = {
        'batch': (30, 'Copyright, declarations and references'),
        'noise': (14, 'Author contributions, use statements and references'),
        'review': (30, 'Author contributions, acknowledgements and references'),
    }
    page, label = source_notes[paper]
    blocks.append(f'<p class="source"><a href="../papers/{paper}.pdf#page={page}">{label} · PDF page {page}</a></p>')
    return '<section class="contents" id="sections"><h2>Explore the paper by section</h2><p>Choose a chapter or start with '+section_link(sections[0], paper+'/')+'.</p>'+ '\n'.join(blocks)+'</section>'

def repository(paper, number=None):
    path, label = REPOS[paper]
    link = GITHUB + path
    if paper == 'noise' and number:
        folder = {'2':'01_supervised','3':'02_unsupervised','4':'04_Act_Learning'}.get(number.split('.')[0])
        if number == '4.2':
            folder = '03_DoE'
        if folder:
            link += f'/tree/main/{folder}'
            label = 'Study data and code ↗'
    return f'<a class="repo-link" href="{link}">{escape(label)}</a>'

def render(paper, sections, index, header, footer):
    item = sections[index]
    title = escape(item.title)
    path = f'publications/{paper}/{item.filename}'
    url = BASE + path
    experiment = render_figure(paper, item.number, '../../')
    checks = {'noise': {'2.4','3.5','3.6','4.1'}, 'batch': {'2.3.2','3.2.1','4.1','4.2'}, 'review': {'2.2','3.1','3.3','3.4.9','3.5.1'}}
    if item.number in checks[paper]:
        experiment += knowledge_check(paper, item.number, index)
    children = [section for section in sections if section.number.rpartition('.')[0] == item.number]
    related = ''
    if children:
        related = '<div class="lessonnav"><h2>In this section</h2>' + ''.join(section_link(s) for s in children) + '</div>'
    navigation = []
    if index:
        previous = sections[index-1]
        navigation.append(f'<a rel="prev" href="{previous.filename}">← {escape(previous.title)}</a>')
    if index+1<len(sections):
        following = sections[index+1]
        navigation.append(f'<a rel="next" href="{following.filename}">{escape(following.title)} →</a>')
    parent = f'../{paper}.html'
    source = f'<a href="../../papers/{paper}.pdf#page={item.page}">Read the source · PDF page {item.page}</a>'
    desc = escape(item.explanation, quote=True)
    metadata = {'@context':'https://schema.org','@type':'LearningResource','name':item.title,
                'url':url,'description':item.explanation,'isPartOf':BASE+f'publications/{paper}.html',
                'learningResourceType':'Lesson','inLanguage':'en'}
    diagrams = lesson_visuals(paper,item.number)
    scripts = article_scripts('../../') if diagrams else '<script defer src="../../assets/article-plots.js"></script>'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · {TITLES[paper]} | Industrial Data</title>
<meta name="description" content="{desc}"><link rel="canonical" href="{url}">
<link rel="stylesheet" href="../../assets/site.css"><script type="application/ld+json">{json.dumps(metadata)}</script>
</head><body>{header}
<main id="main" class="wrap lesson">
<a class="back" href="{parent}#sections">← {TITLES[paper]}</a><div><small>Section {item.number}</small></div>
<h1>{title}</h1><h2>{escape(item.question)}</h2><p class="lead">{escape(item.explanation)}</p>
<p>{escape(item.implication)}</p>
{diagrams}
{experiment}
{related}
<div class="source">{source} &nbsp; / &nbsp; {repository(paper, item.number)}</div>
<div class="lessonlinks" role="navigation" aria-label="Adjacent lessons">{''.join(navigation)}</div>
</main>{footer}<script src="../../assets/site.js" defer></script><script src="../../assets/lessons.js" defer></script>{scripts}<script src="../../assets/data-explorer.js" defer></script></body></html>
'''

ASSET_URL = re.compile(r'((?:src|href)="[./]*assets/)([\w.-]+\.(?:js|css|svg)|film-stills/[\w-]+\.webp)(?:\?v=[0-9a-f]+)?(?=")')


FILM_URL = re.compile(r'((?:src|href|poster)=")((?:(?:[./]*films/[\w-]+/)?(?:watch|captions)|[./]*assets/narration)/[\w.-]+)(?:\?v=[0-9a-f]+)?(?=")')


def version_assets(pages):
    """Keep styles, scripts and fallback scenes in sync for returning readers."""
    assets = ROOT / 'assets'
    versions = {file.name: sha256(file.read_bytes()).hexdigest()[:12]
                for file in assets.iterdir() if file.suffix in {'.css', '.js', '.svg'}}
    # The player carries the first frame's version over to every scene in that film.
    for paper in [code+'-'+key if code else key for code in LANGUAGES for key in TITLES]:
        digest = sha256()
        for frame in sorted((assets / 'film-stills').glob(f'{paper}-*.webp')):
            digest.update(frame.read_bytes())
        versions[f'film-stills/{paper}-1.webp'] = digest.hexdigest()[:12]

    def stamp(match):
        prefix, name = match.groups()
        return f'{prefix}{name}?v={versions[name]}'

    media_versions = {}
    def stamp_film(match):
        prefix, name = match.groups()
        media = (page.parent / name).resolve()
        if media not in media_versions:
            digest = sha256()
            with media.open('rb') as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(block)
            media_versions[media] = digest.hexdigest()[:12]
        return f'{prefix}{name}?v={media_versions[media]}'

    for page in pages:
        html = page.read_text()
        updated = ASSET_URL.sub(stamp, html)
        updated = FILM_URL.sub(stamp_film, updated)
        if html != updated:
            page.write_text(updated)


def shared_block(home, tag, prefix):
    """Rebase both navigation links and the logo on nested pages."""
    block = re.search(rf'<{tag}>.*?</{tag}>', home, re.S)[0]
    return block.replace('="./', f'="{prefix}')


def build():
    home_path = ROOT/'index.html'
    home = replace_block(home_path.read_text(), 'publication-list', home_publications())
    for paper, index in [('review',2), ('batch',4), ('noise',4)]:
        home = replace_block(home, f'topic-{paper}', process_topic(paper,index))
    home = replace_block(home, 'scene-scripts', article_scripts('./')+'<script defer src="./assets/process-history.js"></script>')
    survey = re.search(r'<!-- survey -->\s*(.*?)\s*<!-- /survey -->', home, re.S)[1]
    survey_url = re.search(r'<a class="btn" href="([^"]+)"', survey)[1]
    home = replace_block(home, 'survey-button',
        f'<a class="btn survey-link" href="{survey_url}" rel="noreferrer" hreflang="en" '
        'title="Microsoft Forms · Survey in English">Research survey ↗</a>')
    home_path.write_text(home)
    skip = re.search(r'<a class="skip".*?</a>', home)[0]
    header = skip + shared_block(home, 'header', '../../')
    footer = shared_block(home, 'footer', '../../')

    def with_survey(source, prefix):
        return replace_block(source, 'survey', survey.replace('href="./', f'href="{prefix}'))

    paths = ['index.html', 'credits.html', 'privacy.html', 'films/index.html']
    for name in ('credits.html', 'privacy.html'):
        page = ROOT/name
        source = re.sub(r'<header>.*?</header>', shared_block(home, 'header', './'), page.read_text(), flags=re.S)
        page.write_text(re.sub(r'<footer>.*?</footer>', shared_block(home, 'footer', './'), source, flags=re.S))
    collection = ROOT/'films/index.html'
    nav = shared_block(home, 'header', '../').replace('class="films"', 'class="films" aria-current="page"')
    collection_page = replace_block(with_survey(collection.read_text(), '../'), 'site-header', skip + nav)
    cards = []
    for film, card, episode, description in releases():
        cards.append(card)
        path = f'films/{film}/index.html'
        movie = ROOT/path
        movie_page = replace_block(with_survey(movie.read_text(), '../../'), 'site-header', header)
        movie_page = re.sub(r'<meta name="description" content="[^"]*">',
                            f'<meta name="description" content="{description}">', movie_page)
        movie_page = replace_block(movie_page, 'episode', episode)
        movie.write_text(replace_block(movie_page, 'site-footer', footer))
        paths.append(path)
    collection_page = replace_block(collection_page, 'film-list', '\n'.join(cards))
    collection.write_text(replace_block(collection_page, 'site-footer', shared_block(home, 'footer', '../')))
    for paper in TITLES:
        rows = (ROOT/'scripts/sections'/f'{paper}.txt').read_text().splitlines()
        sections = [Section(*row.split('|')) for row in rows if row.strip()]
        dest = ROOT/'publications'/paper
        dest.mkdir(exist_ok=True)
        hub = ROOT/'publications'/f'{paper}.html'
        source = re.sub(r'<header>.*?</header>', shared_block(home, 'header', '../'), hub.read_text(), flags=re.S)
        source = re.sub(r'<footer>.*?</footer>', shared_block(home, 'footer', '../'), source, flags=re.S)
        featured = {'batch':'2.2','noise':'2','review':'1'}[paper]
        source = replace_block(source,'lessons',reading_path(paper)+render_film(paper, sections))
        source = replace_block(source,'section-guide',render_figure(paper, featured, '../')+contents(paper,sections))
        lesson_paths = {s.number:paper+'/'+s.filename for s in sections}
        def place_visual(match):
            key, numbers = match.groups()
            block = gallery(paper,[int(n) for n in numbers.split(',')],'../',key,lesson_paths)
            return f'<!-- study {key} {numbers} -->\n{block}\n<!-- /study -->'
        source = re.sub(r'<!-- study ([a-z-]+) ([\d,]+) -->.*?<!-- /study -->',place_visual,source,flags=re.S)
        explorer = '<script defer src="../assets/data-explorer.js"></script>'
        source = re.sub(r'<script defer src="\.\./assets/data-explorer\.js(?:\?v=[0-9a-f]+)?"></script>', '', source)
        source = source.replace('</body>', explorer+'</body>')
        source = replace_block(source, 'scene-scripts', article_scripts('../', film_paper=paper))
        hub.write_text(with_survey(source, '../'))
        paths.append(f'publications/{paper}.html')
        for index,section in enumerate(sections):
            (dest/section.filename).write_text(render(paper,sections,index,header,footer))
            paths.append(f'publications/{paper}/{section.filename}')
    pages = build_editions(ROOT, paths, BASE)
    version_assets(ROOT/path for path in pages)
    urls = [BASE + path.removesuffix('index.html') for path in pages]
    sitemap = ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for url in urls:
        ET.SubElement(ET.SubElement(sitemap,'url'),'loc').text=url
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(ROOT/'sitemap.xml',encoding='utf-8',xml_declaration=True)

if __name__ == '__main__':
    build()
