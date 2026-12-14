"""Fit the translated Cycles exposures to the original film and Short shot clocks."""
from pathlib import Path
import json
import sys
import cv2 as cv
import portrait_edit as pe
from finish import grade, travel
from prepare import MEDIA

SHOTS = {
    1: {2:.087,9:.082,12:.054,49:.065,50:.076,52:-.087},
    4: {2:.087,4:.075,26:.075,27:.092,28:-.068},
    2: {0:.08,5:.065,7:.075,10:-.052,17:-.06,59:.088,65:-.065},
    5: {5:.05,17:-.05,59:.088},
    3: {9:.075,10:.09,21:.07,35:-.085,69:.12,70:.065,81:.07,86:.085},
    6: {9:.075,10:.09,21:.07,81:.07,86:.085},
}
def inserts(cut,lang):
    film=(cut-1)%3+1
    root=MEDIA/'localized'
    source=root/lang/'sets'/str(film)
    temp=root/'cache'/f'{cut}.{lang}.rgba'
    frames=json.loads((root/'cache'/f'{cut}.json').read_text())
    index={}
    if cut>=5:
        timeline=list(pe.sequence(film))
        p=pe.plan(film)
        pe.text=lambda *a,**kw: None
        p.MOVING=set(p.MOVING)-SHOTS[cut].keys()
        p.INSERTS.update(SHOTS[cut])
    with temp.open('wb') as out:
        for shot,amt in SHOTS[cut].items():
            file=source/f'{"short" if cut==4 else "wide"}-{shot}.jpg'
            if not file.exists():raise FileNotFoundError(file)
            src=grade(cv.imread(str(file)),48 if (shot>=48 or cut==4 and shot>=26) else 0)
            pe.plate=lambda *_: src
            def match(s):
                if cut==3:return pe.plan(3).EXTEND.get(s,s)==shot
                return s==shot
            group=[n for n,(s,*_) in enumerate(frames) if match(s)]
            assert group,(cut,shot)
            for j,n in enumerate(group):
                if cut>=5:
                    pic=pe.take(film,*timeline[n]).convert('RGBA')
                    raw=pic.tobytes()
                    w,h=pic.size
                else:
                    w,h={1:(1920,810),2:(1536,648),3:(1536,648),4:(1080,1920)}[cut]
                    image=travel(src,j/(len(group)-1),amt,output=(w,h))
                    raw=cv.cvtColor(image,cv.COLOR_BGR2RGBA)
                index[n]=[out.tell(),w,h]
                out.write(raw)
    temp.with_suffix('.json').write_text(json.dumps(index))
    print(cut,lang,len(index),'localized insert frames',flush=True)

if __name__=='__main__':
    inserts(int(sys.argv[1]),sys.argv[2])
