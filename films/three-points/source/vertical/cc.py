import json
D=json.load(open('dialog.json'))
lines=open('cc.txt').read().strip().split('\n')
assert len(lines)==len(D)
rat={0:[.5],3:[.56],4:[.658],8:[.409],11:[.305],12:[.574],18:[.427],20:[.594],21:[.329,.668],23:[.386],24:[.51],29:[.261,.538],31:[.302],32:[.43],33:[.437],34:[.577],35:[.561]}
names={'E':'Elena','T':'Tom','M':'Ruth'}
def stamp(s):
 i=round(s*1000)
 return '00:%02d:%02d,%03d'%(i//60000,i//1000%60,i%1000)
cues=[];st=[]
for i,((a,b,k,word,n),line) in enumerate(zip(D,lines)):
 parts=line.split('|')
 if i==35:a,b=97.419,101.36
 end=min(b+.225,D[i+1][0]-.073 if i<len(D)-1 else 101.473)
 times=[a-.055]+[a+(b-a)*r for r in rat.get(i,[])]+[end]
 if i==35:times=[97.364,99.63,101.473]
 assert len(times)==len(parts)+1
 for j,part in enumerate(parts):
  s,t=times[j:j+2]
  cues.append([s,t,k,part.split('/')])
  st.append(str(len(cues))+'\n'+stamp(s)+' --> '+stamp(t)+'\n'+part.replace('/',' ')+'\n')
open('out/Three-Points-Short-Credits.en.srt','w').write('\n'.join(st))
json.dump(cues,open('cues.json','w'))
print('cues',len(cues),'longest lines',sorted([(len(j),j)for a,b,k,m in cues for j in m])[-3:])
