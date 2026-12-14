"""Verify summary narration and the downloadable East Quay captions."""
import json
from pathlib import Path
import sys

import av
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / 'scripts/i18n'
TIMES = json.loads((I18N / 'timeline.json').read_text())
CARDS = json.loads((I18N / 'cards.json').read_text())
DURATIONS = {'short':117, 'three-points':280, 'ten-high':372, 'the-fourth-point':392}
CODES = {'fr':'fra', 'it':'ita', 'pt-br':'por', 'ja':'jpn', 'zh':'zho', 'hi':'hin', 'de':'deu'}


def seconds(stamp):
    hh, mm, ss = stamp.split(':')
    return int(hh)*3600 + int(mm)*60 + float(ss)


def check_media(path, film, lang):
    duration = DURATIONS.get(film,120)
    with av.open(str(path)) as clip:
        assert abs(clip.duration/1e6-duration)<.10, path
        audio, = clip.streams.audio
        sound = np.concatenate([frame.to_ndarray().ravel() for frame in clip.decode(audio=0)])
        rate = audio.codec_context.sample_rate
        assert np.isfinite(sound).all() and abs(len(sound)/rate-duration)<.10, path
        for start, end, role, text in TIMES[film]:
            cue = sound[round(start*rate):round(end*rate)]
            assert np.max(np.abs(cue))>.005, (path, start, text)


if __name__ == '__main__':
    graphics = json.loads((I18N/'film-graphics.json').read_text())
    assert graphics['languages'] == [code for code in CODES if code != 'de']
    for key, values in graphics['labels'].items():
        assert len(values)==len(graphics["languages"]) and all(v.strip() for v in values), key
        assert all(key.count('#')==v.count('#') for v in values), key
    for lang in sys.argv[1:] or CODES:
        terms = json.loads((I18N/f'{lang}.json').read_text())
        for title in ('Three Points','Ten High','The Fourth Point'):
            if lang == 'de':
                slug = title.lower().replace(' ', '-')
                source, = (ROOT/'youtube/films').glob(f'*/{slug}.de.txt')
                assert terms[title] == source.read_text().split(' | ')[0]
            else:
                assert graphics['labels'][title.upper()][graphics['languages'].index(lang)] == terms[title]
        for folder in (ROOT/'youtube/films').glob('0*-*'):
            cut = folder.name[3:]
            slug = cut.removesuffix('-short')
            kind = 'short' if cut.endswith('-short') else 'widescreen'
            track = ROOT/'films'/slug/'captions'/f'{kind}-{lang}.srt'
            assert track.read_bytes() == (folder/f'{cut}.{lang}.srt').read_bytes()
        for film in TIMES.keys() - DURATIONS.keys():
            check_media(ROOT/'assets/narration'/f'{lang}-{film}.mp3',film,lang)
        print(lang, 'passed', flush=True)
