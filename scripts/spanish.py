"""Generate parallel /es/ pages without changing data keys, citations or lesson slugs."""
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


def resource(url, path):
    # HTML links stay within /es/. Media, papers and other resources live at the root.
    if url.startswith(('https:', 'http:', '#')) or url.split('#')[0].endswith('.html'):
        return url
    # Each dub gets the hash of its own files after translation.
    url = url.split('?v=', 1)[0]
    target = normpath(join(dirname(path), url))
    if target.startswith('assets/film-stills/'):
        target = target.replace('film-stills/', 'film-stills/es-')
    localized = {
        'films/three-points/watch/short.mp4': 'films/three-points/watch/short-es.mp4',
        'films/three-points/watch/widescreen.mp4': 'films/three-points/watch/widescreen-es.mp4',
        'films/three-points/watch/short.webp': 'films/three-points/watch/short-es.webp',
        'films/three-points/watch/widescreen.webp': 'films/three-points/watch/widescreen-es.webp',
        'films/three-points/captions/Recording-script.txt': 'films/three-points/captions/Guion-es.txt',
        'films/ten-high/watch/widescreen.mp4': 'films/ten-high/watch/widescreen-es.mp4',
        'films/ten-high/watch/widescreen.webp': 'films/ten-high/watch/widescreen-es.webp',
        'films/ten-high/captions/Recording-script.txt': 'films/ten-high/captions/Guion-es.txt',
        'films/the-fourth-point/watch/widescreen.mp4': 'films/the-fourth-point/watch/widescreen-es.mp4',
        'films/the-fourth-point/watch/widescreen.webp': 'films/the-fourth-point/watch/widescreen-es.webp',
        'films/the-fourth-point/captions/Recording-script.txt': 'films/the-fourth-point/captions/Guion-es.txt',
    }
    return relpath(localized.get(target, target), join('es', dirname(path)))


def write_labels(root):
    # Share terms with the interactive charts. Do not send the lesson text to the browser again.
    script = root/'assets/spanish.js'
    block = json.dumps(TERMS, ensure_ascii=False, indent=2)
    script.write_text(re.sub(r'/\* labels \*/.*?/\* /labels \*/',
                             lambda _: '/* labels */'+block+'/* /labels */', script.read_text(), flags=re.S))


def write_subtitles(root):
    """The first film and Short share their picture timing with the Spanish cuts."""
    folder = root/'films/three-points/captions'
    for kind, suffix in [('widescreen', ''), ('short', '-Short')]:
        srt = (folder/f'Tres-puntos-menos{suffix}.es.srt').read_text()
        blocks = ['WEBVTT']
        for cue in srt.strip().split('\n\n'):
            _, timing, text = cue.split('\n', 2)
            blocks.append(timing.replace(',', '.') + ' line:3%\n' + text)
        (folder/f'{kind}-es.vtt').write_text('\n\n'.join(blocks)+'\n')
