"""Conform the Cycles passes once for every language. No English overlay or audio."""
import json
import sys
from pathlib import Path
import cv2 as cv
from prepare import MEDIA, FILMS

BASE = FILMS / 'blender'
CACHE = MEDIA / 'localized/cache'


def original(cut):
    sys.path.insert(0, str(BASE / 'three-points'))
    import finish, short

    cuts, files, frames = ((finish.EDL, finish.inputs, finish.pictures) if cut == 1
                           else (short.vertical, short.files, short.pictures))
    for shot in range(len(cuts) - 1):
        for pic in frames(shot, files(shot)):
            yield shot, cv.cvtColor(pic, cv.COLOR_BGR2RGBA), []


def sequel(cut):
    sys.path.insert(0, str(BASE / ('ten-high' if cut == 2 else 'the-fourth-point')))
    import finish

    for shot in range(len(finish.CUTS) - 1):
        for pic in finish.images(shot, finish.paths(shot)):
            yield shot, cv.cvtColor(pic, cv.COLOR_BGR2RGBA), []


def portrait(cut):
    import portrait_edit as edit
    from PIL import ImageDraw

    def label(d, x, y, line, px, fill=edit.WHITE, weight='Bold', anchor='ls', width=904):
        labels.append([x, y, line, px, fill, weight, anchor, width])

    def score(d, xy, text, font, fill, stroke_fill, stroke_width, anchor):
        labels.append([*xy, text, font.size, fill, 'Black', anchor, 160, stroke_fill, stroke_width])

    # The original backdrop caches the episode title. Replay it on every chart.
    edit.text = label
    ImageDraw.ImageDraw.text = score
    i = cut - 3
    labels = []
    edit.backdrop(i)
    header = labels[:]
    for shot, frame in edit.sequence(i):
        labels = [] if shot in edit.CAMERA[i] else header.copy()
        im = edit.frame(i, shot, frame)
        yield shot, im.convert('RGBA').tobytes(), labels


def cache(cut):
    CACHE.mkdir(exist_ok=True, parents=True)
    index = []
    frames = original if cut in (1, 4) else sequel if cut < 4 else portrait
    raw = CACHE / f'{cut}.rgba'
    with raw.open('wb') as stream:
        for shot, pic, labels in frames(cut):
            w, h = (1080, 1920) if isinstance(pic, bytes) else pic.shape[1::-1]
            index.append([shot, stream.tell(), w, h, labels])
            stream.write(pic)
            if len(index) % 600 == 0:
                print(cut, len(index), flush=True)
    assert len(index) == [0,280,372,392,117,128,139][cut] * 24
    raw.with_suffix('.json').write_text(json.dumps(index, ensure_ascii=False))
    print(cut, len(index), 'ready', flush=True)


if __name__ == '__main__':
    cache(int(sys.argv[1]))
