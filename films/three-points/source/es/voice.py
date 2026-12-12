"""Re-record the Spanish dialogue with the two es_ES Piper models."""
import json
import os
from pathlib import Path
import subprocess

import numpy as np
import onnx
from onnx import numpy_helper
import onnxruntime as rt
import parselmouth
from parselmouth.praat import call
from piper_tts import PiperVoice, SynthesisConfig
from piper_tts.config import PiperConfig
from scipy.signal import resample_poly

from dialogue import DURATION, RATE, SHORT, lines

MODELS = Path(os.environ["PIPER_DIR"])
NUMBERS = {
    "67,14": "sesenta y siete coma catorce",
    "70,65 %": "setenta coma sesenta y cinco por ciento",
    "70,7 %": "setenta coma siete por ciento",
    "70,4 %": "setenta coma cuatro por ciento",
    "70 %": "setenta por ciento",
    "253": "doscientas cincuenta y tres", "23": "veintitrés", "400": "cuatrocientos",
    "66,5 grados": "sesenta y seis grados y medio",
    "8 %": "ocho por ciento", "76": "setenta y seis", "IA": "i a",
}

# These are length factors inside the speech model, in picture order.
LENGTH = [
    .915, .92, 1.07, 1.01, 1.20, 1.08, .98, 1., .94, 1.01,
    1.16, .90, .98, 1., 1.06, 1.04, 1., 1.08, 1.17, .94,
    .90, .94, 1., .91, 1.14, 1.03, .86, 1.035, 1.02, .87,
    1.24, 1., 1.18, .93, 1.18, .86,
] if SHORT else [
    1.07, 1.12, .95, 1.26, .97, 1.19, 1.09, 1., .89, 1.04,
    .975, 1.20, 1.03, 1.26, 1.02, 1.17, 1.01, 1.14, 1., 1.04,
    1.03, 1.16, .95, 1.20, .96, .975, 1.17, 1.01, 1.13, 1.03,
    1.18, 1.09, .93, 1.03, 1., 1.15, 1.06, .975, .96, .925,
    1.015, 1.08, 1., 1.09, 1.04, 1.18, 1.19, 1., 1., 1.10,
    1., 1.06, .94, 1.04, .91, 1.11, 1.04, 1.17, 1.04, 1.13,
    1.2, 1.19, .93, .97, 1.26, 1.08, 1.22, .965, 1.1, .95,
]
PAUSE = ({31: .22, 33: .14} if SHORT else
         {0: .19, 7: .15, 12: .20, 17: .22, 41: .21, 49: .19, 56: .20, 60: .23, 65: .34})

# A separate session for pickups keeps the other approved takes unchanged.
# These pronunciations are only for speech. The written lines stay in cues.json.
PICKUPS = {} if SHORT else {
    7: (.989, "Cerrad", "[[θerˈað]]"),
    10: (.962, "cierran la", "[[θjˈeran la]]"),
    54: (.873, "% en esta zona", "%, en esta zona"),
    58: (1.074, "de poco", "[[de pˈoko]]"),
}


def load(name):
    path = MODELS / f"es_ES-{name}-medium.onnx"
    config = PiperConfig.from_dict(json.loads(Path(str(path) + ".json").read_text()))
    if config.sample_rate != 22050 or config.espeak_voice != "es":
        raise ValueError(f"Incorrect Spanish model configuration for {path}")
    model = onnx.load(path)
    if name == "sharvard":
        # Cast Ruth and Elena at different points along the model's speaker axis.
        # This conditions the synthesis before any audio is generated.
        speakers = next(w for w in model.graph.initializer if w.name == "emb_g.weight")
        m, f = numpy_helper.to_array(speakers)
        cast = np.stack([m + .535*(f-m), m + 1.16*(f-m)])
        speakers.CopyFrom(numpy_helper.from_array(cast, speakers.name))
    opts = rt.SessionOptions()
    opts.intra_op_num_threads = 3
    return PiperVoice(rt.InferenceSession(model.SerializeToString(), opts,
                                          providers=["CPUExecutionProvider"]), config)


def question(wave, semitones):
    """Raise the last voiced syllable of direct questions in the declarative SHARVARD corpus."""
    sound = parselmouth.Sound(wave, 22050)
    manipulation = call(sound, "To Manipulation", .01, 110, 410)
    tier = call(manipulation, "Extract pitch tier")
    indices = range(1, call(tier, "Get number of points") + 1)
    if len(indices) < 5:
        return wave
    times = np.array([call(tier, "Get time from index", i) for i in indices])
    pitch = np.array([call(tier, "Get value at index", i) for i in indices])
    span = min(.36, .65 * (times[-1] - times[0]))
    r = np.clip(1 - (times[-1] - times)/span, 0, 1)
    target = np.median(pitch) * 2**(semitones/12)
    call(tier, "Remove points between", 0, sound.duration)
    for t, f in zip(times, pitch + (target-pitch)*r*r*(3-2*r)):
        call(tier, "Add point", t, f)
    call([tier, manipulation], "Replace pitch tier")
    return call(manipulation, "Get resynthesis (overlap-add)").values[0]


def character(wave, role):
    """Keep Elena's brighter, more animated delivery distinct from Ruth's lower register."""
    formant, pitch, span = {"E": (1.052, 1.054, 1.10), "M": (.968, .90, 1.05)}[role]
    sound = parselmouth.Sound(wave, RATE)
    frequency = sound.to_pitch(.01, 85, 420).selected_array["frequency"]
    median = np.median(frequency[frequency > 0])
    return call(sound, "Change gender", 85, 420, formant, median * pitch, span, 1.).values[0]


def perform(voice, role, text, length, pause):
    for number, spoken in NUMBERS.items():
        text = text.replace(number, spoken)
    if role == "T":
        # Keep the diphthong in caudal and articulate the starts of stressed words.
        text = (text.replace("baja, caudal", "baja. caudal")
                .replace("caudal.", "[[kawðˈal.]]").replace("caudal", "[[kawðˈal]]")
                .replace("gana el", "[[ɣˈana]] el").replace("se anulan.", "[[sˌe anˈulan.]]")
                .replace("¿Cuándo lo", "¿Cuándo, lo"))
    if SHORT and text == "Enséñales uno.":
        text = "[[ensˈeɲa les ˈuno.]]"
    chunks = []
    config = SynthesisConfig(speaker_id=int(role == "E"), length_scale=length,
                             noise_scale=.52, noise_w_scale=.29)
    for sentence in voice.synthesize(text, config):
        wave = sentence.audio_float_array
        if role != "T" and sentence.phonemes[-1] == "?":
            wave = question(wave, 3.8 if role == "M" else 3.2)
        active = np.flatnonzero(abs(wave) > .009)
        if not len(active):
            raise ValueError(f"Empty take for {text}")
        wave = wave[max(0, active[0]-760):active[-1]+1080]
        if chunks:
            chunks.append(np.zeros(round(pause * 22050)))
        chunks.append(wave)
    take = resample_poly(np.concatenate(chunks), RATE, 22050)
    return take if role == "T" else character(take, role)


def record():
    rt.set_seed(177)
    cast = {"T": load("davefx"), "E": load("sharvard")}
    cast["M"] = cast["E"]
    script = list(lines())
    takes = []
    for i, ((start, stop, role, text), length) in enumerate(zip(script, LENGTH, strict=True)):
        limit = round((stop - start - .125) * RATE)
        for attempt in range(4):
            take = perform(cast[role], role, text, length, PAUSE.get(i, .09))
            if len(take) <= limit:
                break
            length *= .985 * limit / len(take)
            if length < .76:
                raise ValueError(f"Shorten line {i} to keep a natural pace")
        else:
            raise ValueError(f"Retake line {i} to clear the next cue")
        takes.append((take, length))
    if PICKUPS:
        rt.set_seed(101)
        voice = load("sharvard")
        for i, (length, written, spoken) in PICKUPS.items():
            start, stop, role, text = script[i]
            if written in text and role in ("E", "M"):
                replacement = perform(voice, role, text.replace(written, spoken), length, PAUSE.get(i, .09))
                if len(replacement) > round((stop - start - .125) * RATE):
                    raise ValueError(f"Retake line {i} to clear the next cue")
                takes[i] = replacement, length
    track = np.zeros(RATE * DURATION, dtype="<i2")
    for i, ((start, stop, role, text), (take, length)) in enumerate(zip(script, takes, strict=True)):
        offset = round(start * RATE)
        print(f"{i:02} {role} {len(take)/RATE:.3f} {stop-start:.3f} {length:.3f} {text}", flush=True)
        track[offset:offset+len(take)] = np.rint(take * (30000 / np.max(abs(take))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1",
                    "-i", "-", "-compression_level", "10", "voices.flac"], input=track.tobytes(), check=True)


if __name__ == "__main__":
    record()
