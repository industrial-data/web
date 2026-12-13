from pathlib import Path

src = Path("../../../../the-fourth-point/source/mix.py").read_text()
exec(src[: src.index("# Score,")])
lines = json.load(open("dialogue.json"))
for i, (at, end, k, s) in enumerate(lines):
    if i in (5, 7, 9, 14, 39, 69, 75, 82, 87):
        tic(at - 0.137, 0.052, -0.27)
        wh(at - 0.122, 0.176, 0.022, 0.31, 650, 5900)
        wh(end - 0.07, 0.182, 0.021, 0.24, 500, 5100)
exec(src[src.index("def at(i)") : src.index("for a in [1.01")])
exec(src[src.index("for i in [3,20,23") : src.index("for a in (338,")])
wavfile.write("../../work/ambience.wav", R, bed * 0.94 + sfx * 0.74)
