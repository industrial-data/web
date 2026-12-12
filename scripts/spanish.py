"""Generate parallel /es/ pages without changing data keys, citations or lesson slugs."""
from html import escape, unescape
from html.parser import HTMLParser
import json
from posixpath import normpath, relpath, dirname, join
from pathlib import Path
import re

CATALOG = Path(__file__).parent / 'es'
TERMS = json.loads((CATALOG/'terms.json').read_text())
HOME = json.loads((CATALOG/'home.json').read_text())
MESSAGES = TERMS.copy()
for path in sorted(CATALOG.glob('*.json')):
    if path.name not in ('home.json', 'terms.json'):
        MESSAGES.update(json.loads(path.read_text()))
for key, value in HOME.items():
    MESSAGES.setdefault(key, value)


def translate(text):
    key = ' '.join(text.split())
    if key in MESSAGES:
        return MESSAGES[key]
    # Titles, navigation and accessibility labels share the same translated names.
    for prefix, replacement in (
        ('← ', '← '), ('Data preview · ', 'Vista previa · '),
        ('Watch the two-minute summary of ', 'Ver el resumen de dos minutos de '),
        ('Read the source · PDF page ', 'Consultar la fuente · PDF pág. '),
        ('Section ', 'Sección '),
        ('Paper, p. ', 'Artículo, pág. '), ('Chapter · p. ', 'Capítulo · pág. '),
        ('Noise paper · p. ', 'Artículo sobre ruido · pág. '), ('Review · p. ', 'Revisión · pág. '),
    ):
        if key.startswith(prefix):
            return replacement + translate(key[len(prefix):])
    if re.fullmatch(r'Batch [0-9]+', key):
        return key.replace('Batch ', 'Lote ')
    if key.startswith('Jump to '):
        scene, time = key[8:].rsplit(', ', 1)
        return 'Ir a ' + translate(scene) + ', ' + time
    if key.startswith('Compare ') and key.endswith(' with yield'):
        return 'Comparar ' + key[8:-11] + ' con el rendimiento'
    if key.endswith(' on LinkedIn'):
        return key[:-12] + ' en LinkedIn'
    if key.endswith(' →'):
        return translate(key[:-2]) + ' →'
    for separator in (' | ', ' · '):
        if separator in key:
            return separator.join(translate(part) for part in key.split(separator))
    return key


def translated_json(raw, base):
    data = json.loads(raw)
    if isinstance(data, dict) and '@type' in data:
        if data['@type'] == 'ItemList':
            data['name'] = 'Publicaciones de ciencia de datos industrial'
            for item in data['itemListElement']:
                item['url'] = item['url'].replace(base, base+'es/')
        else:
            for field in ('url', 'isPartOf'):
                if field in data:
                    data[field] = data[field].replace(base, base+'es/')
            data['description'] = translate(data['description'])
            if data['@type'] == 'LearningResource':
                data.update(name=translate(data['name']), inLanguage='es', learningResourceType='Lección')
    elif isinstance(data, list) and data and 'captions' in data[0]:
        for scene in data:
            scene['title'] = translate(scene['title'])
            scene['captions'] = [translate(text) for text in scene['captions']]
            if 'description' in scene:
                scene['description'] = translate(scene['description'])
    else:
        return raw  # Leave embedded measurements and scenario identifiers untouched.
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')


def resource(url, path):
    # HTML links stay within /es/. Media, papers and other resources live at the root.
    if url.startswith(('https:', 'http:', '#')) or url.split('#')[0].endswith('.html'):
        return url
    # Each dub gets the hash of its own files after translation.
    if url.startswith(('watch/', 'captions/')):
        url = url.split('?v=', 1)[0]
    target = normpath(join(dirname(path), url))
    if target.startswith('assets/film-stills/'):
        target = target.replace('film-stills/', 'film-stills/es-')
    localized = {
        'films/three-points/watch/short.mp4': 'films/three-points/watch/short-es.mp4',
        'films/three-points/watch/widescreen.mp4': 'films/three-points/watch/widescreen-es.mp4',
        'films/three-points/captions/Recording-script.txt': 'films/three-points/captions/Guion-es.txt',
        'films/ten-high/watch/widescreen.mp4': 'films/ten-high/watch/widescreen-es.mp4',
        'films/ten-high/watch/widescreen.webp': 'films/ten-high/watch/widescreen-es.webp',
        'films/ten-high/captions/Recording-script.txt': 'films/ten-high/captions/Guion-es.txt',
        'films/the-fourth-point/watch/widescreen.mp4': 'films/the-fourth-point/watch/widescreen-es.mp4',
        'films/the-fourth-point/watch/widescreen.webp': 'films/the-fourth-point/watch/widescreen-es.webp',
        'films/the-fourth-point/captions/Recording-script.txt': 'films/the-fourth-point/captions/Guion-es.txt',
    }
    return relpath(localized.get(target, target), join('es', dirname(path)))


class SpanishPage(HTMLParser):
    """Preserve inline SVG, whitespace and source markup while translating visible text."""
    def __init__(self, base, path):
        super().__init__(convert_charrefs=False)
        self.base = base
        self.path = path
        self.output = []
        self.script = False

    def handle_starttag(self, tag, attrs):
        source = self.get_starttag_text()
        attributes = dict(attrs)
        # Dubbed editions include their own Spanish captions.
        if tag == 'track' and self.path in ('films/ten-high/index.html', 'films/the-fourth-point/index.html') and attributes.get('srclang') == 'es':
            return
        if tag == 'script':
            self.script = attributes.get('type') in ('application/json', 'application/ld+json')
        def attribute(match):
            name, raw = match.groups()
            value = unescape(raw)
            if name in ('href','src','poster'):
                value = resource(value, self.path)
            elif name in ('alt','aria-label','title','data-explanation') or (
                    name == 'content' and attributes.get('name') == 'description'):
                value = translate(value)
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
            self.output.append(translated_json(text, self.base))
        elif text.strip():
            translated = translate(text)
            if self.path == 'index.html':
                translated = HOME.get(text.strip(), translated)
                if re.fullmatch(r'\d+\.\d+', translated):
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


def bilingual(root, paths, base):
    # Share terms with the interactive charts. Do not send the lesson text to the browser again.
    script = root/'assets/spanish.js'
    block = json.dumps(TERMS, ensure_ascii=False, indent=2)
    script.write_text(re.sub(r'/\* labels \*/.*?/\* /labels \*/',
                             lambda _: '/* labels */'+block+'/* /labels */', script.read_text(), flags=re.S))
    for path in paths:
        english = root/path
        spanish = root/'es'/path
        spanish.parent.mkdir(parents=True, exist_ok=True)
        depth = '../' * len(Path(path).parent.parts)
        clean = re.sub(r'<a class="language"[^>]*>.*?</a>|<link rel="alternate" hreflang="(?:en|es)"[^>]*>', '', english.read_text())
        url = base + path.removesuffix('index.html')
        es_url = url.replace(base, base+'es/')
        links = f'<link rel="alternate" hreflang="en" href="{url}"><link rel="alternate" hreflang="es" href="{es_url}">'
        en_link = f'<a class="language" href="{depth}es/{path}" lang="es" hreflang="es">Español</a>'
        es_link = f'<a class="language" href="../{depth}{path}" lang="en" hreflang="en">English</a>'
        # Translate the transcript with the same individual cues as the player.
        film = re.search(r'data-film="[^"]+".*?<script type="application/json">(.*?)</script>', clean, re.S)
        if film:
            for scene in json.loads(film[1]):
                captions = scene['captions']
                MESSAGES[' '.join(captions)] = ' '.join(translate(cue) for cue in captions)
                if scene.get('description'):
                    MESSAGES[captions[0]+' '+scene['description']] = translate(captions[0])+' '+translate(scene['description'])
        parser = SpanishPage(base, path)
        parser.feed(clean.replace('&nbsp;', '\u00a0'))
        parser.close()
        translated = ''.join(parser.output).replace('<html lang="en">', '<html lang="es">')
        if 'assets/article-plots.js' in translated:
            script = f'<script defer src="../{depth}assets/spanish.js"></script>'
            translated = translated.replace('</head>', script+'</head>')
        translated = translated.replace(f'rel="canonical" href="{url}"',f'rel="canonical" href="{es_url}"')
        english.write_text(clean.replace('</head>', links+'</head>').replace('</nav>', en_link+'</nav>'))
        spanish.write_text(translated.replace('</head>', links+'</head>').replace('</nav>', es_link+'</nav>'))
