"""One radial section table in SI units for the visible rotor and contact solver."""

from pathlib import Path

RPM = 8.01
PITCH = 0.442
RADIUS = 0.856
HEIGHT = 1.48
SHAFT = 0.169
HUB = 0.192
RAKE = 0.78
# distance to axis, half span, tangential back and front offsets, in metres
# Front is the advancing side. The outer land carries a curved scraper strip.
PROFILE = [
    (0.174, 0.119, -0.058, 0.061),
    (0.203, 0.119, -0.066, 0.066),
    (0.237, 0.096, -0.058, 0.051),
    (0.351, 0.087, -0.065, 0.038),
    (0.475, 0.104, -0.082, 0.031),
    (0.558, 0.127, -0.101, 0.033),
    (0.633, 0.158, -0.123, 0.042),
    (0.720, 0.189, -0.128, 0.061),
    (0.785, 0.201, -0.106, 0.094),
    (0.807, 0.205, -0.081, 0.116),
    (0.820, 0.205, -0.052, 0.130),
    (0.835, 0.205, 0.048, 0.138),
]


def skew(j):
    return RAKE if j < 4 else -RAKE


def make_header(file):
    constants = dict(
        rpm=RPM, pitch=PITCH, liner=RADIUS, axis=HEIGHT, shaft=SHAFT, hub=HUB, rake=RAKE
    )
    lines = [f"constexpr float {k}={v}f;" for k, v in constants.items()]
    lines += (
        ["constexpr Section shape[]={"]
        + ["    {" + ",".join(f"{n}f" for n in row) + "}," for row in PROFILE]
        + ["};"]
    )
    Path(file).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    make_header(Path(__file__).parent / "work/section.h")
