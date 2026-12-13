"""Verify caption text, media timing, language tags and audio for the Kokoro dubs."""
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
CODES = {'fr':'fra', 'it':'ita', 'pt-br':'por', 'ja':'jpn', 'zh':'zho', 'hi':'hin'}


def seconds(stamp):
    hh, mm, ss = stamp.split(':')
    return int(hh)*3600 + int(mm)*60 + float(ss)


def check_script(base, film, terms):
    dialogue = TIMES[film]
    rows = dialogue + CARDS[film]
    script = base.with_suffix('.txt').read_text().splitlines()[2:]
    header, *cues = base.with_suffix('.vtt').read_text().strip().split('\n\n')
    assert header=='WEBVTT' and len(cues)==len(rows), base
    last = 0
    for i, (row, cue) in enumerate(zip(rows,cues)):
        timing, line = cue.splitlines()
        assert timing.endswith(' line:3%'), (base, i, timing)
        start, end = map(seconds, timing.removesuffix(' line:3%').split(' --> '))
        expected = terms[row[-1]]
        assert last <= start < end <= DURATIONS[film], (base, i, timing)
        assert abs(start-row[0])<.05, (base, i, timing)
        assert line.split(' · ', 1)[-1]==expected, (base, i, line)
        assert script[i].endswith('   '+expected), (base, i, script[i])
        last = end


def check_media(path, film, lang):
    duration = DURATIONS.get(film,120)
    with av.open(str(path)) as clip:
        assert abs(clip.duration/1e6-duration)<.10, path
        audio, = clip.streams.audio
        if film in DURATIONS:
            video, = clip.streams.video
            assert video.frames == duration*24, path
            assert video.average_rate == 24, path
            assert video.metadata.get('language') == CODES[lang], path
            assert audio.metadata.get('language') == CODES[lang], path
            assert (video.codec_context.width,video.codec_context.height) == ((540,960) if film=='short' else (960,540)), path
        sound = np.concatenate([frame.to_ndarray().ravel() for frame in clip.decode(audio=0)])
        rate = audio.codec_context.sample_rate
        assert np.isfinite(sound).all() and abs(len(sound)/rate-duration)<.10, path
        for start, end, role, text in TIMES[film]:
            cue = sound[round(start*rate):round(end*rate)]
            assert np.max(np.abs(cue))>.005, (path, start, text)


if __name__ == '__main__':
    graphics = json.loads((I18N/'film-graphics.json').read_text())
    assert graphics['languages'] == list(CODES)
    for key, values in graphics['labels'].items():
        assert len(values)==len(CODES) and all(v.strip() for v in values), key
        assert all(key.count('#')==v.count('#') for v in values), key
    for lang in sys.argv[1:] or CODES:
        terms = json.loads((I18N/f'{lang}.json').read_text())
        for title in ('Three Points','Ten High','The Fourth Point'):
            assert graphics['labels'][title.upper()][graphics['languages'].index(lang)] == terms[title]
        for film in TIMES:
            if film in DURATIONS:
                folder = ROOT/'films'/('three-points' if film=='short' else film)
                name = ('short' if film=='short' else 'widescreen')+'-'+lang
                check_script(folder/'captions'/name,film,terms)
                path = folder/'watch'/(name+'.mp4')
            else:
                path = ROOT/'assets/narration'/f'{lang}-{film}.mp3'
            check_media(path,film,lang)
        print(lang, 'passed', flush=True)
