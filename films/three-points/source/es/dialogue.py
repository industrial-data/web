"""One performance per line of the picture lock, sometimes spanning several captions."""
import json
from pathlib import Path

RATE = 24000
SHORT = Path("cuts.json").is_file()
DURATION = 117 if SHORT else 280
CREDITS = 101.5 if SHORT else 271.37
ROLES = {"E": "Elena Marín", "T": "Tom Ellis", "M": "Ruth Shaw"}


def lines():
    lock = json.loads(Path("lock.json").read_text())
    if SHORT:
        phrases = Path("cc.txt").read_text().splitlines()
        if len(phrases) != len(lock):
            raise ValueError("The Short needs one caption row per performance")
    else:
        cues = json.loads(Path("cues.json").read_text())
        cursor = 0
    for i, (start, _, role, *_) in enumerate(lock):
        stop = lock[i + 1][0] if i + 1 < len(lock) else CREDITS
        if SHORT:
            yield start, stop, role, phrases[i].replace("|", " ").replace("/", " ")
            continue
        # The first subtitle leads the voice by 58 ms.
        if abs(cues[cursor][0] - (start - .058)) > .001:
            raise ValueError(f"Missing caption for line {i}")
        parts = []
        while cursor < len(cues) and cues[cursor][0] < stop - .06:
            a, b, speaker, text = cues[cursor]
            if speaker != role or not 0 <= a < b <= stop:
                raise ValueError(f"Invalid caption {cursor + 1} for line {i}")
            parts.append(text)
            cursor += 1
        yield start, stop, role, " ".join(parts)
    if not SHORT and cursor != len(cues):
        raise ValueError("Unused captions after the last line")


def timestamp(seconds):
    ms = round(seconds * 1000)
    return f"00:{ms // 60000:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def short_cues():
    # The Spanish Short uses its own phrase boundaries within the English cuts.
    changes = {0: [1.97], 3: [8.44], 4: [12.02], 8: [20.37], 11: [27.43],
               12: [31.19], 18: [43.84], 20: [49.62], 21: [52.16, 53.55],
               23: [58.70], 24: [62.61], 29: [76.72], 31: [81.58], 32: [85.26],
               33: [89.72], 34: [94.91], 35: [99.88]}
    cues = []
    rows = Path("cc.txt").read_text().splitlines()
    for i, (start, stop, role, _) in enumerate(lines()):
        parts = rows[i].split("|")
        times = [start - .055, *changes.get(i, []), stop - .073]
        for a, b, part in zip(times[:-1], times[1:], parts, strict=True):
            if a >= b or part.count("/") > 1:
                raise ValueError(f"Invalid Short caption in row {i}")
            cues.append([round(a, 3), round(b, 3), role, part.split("/")])
    Path("cues.json").write_text(json.dumps(cues, ensure_ascii=False))
    return [(a, b, role, " ".join(parts)) for a, b, role, parts in cues]


def write_captions():
    cues = short_cues() if SHORT else json.loads(Path("cues.json").read_text())
    srt = [f"{i}\n{timestamp(a)} --> {timestamp(b)}\n{text}\n"
           for i, (a, b, _, text) in enumerate(cues, 1)]
    title = "Tres-puntos-menos-Short" if SHORT else "Tres-puntos-menos"
    Path(f"out/{title}.es.srt").write_text("\n".join(srt))
    duration = "01:57" if SHORT else "04:40"
    script = ["TRES PUNTOS MENOS" + ("  ·  VERSIÓN VERTICAL" if SHORT else ""),
              f"Guion de doblaje en español de España  ·  {duration}", "",
              "Elena Marín  ·  Ingeniera de procesos", "Tom Ellis  ·  Ingeniero sénior de procesos",
              "Ruth Shaw  ·  Directora de planta", ""]
    for start, _, role, text in lines():
        script.append(f"{timestamp(start)[:-1]}   {ROLES[role]:15}    {text}")
    if SHORT:
        script.extend(["", "00:01:41,50   Música y referencias bibliográficas", "00:01:57,00   Fin"])
    filename = "Guion-Short-es.txt" if SHORT else "Guion-es.txt"
    (Path("out") / filename).write_text("\n".join(script) + "\n")
