"""Generate static translations while preserving research data and URL fragments."""
from html import escape, unescape
from html.parser import HTMLParser
import json
from pathlib import Path
from posixpath import normpath, relpath, dirname, join
import re

import spanish

CATALOG = Path(__file__).parent / 'i18n'
LANGUAGES = {
    '': ('en', 'English'), 'es': ('es', 'Español'), 'fr': ('fr', 'Français'),
    'it': ('it', 'Italiano'), 'pt-br': ('pt-BR', 'Português (Brasil)'),
    'ja': ('ja', '日本語'), 'zh': ('zh-Hans', '简体中文'), 'hi': ('hi', 'हिन्दी'),
    'de': ('de', 'Deutsch'),
}


class Edition:
    def __init__(self, code):
        self.code = code
        self.tag, self.name = LANGUAGES[code]
        if code == 'es':
            self.messages = spanish.MESSAGES
            self.messages.update({'Industrial data science publications':'Publicaciones de ciencia de datos industrial',
                                  'Lesson':'Lección'})
        else:
            self.messages = json.loads((CATALOG/f'{code}.json').read_text())

    def translate(self, text):
        if self.code == 'es':
            return spanish.translate(text)
        key = ' '.join(text.split())
        tr = self.translate
        if key in self.messages:
            return self.messages[key]
        if key == 'All you need is noise, p. 5':
            return tr('All you need is noise')+' · '+tr('PDF page')+' 5'
        if key.startswith('← '):
            return '← ' + tr(key[2:])
        if key.endswith(' →'):
            return tr(key[:-2]) + ' →'
        # Translate the complete German heading before interpreting "Batch"
        # as a numbered batch label in a composite page title.
        if self.code == 'de' and key.startswith('Batch ') and ' · ' in key:
            heading, rest = key.split(' · ', 1)
            return tr(heading) + ' · ' + tr(rest)
        for prefix in ('Data preview · ', 'Watch the two-minute summary of ', 'Jump to ',
                       'Section ', 'Batch ', 'PDF page ', 'Paper, p. '):
            if key.startswith(prefix):
                return tr(prefix.rstrip(' ·')) + (' · ' if '·' in prefix else ' ') + tr(key[len(prefix):])
        if key.startswith('Read the source · PDF page '):
            return tr('Read the source') + ' · ' + tr(key.split(' · ')[1])
        if re.fullmatch(r'(Review|Chapter|Noise paper) · p\. \d+',key):
            kind, page = key.split(' · p. ')
            return tr(kind+', p.')+' '+page
        if key.startswith('Compare ') and key.endswith(' with yield'):
            return tr('Compare')+' '+key[8:-11]+' '+tr('with yield')
        if key.endswith(' on LinkedIn'):
            return key[:-12]+' · LinkedIn'
        if re.search(r', \d+:\d\d$',key):
            title,time = key.rsplit(', ',1)
            return tr(title)+', '+time
        for separator in (' | ', ' · '):
            if separator in key:
                return separator.join(tr(part) for part in key.split(separator))
        return key

    def resource(self, url, path):
        if self.code == 'es':
            return spanish.resource(url,path)
        if url.startswith(('https:', 'http:', '#')) or url.split('#')[0].endswith('.html'):
            return url
        target = normpath(join(dirname(path), url.split('?v=',1)[0]))
        if target.startswith(('assets/film-stills/', 'assets/narration/')):
            target = join(dirname(target), self.code+'-'+Path(target).name)
        if target.endswith('captions/Recording-script.txt'):
            target = join(dirname(target),f'widescreen-{self.code}.txt')
        return relpath(target,join(self.code,dirname(path)))

    def prepare_film(self, scenes):
        for scene in scenes:
            captions = scene['captions']
            for text in captions:
                if text not in self.messages:
                    raise ValueError(f'Missing caption in {self.code}: {text}')
            self.messages[' '.join(captions)] = ' '.join(self.translate(cue) for cue in captions)
            if scene.get('description'):
                pair = [captions[0], scene['description']]
                self.messages[' '.join(pair)] = ' '.join(map(self.translate,pair))


def translated_json(raw, base, edition):
    translate = edition.translate
    prefix = base + edition.code + '/'
    data = json.loads(raw)
    if isinstance(data, dict) and '@type' in data:
        if data['@type'] == 'ItemList':
            data['name'] = translate('Industrial data science publications')
            for item in data['itemListElement']:
                item['url'] = item['url'].replace(base, prefix)
        else:
            for field in ('url', 'isPartOf'):
                if field in data:
                    data[field] = data[field].replace(base, prefix)
            data['description'] = translate(data['description'])
            if data['@type'] == 'LearningResource':
                data.update(name=translate(data['name']), inLanguage=edition.tag, learningResourceType=translate('Lesson'))
    elif isinstance(data, list) and data and 'captions' in data[0]:
        for scene in data:
            scene['title'] = translate(scene['title'])
            scene['captions'] = [translate(text) for text in scene['captions']]
            if 'description' in scene:
                scene['description'] = translate(scene['description'])
    else:
        return raw  # Leave embedded measurements and scenario identifiers untouched.
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')


class TranslatedPage(HTMLParser):
    """Preserve inline SVG, whitespace and source markup while translating visible text."""
    def __init__(self, base, path, edition):
        self.edition = edition
        super().__init__(convert_charrefs=False)
        self.base = base
        self.path = path
        self.output = []
        self.script = False

    def handle_starttag(self, tag, attrs):
        source = self.get_starttag_text()
        attributes = dict(attrs)
        if tag == 'script':
            self.script = attributes.get('type') in ('application/json', 'application/ld+json')
        def attribute(match):
            name, raw = match.groups()
            value = unescape(raw)
            if name in ('href','src','poster'):
                value = self.edition.resource(value, self.path)
            elif name in ('alt','aria-label','title','data-explanation') or (
                    name == 'content' and attributes.get('name') == 'description'):
                value = self.edition.translate(value)
            else:
                return match[0]
            return f' {name}="{escape(value, quote=True)}"'
        self.output.append(re.sub(r' ([\w-]+)="([^"]*)"', attribute, source))

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag == 'script':
            self.script = False
        # HTMLParser lowercases SVG end tags.
        name = {'lineargradient':'linearGradient', 'radialgradient':'radialGradient',
                'clippath':'clipPath'}.get(tag, tag)
        self.output.append(f'</{name}>')

    def handle_data(self, text):
        if self.script:
            self.output.append(translated_json(text, self.base, self.edition))
        elif text.strip():
            translated = self.edition.translate(text)
            if self.path == 'index.html':
                if self.edition.code == 'es':
                    translated = spanish.HOME.get(text.strip(), translated)
                if self.edition.code in ('fr','it','pt-br','es','de') and re.fullmatch(r'\d+\.\d+', translated):
                    translated = translated.replace('.', ',')
            self.output.append(text.replace(text.strip(), escape(translated, quote=False)))
        else:
            self.output.append(text)

    def handle_comment(self, text):
        self.output.append(f'<!--{text}-->')

    def handle_decl(self, text):
        self.output.append(f'<!{text}>')

    def handle_entityref(self, text):
        self.output.append(f'&{text};')

    def handle_charref(self, text):
        self.output.append(f'&#{text};')


def menu(code, path):
    current = join(code,path)
    tag,name = LANGUAGES[code]
    links = []
    for other,(language,label) in LANGUAGES.items():
        if other == code:
            continue
        url = relpath(join(other,path),dirname(current) or '.')
        links.append(f'<a class="language" href="{url}" lang="{language}" hreflang="{language}">{label}</a>')
    return (f'<details class="languages"><summary lang="{tag}">{name}</summary>'
            + '<div>'+''.join(links)+'</div></details>')


def caption_downloads(html, path, code, edition):
    """Offer the exact SRT used by YouTube, even before a visitor loads the player."""
    if path == 'index.html':
        folder = '../films/three-points/captions/' if code else 'films/three-points/captions/'
        script = {'': 'Short-recording-script.txt', 'es': 'Guion-Short-es.txt'}.get(code, f'short-{code}.txt')
        label = edition.translate('Read the transcript') if code else 'Read the transcript'
        link = f'<span class="short-transcript"><a href="{folder}{script}">{label}</a> · '
        kind = 'short'
        target = r'<a class="watch-link".*?</a>'
        end = '</span>'
    elif path.startswith('films/'):
        slug = path.split('/')[1]
        folder = f'../../../films/{slug}/captions/' if code else 'captions/'
        kind = 'widescreen'
        link = end = ''
        target = r'<a href="https://www.youtube.com/watch[^"]+">YouTube ↗</a>'
    else:
        return html
    lang = code or 'en'
    link += f'<a href="{folder}{kind}-{lang}.srt" download>SRT</a>' + end
    return re.sub(target, lambda m: m[0] + link, html, count=1)


def local_players(html, path, code, edition, videos):
    """Use one verified release per language for links, posters and click-to-play embeds."""
    english = videos['en']
    localized = videos.get(code, {})
    for slug, original in english.items():
        if original not in html:
            continue
        if slug in localized:
            video = localized[slug]
            html = html.replace(original, video).replace(f'data-youtube="{video}"',
                                                        f'data-youtube="{video}" data-captioned="true"')
        if code:
            kind = 'short' if slug.endswith('-short') else 'widescreen'
            html = html.replace(f'watch/{kind}.webp', f'watch/{kind}-{code}.webp')
    if not path.startswith('films/'):
        return html
    slug = path.split('/')[1]
    short = slug + '-short'
    if code and short not in localized:
        return html
    video = localized.get(short, english[short])
    label = escape(edition.translate('Play the short') if code else 'Play the short', quote=True)
    suffix = f'-{code}' if code else ''
    captioned = ' data-captioned="true"' if code else ''
    folder = f'../../../films/{slug}/' if code else ''
    url = f'https://www.youtube.com/watch?v={video}'
    length = {'three-points':'1:57','ten-high':'2:08','the-fourth-point':'2:19'}[slug]
    card = (f'<aside class="episode-short"><div class="movie">'
            f'<a class="play" data-youtube="{video}"{captioned} aria-label="{label}" href="{url}">'
            f'<img src="{folder}watch/short{suffix}.webp" loading="lazy" alt=""></a></div>'
            f'<div><h2>{label}</h2><div class="movie-meta"><span>{length}</span>'
            f'<a href="{url}">YouTube ↗</a>'
            f'<a href="{folder}captions/short-{code or "en"}.srt" download>SRT</a></div></div></aside>')
    return html.replace('</main>',card+'</main>')


def build_editions(root, paths, base):
    videos = json.loads((CATALOG/'youtube.json').read_text())
    ids = [v for titles in videos.values() for v in titles.values()]
    assert len(set(ids)) == len(ids) and all(re.fullmatch(r'[A-Za-z0-9_-]{11}', v) for v in ids)
    # Keep website downloads byte-identical to the files submitted to Studio.
    for folder in sorted((root/'youtube/films').glob('[0-9][0-9]-*')):
        slug = folder.name[3:]
        destination = root/'films'/slug.removesuffix('-short')/'captions'
        kind = 'short' if slug.endswith('-short') else 'widescreen'
        for code in LANGUAGES:
            lang = code or 'en'
            source = folder/f'{slug}.{lang}.srt'
            (destination/f'{kind}-{lang}.srt').write_bytes(source.read_bytes())
    spanish.write_labels(root)
    editions = {code:Edition(code) for code in LANGUAGES if code}
    runtime = json.loads((CATALOG/'runtime.json').read_text())
    for code,edition in editions.items():
        if code == 'es':
            continue
        labels = {key:edition.messages[key] for key in runtime}
        block = json.dumps(labels,ensure_ascii=False,indent=2)
        (root/f'assets/labels-{code}.js').write_text('// Generated by build_lessons.py\nwindow.SiteLabels = '+block+';\n')
    pages = []
    for path in paths:
        source = re.sub(r'<aside class="episode-short">.*?</aside>', '', (root/path).read_text(), flags=re.S)
        # The homepage and article hubs are also input templates for the next build.
        clean = re.sub(r'<details class="languages">.*?</details>|<a class="language"[^>]*>.*?</a>'
                       r'|<link rel="alternate" hreflang="[^"]+"[^>]*>'
                       r'|<track kind="subtitles"[^>]*>|<span class="short-transcript">.*?</span>'
                       r'|<a href="captions/[^"]+-en\.srt[^"]*" download>SRT</a>', '', source, flags=re.S)
        depth = '../' * len(Path(path).parent.parts)
        urls = {key:base + join(key,path).removesuffix('index.html') for key in LANGUAGES}
        links = ''.join(f'<link rel="alternate" hreflang="{LANGUAGES[key][0]}" href="{url}">'
                        for key,url in urls.items())
        film = re.search(r'data-film="[^"]+".*?<script type="application/json">(.*?)</script>',clean,re.S)
        for code in LANGUAGES:
            html = clean
            edition = editions.get(code)
            if code:
                if film:
                    edition.prepare_film(json.loads(film[1]))
                parser = TranslatedPage(base,path,edition)
                parser.feed(clean.replace('&nbsp;', '\u00a0'))
                parser.close()
                html = ''.join(parser.output).replace('<html lang="en">', f'<html lang="{edition.tag}">')
                html = html.replace(f'rel="canonical" href="{urls[""]}"',f'rel="canonical" href="{urls[code]}"')
                if 'assets/article-plots.js' in html:
                    assets = ['spanish'] if code=='es' else ['labels-'+code, 'locale']
                    scripts = ''.join(f'<script defer src="../{depth}assets/{name}.js"></script>' for name in assets)
                    html = html.replace('</head>',scripts+'</head>')
            html = caption_downloads(html, path, code, edition)
            html = local_players(html, path, code, edition, videos)
            html = html.replace('</head>',links+'</head>').replace('</nav>', menu(code,path)+'</nav>')
            dest = root/code/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text(html)
            pages.append(join(code,path))
    return pages
