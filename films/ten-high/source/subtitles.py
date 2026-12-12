"""Offer Spanish subtitles in the upper letterbox, above the English picture captions."""
from pathlib import Path
import json
lines=Path('source/es.txt').read_text().splitlines()
cues=json.load(open('work/cues.json'))
assert len(lines)==len(cues)
def stamp(t):
    ms=round(1000*t)
    return '00:%02d:%02d.%03d'%(ms//60000,ms//1000%60,ms%1000)
blocks=['WEBVTT']
for s,(a,b,k,_) in zip(lines,cues):
    blocks.append(f'{stamp(a)} --> {stamp(b)} line:3% position:50% align:center\n{s}')
Path('captions/Ten-High.es.vtt').write_text('\n\n'.join(blocks)+'\n')
