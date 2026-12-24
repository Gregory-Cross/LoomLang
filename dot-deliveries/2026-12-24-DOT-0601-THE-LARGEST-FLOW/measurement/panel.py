import json,hashlib,sys
from pathlib import Path
from itertools import product
from finder import find
from start import start
from measure import run
ROOT=Path(__file__).resolve().parent
def certOK(z):
 n,s,t,es,cut,val=z
 if not(0<=s<n and 0<=t<n and s!=t and 0<=cut<1<<n and cut>>s&1 and not (cut>>t&1)):return False
 out=[0]*n;inc=[0]*n;cap=0
 for u,v,c,f in es:
  if not(0<=u<n and 0<=v<n and 0<=f<=c):return False
  out[u]+=f;inc[v]+=f
  if cut>>u&1 and not(cut>>v&1):cap+=c
 return cap==val and all(out[i]-inc[i]==(val if i==s else -val if i==t else 0) for i in range(n))
def finder_checks():
 n=3;ct=0
 for bits in range(1<<(n*n)):
  E=[(i//n,i%n,1) for i in range(n*n) if bits>>i&1]
  z=find(n,0,2,E);assert certOK(z)
  best=min(sum(c for u,v,c in E if cut>>u&1 and not(cut>>v&1)) for cut in range(1<<n) if cut&1 and not(cut>>2&1))
  assert z[-1]==best;ct+=1
 print('finder',ct,'PASS independently min cut & certificate')
def graph_cases():
 x=json.loads((ROOT/'network.json').read_text());sample=find(x['n'],x['source'],x['sink'],x['edges'])
 cyc=json.loads((ROOT/'cycle-certificate.json').read_text())
 par=[3,0,2,[[0,1,1,1],[0,1,2,2],[1,2,3,3]],1,3]
 empty=[2,0,1,[],1,0];zero=[3,0,2,[[0,1,0,0],[1,2,0,0]],1,0]
 for name,z in [('sample',sample),('cycle',cyc),('parallel',par),('empty',empty),('zero',zero)]:
  assert certOK(z);yield 'control',name,z,1
 bads=[('cap',[4,0,3,[[0,1,3,4],*sample[3][1:]],1,5]),('balance',[4,0,3,[[0,1,3,2],*sample[3][1:]],1,5]),('wrong-cut',[*sample[:4],5,5]),('out-range',[4,0,3,[[4,1,3,3],*sample[3][1:]],1,5]),('oversize',[*sample[:4],17,5]),('s=t',[4,0,0,*sample[3:]]),('malformed',[4,0,3,[[0,1,3],*sample[3][1:]],1,5]),('wrong-kind',[[],*sample[1:]])]
 for name,z in bads:yield 'control',name,z,'reject'
 for n in (2,4,8,16,32,48,64,96,128):
  E=[(i,i+1,1+i%7) for i in range(n-1)];z=find(n,0,n-1,E);assert certOK(z);yield 'chain',n,z,1
 for k in (1,2,3,4,5,6,7,8,12,16,24):
  E=[(0,1+i,1) for i in range(k)]+[(1+i,1+k+j,1) for i in range(k) for j in range(k)]+[(1+k+j,2*k+1,1) for j in range(k)]
  z=find(2*k+2,0,2*k+1,E);assert certOK(z);yield 'dense-match',k,z,1
 for name,g in [('matching-sample1',{'left':2,'right':2,'edges':[[0,0],[0,1],[1,0]]}),('matching-sample2',{'left':3,'right':3,'edges':[[0,0],[0,1],[1,1],[2,1]]})]:
  l,r=g['left'],g['right'];E=[(0,1+i,1) for i in range(l)]+[(1+i,1+l+j,1) for i,j in g['edges']]+[(1+l+j,1+l+r,1) for j in range(r)]
  z=find(l+r+2,0,l+r+1,E);assert certOK(z);yield 'prior-match',name,z,1
def cases():
 for family,size,z,exp in graph_cases():
  for arm in ('program','update'):
   d=start(ROOT/(arm+'.json'),z,name=f'{family}-{size}-{arm}')
   yield dict(family=family,size=size,arm=arm,n=z[0] if isinstance(z[0],int) else None,E=len(z[3]),value=z[-1]),d,exp
if __name__=='__main__':
 if sys.argv[1]=='freeze':
  h=hashlib.sha256()
  for m,d,e in cases():h.update(json.dumps(d,separators=(',',':')).encode()+b'\n')
  print(h.hexdigest());sys.exit()
 if sys.argv[1]=='finder':finder_checks();sys.exit()
 out=ROOT/'PANEL.jsonl';done=set();stop=set()
 if out.exists():
  for a in map(json.loads,out.read_text().splitlines()):
   done.add((a['family'],a['size'],a['arm']))
   if a.get('attempted') and not a['complete'] and a['family'] in ('chain','dense-match'):stop.add((a['family'],a['arm']))
 with out.open('a') as f:
  for m,d,e in cases():
   if (m['family'],m['size'],m['arm']) in done:continue
   if (m['family'],m['arm']) in stop:a=dict(attempted=False,complete=False,reason='larger-after-first-incomplete')
   else:
    try:a=run(d,e)
    except TimeoutError:sys.exit(75)
    a['attempted']=True
    if not a['complete'] and m['family'] in ('chain','dense-match'):stop.add((m['family'],m['arm']))
   a.update(m);f.write(json.dumps(a,ensure_ascii=False)+'\n');f.flush();print({k:a.get(k) for k in ('family','size','arm','complete','paid','elapsed','reason','result','match')},flush=True)
   if a.get('complete') and not a['match']:sys.exit('wrong complete result; STOP')
