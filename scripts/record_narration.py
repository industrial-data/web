"""Record the paper captions locally with Kokoro Heart, in sync with each scene’s captions."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import imageio_ffmpeg
import numpy as np
from kokoro_onnx import Kokoro
from onnxruntime import InferenceSession, SessionOptions

from paper_films import storyboard, SCENE_SECONDS

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_RATE = 24000


def render_cue(engine, caption, ffmpeg, slot):
    # Spell out technical symbols and numbers exactly as they should be heard.
    spoken = caption.replace('X3', 'X three').replace('pseudo-empirical', 'pseudo empirical')
    for digits, words in [('31', 'thirty-one'), ('61', 'sixty-one'),
                          ('83', 'eighty-three'), ('34', 'thirty-four')]:
        spoken = spoken.replace(digits, words)
    samples, rate = engine.create(spoken, voice='af_heart', speed=1.0, lang='en-us')
    if rate != SAMPLE_RATE:
        raise ValueError(f'Unexpected recording sample rate: {rate}')
    active = np.flatnonzero(np.abs(samples) > .001)
    if not len(active):
        raise ValueError(f'Empty voice cue: {caption}')
    # Keep the breaths and releases at both ends.
    samples = samples[max(0, active[0]-960):active[-1]+1440]
    target = slot - .22
    tempo = max(1, len(samples)/(rate*target))
    if tempo > 1.25:
        raise ValueError(f'Shorten this caption to keep the reading natural: {caption}')
    if tempo > 1:
        result = subprocess.run(
            [ffmpeg, '-v', 'error', '-f', 'f32le', '-ar', str(rate), '-ac', '1',
             '-i', 'pipe:0', '-af', f'atempo={tempo:.5f}', '-f', 'f32le', 'pipe:1'],
            input=samples.astype('<f4').tobytes(), stdout=subprocess.PIPE, check=True)
        samples = np.frombuffer(result.stdout, dtype='<f4')
    return samples


def record(paper, engine, ffmpeg, destination):
    scenes = storyboard(paper)
    track = np.zeros(len(scenes)*SCENE_SECONDS*SAMPLE_RATE, dtype='<f4')
    for index, scene in enumerate(scenes):
        slot = SCENE_SECONDS / len(scene['captions'])
        for j, caption in enumerate(scene['captions']):
            cue = render_cue(engine, caption, ffmpeg, slot)
            start_seconds = index*SCENE_SECONDS + j*slot
            start = round((start_seconds + .10)*SAMPLE_RATE)
            end = start + len(cue)
            if end > round((start_seconds + slot)*SAMPLE_RATE):
                raise ValueError(f'Cue overlaps the next caption: {caption}')
            track[start:end] = cue
            print(f'{paper} {index+1:02}.{j+1}: {len(cue)/SAMPLE_RATE:.2f} s', flush=True)
    track *= .88 / np.max(np.abs(track))
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination) as folder:
        result = Path(folder) / f'{paper}.mp3'
        subprocess.run(
            [ffmpeg, '-v', 'error', '-f', 'f32le', '-ar', str(SAMPLE_RATE), '-ac', '1',
             '-i', 'pipe:0', '-c:a', 'libmp3lame', '-b:a', '96k', '-metadata',
             'artist=Kokoro Heart (AI narration)', str(result)],
            input=track.tobytes(), check=True)
        result.replace(destination / result.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model_dir', type=Path, help='Directory with the Kokoro v1 ONNX model and voices')
    parser.add_argument('--paper', choices=('review', 'batch', 'noise'))
    args = parser.parse_args()
    options = SessionOptions()
    options.intra_op_num_threads = 4
    session = InferenceSession(str(args.model_dir/'kokoro-v1.0.onnx'), options,
                               providers=['CPUExecutionProvider'])
    engine = Kokoro.from_session(session, str(args.model_dir/'voices-v1.0.bin'))
    for paper in [args.paper] if args.paper else ['review', 'batch', 'noise']:
        record(paper, engine, imageio_ffmpeg.get_ffmpeg_exe(), ROOT/'assets'/'narration')
