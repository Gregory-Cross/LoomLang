import json,hashlib,sys
from itertools import combinations
from pathlib import Path
from start import start,raw
ROOT=Path(__file__).resolve().parent
def model(v):
 n,s,t,rows=v
 if type(n)!=int or type(s)!=int or type(t)!=int:return None
 if not (s>0 and t>0 and len(rows)==n):return 'reject'
 if any(type(r)!=int for r in rows):return None
 if any(r>=1<<n or (r>>i)&1 for i,r in enumerate(rows)):return 'reject'
 if any(((r>>j)&1)!=((rows[j]>>i)&1) for i,r in enumerate(rows) for j in range(n)):return 'reject'
 all_=(1<<n)-1;ct=[0,0]
 def search(k,i,C,A,mode):
  ct[mode]+=1
  if k==0:return A+1
  if i>=n or n-i<k or C>>i==0:return 0
  if C>>i&1:
   z=search(k-1,i+1,C&(rows[i] if mode==0 else all_^rows[i]),A|1<<i,mode)
   if z:return z
  return search(k,i+1,C,A,mode)
 for mode,k in enumerate((s,t)):
  w=search(k,0,all_,0,mode)
  if w:
   pts=[i for i in range(n) if (w-1)>>i&1]
   assert len(pts)==k and all((rows[i]>>j&1)==(1-mode) for i,j in combinations(pts,2))
   return dict(tag=mode+1,mask=w-1,calls=ct)
 return dict(tag=0,mask=None,calls=ct)
def cases():
 controls=[('empty',[0,1,1,[]]),('singleton',[1,1,1,[0]]),('edge',[2,2,2,[2,1]]),('apart',[2,2,2,[0,0]]),('asym',[2,2,2,[2,0]]),('loop',[2,2,2,[1,0]]),('wide',[2,2,2,[4,0]]),('zero-s',[2,0,2,[2,1]]),('kind',[[],2,2,[2,1]])]
 for name,v in controls:yield name,v
 for a in json.loads((ROOT/'GRAPHS.json').read_text()):yield a['name'],a['input']
def expected(v):
 z=model(v)
 if not isinstance(z,dict):return dict(reject=True,model=z)
 return dict(tag=z['tag'],mask=z['mask'],calls=z['calls'])
if __name__=='__main__':
 out=[];h=hashlib.sha256()
 for name,v in cases():
  e=expected(v);b=raw(start(v,name));h.update(b+b'\n');out.append(dict(name=name,input=v,expect=e,start_sha256=hashlib.sha256(b).hexdigest()))
 (ROOT/'PANEL.json').write_text(json.dumps(out,indent=2)+'\n');print(len(out),h.hexdigest())
