from split import *
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d

rng = np.random.default_rng(77)


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], fs=R, btype="bandpass", output="sos"), x)


def rms(x):
    return np.sqrt(np.mean(x * x))


def trim(x):
    i = np.flatnonzero(abs(x) > max(0.002, abs(x).max() * 0.007))
    return x[max(0, i[0] - round(0.025 * R)) : i[-1] + round(0.046 * R)]


def tighten(x, goal):
    # Shorten pauses first, keep the natural consonants and tails.
    x = trim(x)
    sl = [(a, b, b - a - 0.145) for a, b in silence(x, -41) if b - a > 0.16]
    need = max(0, len(x) / R - goal * 1.03)
    if sl and need > 0:
        pct = min(1.0, need / sum(d for a, b, d in sl))
        for a, b, d in reversed(sl):
            start = round(((a + b - d * pct) * 0.5) * R)
            end = start + round(d * pct * R)
            alpha = np.linspace(0, 1, 240)
            x = np.r_[
                x[:start],
                x[start : start + 240] * (1 - alpha) + x[end : end + 240] * alpha,
                x[end + 240 :],
            ]
    speed = np.clip(len(x) / (goal * R), 0.897, 1.58)
    if abs(speed - 1) > 0.021:
        x = np.frombuffer(
            sp.check_output(
                [
                    os.environ["FF"],
                    "-v",
                    "error",
                    "-f",
                    "f32le",
                    "-ar",
                    str(R),
                    "-ac",
                    "1",
                    "-i",
                    "-",
                    "-filter:a",
                    f"atempo={speed:.6f}",
                    "-f",
                    "f32le",
                    "-",
                ],
                input=x.astype("<f4").tobytes(),
            ),
            "<f4",
        ).copy()
    x[:240] *= np.linspace(0, 1, 240)
    x[-720:] *= np.linspace(1, 0, 720)
    return x, speed


takes = {}
edits_by_take = json.load(open("cuts.json"))
# Use only the marked lines of each pickup. Keep the others in the original take.
groups = json.load(open("groups.json"))
for name in sorted(edits_by_take, key=lambda g: g.startswith("fix")):
    group = groups[name]
    edits = edits_by_take[name]
    raw = read(name + ".mp3")
    assert len(group["ids"]) == len(edits) - 1
    for key, a, b in zip(group["ids"], edits, edits[1:]):
        if key in group.get("use", group["ids"]):
            takes[key] = raw[round(a * R) : round(b * R)]

assert sorted(takes) == list(range(len(scripts)))
bus = np.zeros((392 * R, 2), "f")
dry = np.zeros(392 * R, "f")
Path("../../work/takes").mkdir(exist_ok=True)
for i, (start, end, k, phrase) in enumerate(scripts):
    x = takes[i]
    nextline = scripts[i + 1][0] if i + 1 < len(scripts) else 367.66
    radio = i in [5, 7, 9, 14, 39, 69, 75, 82, 87]
    length = end - start
    allowance = min(0.125, max(0, nextline - end - 0.23), max(0, len(trim(x)) / R - length * 1.08))
    if radio or i in [81, 84, 86, 101, 102]:
        allowance = 0
    y, speed = tighten(x, length + allowance)
    stop = start + len(y) / R
    print(
        f"{i:02} {k} {start:7.3f} {stop:7.3f} /{end:7.3f} tempo {speed:5.3f} gap {nextline - stop:.2f} {phrase}",
        flush=True,
    )
    assert stop < nextline - 0.09
    a = round(start * R)
    wavfile.write(f"../../work/takes/{i:02}-{k}.wav", R, y.astype("f"))
    y = band(y, 75 if k == "T" else 85, 15100)
    y /= rms(y)
    dry[a : a + len(y)] = y * 0.106
    if radio:
        y = band(y, 285, 4200)
    # Mild dialogue compression with slower gain movement, leave sibilants and breaths intact.
    y /= rms(y)
    env = np.sqrt(
        gaussian_filter1d(np.mean(np.pad(y * y, (0, -len(y) % 240)).reshape(-1, 240), 1), 7)
    )
    y /= np.interp(np.arange(len(y)) / 240, np.arange(len(env)), np.maximum(0.7, env) ** 0.34)
    y = np.tanh(y * 0.24)
    y *= (
        0.113 if radio else (0.12 if i in (81, 83, 84, 95, 96, 97, 98, 99, 100, 101, 102) else 0.133)
    ) / rms(y)
    pan = {"T": -0.056, "E": 0.052, "M": 0, "A": 0.039, "L": 0.055}[k]
    for side, sgn in enumerate([-1, 1]):
        bus[a : a + len(y), side] += y * np.sqrt(1 + pan * sgn)
        t = np.arange(int(R * 0.28)) / R
        ir = (
            band(rng.standard_normal(len(t)), 260, 5700)
            * np.exp(-19 * t)
            * np.clip(t / 0.016, 0, 1)
        )
        ir *= (0.022 if radio else 0.048) / np.linalg.norm(ir)
        ir[round((0.022 + sgn * 0.004) * R)] += 0.036
        tail = fftconvolve(y, ir)
        bus[a : a + len(tail), side] += tail

p = np.maximum(abs(bus) - 0.42, 0)
bus = np.sign(bus) * (np.minimum(abs(bus), 0.42) + 0.212 * np.tanh(p / 0.212))
wavfile.write("../../work/dialogue-en.wav", R, bus.astype("f"))
wavfile.write("../../work/dry.wav", R, dry)
