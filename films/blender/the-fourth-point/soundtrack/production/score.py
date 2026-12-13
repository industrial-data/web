from backgrounds import *
import csv

foley.fill(0)
# The ring is already at rest when the opening shot begins.
scene("pump", 56.9, 6.6, -33, 0.27, 0, 1, 55, 6300, 0.26, 0.88)
scene("pump", 136.68, 6.9, -31, -0.23, 0, 1.04, 55, 6300, 0.23, 1.69)
scene("pump", 297.44, 10.6, -28, -0.26, 0, 0.94, 55, 6300, 0.1, 1.77)
scene("drawer", 259.72, 2.95, -29, 0.25, 0, 1, 100, 7600, 0.04)
scene("paper", 263.63, 2.45, -31, 0.2, 0.04, 1.03, 170, 9200, 0.04, 0.47)
scene("paper", 267.59, 1.5, -35, -0.12, 0.91, 0.93, 200, 8800, 0.04, 0.17)
scene("key", 337.01, 1.47, -25, 0.013, 0, 1.1, 130, 11300, 0.013, 0.26)
scene("horn", 338.02, 6, -29, -0.21, 0, 1, 55, 4400, 0.12, 1.3)
scene("horn", 363.58, 5.86, -26, 0.21, 0, 0.96, 50, 4600, 0.12, 1.05)
for t, d, c, p in [
    (74, 1.32, 0.68, 0.95),
    (90.4, 1.42, 0.37, 1),
    (107, 1.22, 0.28, 0.96),
    (153.5, 2.3, 0.25, 0.86),
    (197.9, 1.62, 1.09, 1.12),
    (218.54, 1.8, 0.12, 1),
    (257.18, 1.9, 0.05, 0.97),
    (275.36, 2.21, 0.34, 1),
    (325.62, 1.46, 1.12, 1.07),
]:
    scene("keys", t, d, -35, 0.18, c, p, 230, 6200, 0.043, 0.12)
for t, c, p, pan in [
    (139.19, 0.25, 1.10, -0.27),
    (142.09, 1.02, 0.97, -0.12),
    (144.54, 0.56, 1.01, 0.12),
    (305.76, 0.46, 0.91, 0.27),
]:
    scene("vials", t, 1.32, -29, pan, c, p, 220, 9000, 0.031, 0.31)
for t, c, p in [(337, 0.4, 0.92), (354, 2.2, 1.01), (370, 1.2, 0.89)]:
    scene("river", t, 19, -34, 0.1, c, p, 110, 6600, 1.8, 2.4)
scene("wake", 346.7, 11, -33, -0.28, 0, 1, 55, 4800, 0.92, 2.61)
scene("wake", 361.7, 13.7, -26, 0.31, 0, 0.94, 51, 5300, 1.53, 3.8)
save("scene-effects", foley)
suspense = np.zeros_like(foley)
raw = read("pulse.mp3")
for at, dbfs, rate, decay in [
    (30.82, -22.3, 0.96, 1.54),
    (74.53, -24.3, 1.01, 1.4),
    (137.86, -23.9, 1.05, 1.73),
    (171.43, -26, 0.87, 1.68),
    (252.95, -24.8, 1, 1.55),
    (295.66, -24.5, 0.87, 1.4),
    (297.47, -21, 0.97, 1.19),
    (305.91, -23.3, 0.81, 1.52),
]:
    y = band(resample_poly(raw, 100, round(rate * 100)), 29, 2500)
    t = np.arange(len(y)) / R
    y = level(
        y * np.exp(-decay * t) * np.clip(t / 0.018, 0, 1) * np.clip((t[-1] - t) / 0.43, 0, 1), dbfs
    )
    put(suspense, at, y)
save("suspense", suspense)
save("effects", wavfile.read("../../work/ambience.wav")[1])
# Open the film with the new chamber score. Bring back two themes from Film II
# for the model investigation and the last moments on the quay.
m = np.zeros((N, 2), "f")


def cue(file, at, start, length, points):
    x = band(read(file, 2)[round(start * R) : round((start + length) * R)], 37, 17800)
    x = x[: len(x) // 4800 * 4800]
    r = 10 * np.log10(
        1e-10 + gaussian_filter1d(np.mean(x.reshape(-1, 4800, 2) ** 2, axis=(1, 2)), 19)
    )
    gain = np.clip((-31.7 - r) * 0.79, -13, 19)
    x *= 10 ** (
        np.interp(np.arange(len(x)) / 4800, np.arange(len(gain)), gain).astype("f")[:, None] / 20
    )
    x = smooth_gain(x, points)
    j = round(at * R)
    m[j : j + len(x)] += x


old = "ten-high.mp3"
cue(
    "score.mp3",
    0,
    0,
    111,
    [
        (0, -26),
        (0.79, 2),
        (2, 0),
        (26, 0),
        (30, 1),
        (31.6, 6),
        (34.5, 5),
        (35.5, -1),
        (70, -1),
        (73.4, -5),
        (74.2, -17),
        (75.6, -12),
        (78, -1),
        (104, 0),
        (108, -8),
        (110.9, -70),
    ],
)
cue(
    old,
    105,
    72,
    122,
    [
        (0, -65),
        (3, -9),
        (6, -1),
        (30, -2),
        (33, 1),
        (42, -2),
        (65, -2),
        (68, -8),
        (74, -1),
        (87, -2),
        (111, 0),
        (116, -5),
        (121.9, -80),
    ],
)
cue(
    "score.mp3",
    220,
    98,
    118,
    [
        (0, -78),
        (3.3, -8),
        (7, 0.5),
        (30, 0),
        (33, 1.2),
        (40, -1),
        (52, -2),
        (57, 0),
        (70, 1),
        (76, -1),
        (77.5, -6),
        (84, -17),
        (86, -33),
        (90, -32),
        (92, -8),
        (94, 2.5),
        (99, 0),
        (110, -1),
        (115, -7),
        (117.9, -64),
    ],
)
cue(old, 334, 0, 31, [(0, -70), (3, -12), (5, -1), (17, -1), (24, -1), (27, -2), (30.9, -69)])
cue(old, 360, 340, 32, [(0, -80), (3.5, -6), (5, 5), (8, 6), (23, 6), (29, 2), (31.88, -80)])
m = 0.32 * np.tanh(m / 0.32)
save("music", m)
names = dict(A="Maya Ellis", T="Tom Ellis", M="Ruth Shaw", E="Elena Marín", L="Leo Grant")
actors = dict(A="Jessica", T="Roger", M="Alice", E="Sarah", L="Liam")
with open("../../soundtrack/dialogue-en.csv", "w") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "Line",
            "Start (s)",
            "Target end (s)",
            "Character",
            "Voice",
            "Voice ID",
            "Treatment",
            "English dialogue",
        ]
    )
    for i, (a, b, k, s) in enumerate(scripts):
        w.writerow(
            [
                i + 1,
                f"{a:.3f}",
                f"{b:.3f}",
                names[k],
                actors[k],
                json.load(open("groups.json"))[k + "0"]["voice_id"],
                "Radio" if i in (5, 7, 9, 14, 39, 69, 75, 82, 87) else "Room",
                s,
            ]
        )
