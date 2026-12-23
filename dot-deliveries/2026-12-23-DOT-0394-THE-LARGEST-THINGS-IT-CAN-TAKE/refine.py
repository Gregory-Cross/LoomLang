from run import *
import math
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
a=list(map(json.loads,pathlib.Path('../coarse.jsonl').read_text().splitlines()))
# Snapshot coarse logs only; refine independent closed brackets; prioritize quick output cap axes.
for f in (sys.argv[1:] or ('parameters','tuple','run','waiting','names','nesting')):
 rows=[z for z in a if z['family']==f and not z.get('summary')]
 if not rows or rows[-1]['status']!='stream-cap':continue
 bad=rows[-1]['n'];gs=[z for z in rows if z['status']=='match'];lo=gs[-1]['n'];hi=bad
 if hi<=lo+1:continue
 # byte-growth interpolation from two complete points, then keep tested bracket.
 for j in range(8):
  if hi-lo<=1:break
  if len(gs)>=2 and j<3:
   gs.sort(key=lambda q:q['n']);last=gs[-1];prev=gs[-2]
   exp=math.log(last['bytes']/prev['bytes'])/math.log(last['n']/prev['n']) if last['bytes']>prev['bytes'] else 1
   exp=max(.25,min(5,exp));est=int(last['n']*(CAP/last['bytes'])**(1/exp))
   n=est if lo<est<hi else (lo+hi)//2
  else:n=(lo+hi)//2
  z=trial(f,n);emit(z)
  if z['status']=='match':lo=n;gs.append(z)
  else:hi=n
 emit({'family':f,'summary':True,'last_success':lo,'first_failure':hi,'adjacent':hi-lo==1,'refinement':'external-cap bracket'})
