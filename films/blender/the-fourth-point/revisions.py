"""Revisions to the third film only. Leave the research and reference timing intact."""

from plan import *

WORDS = {int(i): s for i,s in json.loads((HERE / "assets/math-cues.json").read_text()).items()}


def revise(cues):
    # The last reply carries across the cut from the quay to the ferry.
    # Keep the shot boundaries fixed while Tom turns towards Maya.
    assert len(cues) == 122 and cues[-1][2] == "T"
    revised = [[a, b, k, WORDS.get(i, s)] for i, (a, b, k, s) in enumerate(cues[:-1])]
    revised[113][:2] = [342.148, 345.065]
    revised[114][:2] = [345.065, 347.25]
    revised[115][:2] = [347.418, 348.42]
    revised.append([361.353, 363.708, "T", WORDS[121]])
    revised.append([364.023, 367.205, "T", WORDS[122]])
    return revised


def stage_editor():
    dest = REFERENCE / "work"
    updated = revise(json.load(open(dest / "cues.json")))
    (dest / "cues.json").write_text(json.dumps(updated, ensure_ascii=False, indent=2))
    raw = json.load(open(HERE / "soundtrack/production/dialogue.json"))
    for a, b, k, text in raw:
        spoken = " ".join(line for start, end, speaker, line in updated
                          if a <= (start+end)/2 <= b and speaker==k)
        assert spoken == text, (a, text, spoken)
    (dest / "dialogue.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2))
    people = {"A": "Maya", "L": "Leo", "T": "Tom", "E": "Elena", "M": "Ruth"}

    def stamp(t):
        ms = round(t * 1000)
        return f"00:{ms // 60000:02d}:{(ms // 1000) % 60:02d},{ms % 1000:03d}"

    (HERE / "soundtrack/The-Fourth-Point.en.srt").write_text(
        "".join(
            f"{i + 1}\n{stamp(a)} --> {stamp(b)}\n{people[k]}: {line}\n\n"
            for i, (a, b, k, line) in enumerate(updated)
        )
    )
    p = REFERENCE / "source/edit.cjs"
    code = (ORIGINAL / "source/edit.cjs").read_text()

    def splice(s, a, b, replacement):
        assert s.count(a) == s.count(b) == 1
        return s[: s.index(a)] + replacement + "\n" + s[s.index(b) :]

    code = code.replace("  panel(.87)", "  if(network)return profile(dt)\n  panel(.952)")
    # Keep overlay interiors opaque between adjacent dialogue segments.
    code = splice(code, "function fixed(", "function noise(", (HERE / "education.cjs").read_text())
    code = splice(code, "  const layers=[[571", "function draws(", "}")
    code = code.replace("THE COLUMN    /    RECALL","DISTILLATION COLUMN    /    RECALL")
    study = (HERE / "study.cjs").read_text().replace(
        "null /*REFITS_DATA*/", (HERE / "assets/refits.json").read_text()
    )
    code = splice(code, "function draws(", "function scales(", study)
    code = splice(code, "// Orthographic camera", "function credits(", (HERE / "surfaces.cjs").read_text())
    # Animate progress between archived observations, leaving reported values on measured rows.
    code = splice(
        code,
        "  const frame=mode==='length'",
        "  heading('PAPER    /    ONE SIMULATION'",
        """  const cursor=mode==='length'?9+15*ease(dt,.07,5.33):24+26*ease(dt,.05,4.59)
  const frame=Math.floor(cursor)""",
    )
    code = code.replace(
        "    path(a,c,5);dot(...a.at(-1),8.7,c)",
        """    if(frame<50){
      const frac=cursor-frame
      a.push([X(cursor),lerp(a.at(-1)[1],Y(bayes.rows[frame][5+j]),frac)])
    }
    path(a,c,5);dot(...a.at(-1),8.7,c)""",
    )
    code = code.replace("  overlay(mode,t,dt,len)", "  editedOverlay(idx,mode,t,dt,len)")
    code = code.replace("0.81 forecast", "0.76 forecast")
    code = code.replace("PAPER    /    ONE SIMULATION", "GAUSSIAN PROCESS    /    SIMULATION")
    code = code.replace("ROSENBROCK    /    PI     •     9 SEED POINTS", "9 STARTING POINTS")
    code = code.replace("text(['X1','X2','X3  /  dummy'][j],1478,312+j*135,37,c)",
        """mono(['X1','X2','X3  /  DUMMY'][j],1447,271+j*156,24,c)
    text(['Flow','Temperature','Irrelevant factor'][j],1447,315+j*156,39,c)""")
    code = code.replace("1478,364+j*135", "1447,362+j*156")
    assert "ROSENBROCK" not in code and "Irrelevant factor" in code
    code = code.replace("case 'design':case 'replicate':case 'curve':fixed(mode,dt,len);break","")
    code = code.replace("case 'three':case 'loop':three(dt,len,mode==='loop');break","")
    code = code.replace("3D animation in Three.js", "3D animation in Blender").replace(
        "Synthetic English voices by Kokoro     /     Original music and sound design",
        "English voices, music and effects     /     ElevenLabs",
    )
    p.write_text(code)
