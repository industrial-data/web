"""Generate individual takes with the original East Quay cast plus Leo."""
from pathlib import Path
import hashlib, json, os
import numpy as np
from kokoro_onnx import Kokoro
from scipy.io import wavfile
import onnxruntime as rt

models = Path(os.environ["KOKORO_DIR"])
opts = rt.SessionOptions()
opts.intra_op_num_threads = 4
opts.inter_op_num_threads = 1
model = Kokoro.from_session(rt.InferenceSession(str(models / "kokoro-v1.0.onnx"),opts,
    providers=["CPUExecutionProvider"]), str(models / "voices-v1.0.bin"))
v = model.get_voice_style
cast = {"L":.77*v("am_puck")+.23*v("am_echo"), "E":.66*v("af_heart")+.34*v("af_bella"), "T":.72*v("am_michael")+.28*v("am_fenrir"),
        "M":.72*v("bf_emma")+.28*v("bf_alice"), "A":.74*v("af_sky")+.26*v("af_nova")}
takes = Path("work/takes")
takes.mkdir(parents=True, exist_ok=True)
lines = []
clock = 1.8
for i, line in enumerate(Path("source/story.txt").read_text().splitlines()):
    k,s,pause = line.split('|')
    txt = s.replace('’',chr(39)).replace('“','').replace('”','').replace('A I','AI').replace('seventy-one','seventy one').replace('sixty-nine','sixty nine').replace('thirty-four','thirty four')
    speed = {"L":1.02,"E":1.015,"T":1.016,"M":.987,"A":1.032}[k]+.014*np.cos(i*2.7) if len(s)>20 else .945
    key = hashlib.sha256((txt+str(speed)).encode()+cast[k].tobytes()).hexdigest()[:10]
    path = takes/f"{i:02}-{key}.wav"
    if not path.exists():
        wave,sr = model.create(txt,voice=cast[k],speed=float(speed),lang="en-gb" if k=="M" else "en-us")
        ix = np.flatnonzero(abs(wave)>.001)
        wave = wave[max(0,ix[0]-1440):ix[-1]+2100]
        wavfile.write(path,sr,wave.astype('float32'))
    else:
        sr,wave = wavfile.read(path)
    length = len(wave)/sr
    print(f"{i:2}  {clock:6.2f} {length:5.2f}  {k}  {s}",flush=True)
    lines.append([round(clock,3),round(clock+length,3),k,s.replace('A I','AI').replace("'",'’'),str(path)])
    clock += length+float(pause)
Path("work/dialog.json").write_text(json.dumps(lines))
print("Credits start",clock)
