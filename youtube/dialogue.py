"""Write timed scripts and speaker batches for the ElevenLabs MCP."""
from collections import defaultdict
import json
from verify import clock
from prepare import CUTS, LANGS, HOME, MEDIA, FILMS
import re

CAST={"Maya":"cgSgspJ2msm6clMCkdW9","Elena":"EXAVITQu4vr4xnSDxMaL","Tom":"CwhRBWXzGAHq8TQ4Fs17","Ruth":"Xb7hH8MSUJpSbSDYk0k2","Leo":"TX3LPaxmHKxFdv7VOQHJ"}
SPAIN={v["character"].split()[0]:v["voice_id"] for v in json.loads((FILMS/"blender/reparto-es/reparto.json").read_text())["characters"].values()}
BREAK=' <break time="1.5s" /> '


def cues(cut,lang):
    path=HOME/"films"/cut/f"{cut[3:]}.{lang}.srt"
    for block in path.read_text().strip().split("\n\n"):
        label,times,line=block.split("\n",2)
        start,end=map(clock,times.split(" --> "))
        yield start,end,line.replace("\n"," ")


def german_roles(cut, english):
    """German subtitles share the English clock. Keep speaker labels out of the picture."""
    if "three-points" in cut:
        folder = FILMS/"three-points/source"
        if cut.endswith("-short"):
            folder /= "vertical"
        cast = {"E":"Elena", "T":"Tom", "M":"Ruth"}
        timing = json.loads((folder/"cues.json").read_text())
        assert len(timing)==len(english)
        for (start, end, actor, _), (a,b,_) in zip(timing,english):
            assert abs(a-start)<.002 and abs(b-end)<.002
            yield cast[actor]
    else:
        for _,_,text in english:
            actor=text.split(": ",1)[0]
            assert actor in CAST
            yield actor


def german_speech(line):
    # Read every digit after the decimal comma, including trailing zeros.
    digits = "null eins zwei drei vier fünf sechs sieben acht neun".split()
    line = line.replace("40.000","vierzigtausend").replace("1.000","tausend").replace("60-mal","sechzigmal")
    line = line.replace("Lkw","Lastwagen")
    return re.sub(r"(\d+),(\d+)",lambda m:m[1]+" Komma "+" ".join(digits[int(c)] for c in m[2]),line)


def script(cut,lang):
    english=list(cues(cut,"en"))
    if lang=="de":
        roles={(a,b):role for (a,b,_),role in zip(english,german_roles(cut,english))}
    rows=[]
    for a,b,line in cues(cut,lang):
        if lang=="de":
            role=roles.pop((a,b))
        elif lang=="es" and cut.startswith("03"):
            if a>=367.7:break
            matches=[(min(b,y)-max(a,x),text.split(": ")[0]) for x,y,text in english if y>a and x<b]
            assert matches and len(set(k for _,k in matches))==1,(a,b,matches)
            role=matches[0][1]
        else:
            match=re.match(r"^(Tom|Elena|Ruth|Maya|Leo)(?:: | · )(.+)$",line)
            if not match:
                assert a> {"01":271,"02":338,"03":367,"04":101}[cut[:2]], (cut,lang,a,line)
                continue
            role,line=match.groups()
        if rows and role==rows[-1]["role"] and a-rows[-1]["end"]<.16:
            rows[-1]["end"]=b
            rows[-1]["line"]+=("" if lang in ("zh","ja") else " ")+line
        else:
            rows.append(dict(start=a,end=b,role=role,line=line,cut=cut))
    if lang=="de":
        assert not roles, f"Missing German cues in {cut}: {list(roles)}"
    return rows


def batches():
    for lang in LANGS:
        actors=defaultdict(list)
        for cut in CUTS:
            if lang=="es" and "three-points" in cut:continue
            for row in script(cut,lang):actors[row["role"]].append(row)
        for role,rows in actors.items():
            voice=SPAIN.get(role,CAST[role]) if lang=="es" else CAST[role]
            for first in range(0,len(rows),16):
                batch=rows[first:first+16]
                key=f"{lang}-{role}-{first:03d}"
                prompt=BREAK.join(r["line"] for r in batch)
                if lang=="de":
                    prompt=german_speech(prompt)
                model="eleven_multilingual_v2"
                if lang=="ja" and len(batch)>1:
                    model="eleven_v4"
                    key+="-v4"
                    prompt=prompt.replace(BREAK," [long pause] [long pause] ")
                yield dict(key=key,lang=lang,role=role,voice_id=voice,model=model,prompt=prompt,rows=batch)


if __name__=="__main__":
    jobs=list(batches())
    print(len(jobs),sum(len(j["prompt"]) for j in jobs),max(len(j["prompt"]) for j in jobs))
    (MEDIA/"jobs.json").write_text(json.dumps(jobs,ensure_ascii=False,indent=2))
