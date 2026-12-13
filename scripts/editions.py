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
        if target.endswith('.mp4'):
            target = target[:-4]+'-'+self.code+'.mp4'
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
        # The dubbed files already have open captions.
        if tag == 'track' and self.path in ('films/ten-high/index.html', 'films/the-fourth-point/index.html') and attributes.get('srclang') == 'es':
            return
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
                if self.edition.code in ('fr','it','pt-br','es') and re.fullmatch(r'\d+\.\d+', translated):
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


def build_editions(root, paths, base):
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
        source = (root/path).read_text()
        # The homepage and article hubs are also input templates for the next build.
        clean = re.sub(r'<details class="languages">.*?</details>|<a class="language"[^>]*>.*?</a>'
                       r'|<link rel="alternate" hreflang="[^"]+"[^>]*>', '', source, flags=re.S)
        depth = '../' * len(Path(path).parent.parts)
        urls = {key:base + join(key,path).removesuffix('index.html') for key in LANGUAGES}
        links = ''.join(f'<link rel="alternate" hreflang="{LANGUAGES[key][0]}" href="{url}">'
                        for key,url in urls.items())
        film = re.search(r'data-film="[^"]+".*?<script type="application/json">(.*?)</script>',clean,re.S)
        for code in LANGUAGES:
            html = clean
            if code:
                edition = editions[code]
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
                if code!='es' and path.startswith('films/'):
                    subtitle = f'../../../films/{path.split("/")[1]}/captions/widescreen-{code}.vtt'
                    html = html.replace('download>'+edition.translate('Download MP4')+'</a>',
                        'download>'+edition.translate('Download MP4')+'</a>'+f'<a href="{subtitle}" download>WebVTT</a>')
                if code!='es' and path=='index.html':
                    link = f'../films/three-points/captions/short-{code}.txt'
                    watch = re.search(r'<a class="watch-link".*?</a>',html,re.S)[0]
                    html = html.replace(watch, watch +
                        f'<span class="short-transcript"><a href="{link}">{edition.translate("Read the transcript")}</a>'
                        f' · <a href="{link[:-4]}.vtt" download>WebVTT</a></span>',1)
            html = html.replace('</head>',links+'</head>').replace('</nav>', menu(code,path)+'</nav>')
            dest = root/code/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text(html)
            pages.append(join(code,path))
    return pages
