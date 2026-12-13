from split import *
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
from pathlib import Path

N = 392 * R


def smooth_gain(x, points):
    t, db = zip(*points)
    mesh = np.arange(len(x) // 480 + 1) * 0.01
    k = 10 ** (np.interp(mesh, t, db) / 20.0)
    return x * np.interp(np.arange(len(x)) / 480, np.arange(len(k)), k).astype("f")[:, None]


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], fs=R, btype="bandpass", output="sos"), x, axis=0).astype("f")


def db(x):
    return 10 * np.log10(1e-14 + np.mean(x * x))


def loud(x, ms=90):
    n = round(R * ms / 1000)
    step = n // 4
    p = np.r_[0, np.cumsum(x.astype("d") ** 2)]
    return 10 * np.log10(1e-13 + np.max((p[n::step] - p[:-n:step]) / n))


def level(x, target):
    x = x * 10 ** ((target - loud(x)) / 20)
    if abs(x).max() > 0.31:
        x = 0.37 * np.tanh(x / 0.37)
    return x


def put(mix, t, x, pan=0, gain=1):
    a = round(R * t)
    b = a + len(x)
    assert 0 <= a < b <= len(mix)
    mix[a:b] += x[:, None] * (gain * np.sqrt([1 - pan, 1 + pan]))


def scene(
    name,
    t,
    length,
    gain,
    pan=0,
    cue=0,
    pitch=1,
    lo=80,
    hi=7000,
    attack=0.09,
    release=0.14,
    width=0.12,
):
    src = read(name + ".mp3")
    if pitch != 1:
        src = resample_poly(src, 1000, round(pitch * 1000))
    y = band(src[round(cue * R) : round((cue + length) * R)], lo, hi)
    for z, s in [(y, attack), (y[::-1], release)]:
        n = min(round(s * R), len(y))
        z[:n] *= np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    y = level(y, gain)
    put(foley, t, y, pan)
    put(foley, t + 0.018, band(y, 300, 3900), -0.76 * pan - 0.12, width)
    put(foley, t + 0.039, band(y, 200, 2700), 0.55 * pan + 0.35, width * 0.53)
    print(
        f"{name:7} {t:7.3f} {len(y) / R:5.2f}s  peak {20 * np.log10(abs(y).max()):5.1f} sustained {loud(y):5.1f}"
    )


def save(name, x):
    print(name, np.max(abs(x)), db(x), flush=True)
    assert abs(x).max() < 0.89 and x.shape == (N, 2)
    dest = Path("..") / (name + ".flac")
    dest.parent.mkdir(exist_ok=True)
    sp.run(
        [
            os.environ["FF"],
            "-v",
            "error",
            "-y",
            "-f",
            "s16le",
            "-ac",
            "2",
            "-ar",
            str(R),
            "-i",
            "-",
            "-metadata",
            "title=The Fourth Point • " + name,
            "-c:a",
            "flac",
            "-compression_level",
            "8",
            dest,
        ],
        input=np.rint(x * 32768).astype("<i2").tobytes(),
        check=True,
    )


foley = np.zeros((N, 2), "f")
