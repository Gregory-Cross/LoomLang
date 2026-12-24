"""Recreate exact 0592 same instances, new graph only; no raw record files."""
import hashlib,json,sys
from pathlib import Path
from grid import doc,enc,matrices,input_for
from p13measure import doc13,cases as code_cases
from measure import run,expected
ROOT=Path(__file__).resolve().parent
def gridcases():
 for n,m,mode,rows,w in matrices():
  if mode=='SAT':assert all(((r&w).bit_count()&1)==r>>n for r in rows)
  else:
   s=0
   for i,r in enumerate(rows):
    if (w>>i)&1:s^=r
   assert s==1<<n
  yield dict(n=n,m=m,mode=mode),doc('fold-e4',n,m,mode,rows,w,inp=(n,tuple(rows),0 if mode=='SAT' else 1,w)),expected(mode)
def codecases():
 for n,m,G,d,i,W in code_cases():
  # Use old exact doc13's input path, substituting new graph for old packed.
  z=doc13('p13fold-e4',n,m,G,d,i,W)
  # old helper interprets every other name as tuple; use patched local helper (see p13measure.py)
  yield dict(n=n,m=m,mode='plain-code0',d=d),z,'code.0(⟨⟩)'
def controls():
 sat,unsat=[z for z in matrices() if z[0]==4]
 n,m,_,R,x=sat; bit=next(i for i in range(n) if any((r>>i)&1 for r in R))
 _,_,_,U,y=unsat
 cases=[
 ('bad-SAT',n,R,0,x^(1<<bit),False),('bad-UNSAT',n,U,1,0,False),
 ('wide-row',n,[R[0]|(1<<(n+1)),*R[1:]],0,x,False),('wide-witness',n,R,0,x|(1<<n),False),
 ('wrong-kind-n',(),R,0,x,False),('wrong-kind-graph',n,2,0,x,False),('bad-mode',n,R,2,x,False),
 ('wrong-kind-row',n,[(),*R[1:]],0,x,False),('empty-SAT',0,[],0,0,True),
 ('empty-UNSAT',0,[],1,0,False),('zero-vars-inconsistent',0,[1],1,1,True),
 ('nonpow2-SAT',5,[0b100001,0b010000],0,1,True),('bad-nonpow2-SAT',5,[0b100001,0b010000],0,17,False)]
 for name,n,R,mode,w,yes in cases:
  yield dict(mode='control',control=name),doc('fold-e4',0,0,'SAT',[],0,name='ctrl-'+name,inp=(n,R,mode,w)),expected('SAT' if mode==0 else 'UNSAT') if yes else ('option.0(⟨⟩)' if name in ('wrong-kind-n','wrong-kind-graph','wrong-kind-row') else 'truth.0(⟨⟩)')
def allcases():
 yield from controls();yield from gridcases();yield from codecases()
if __name__=='__main__':
 planned=list(allcases())
 if sys.argv[1]=='freeze':
  h=hashlib.sha256()
  for meta,z,e in planned:h.update(enc(z)+b'\n')
  print(len(planned),h.hexdigest());sys.exit()
 out=ROOT/'RESULTS.jsonl';done=set();stop=set()
 if out.exists():
  for a in map(json.loads,out.read_text().splitlines()):
   done.add((a.get('n'),a['mode'],a.get('control')))
   if a.get('attempted') and not a['complete'] and a['mode']!='control':stop.add(a['mode'])
 with out.open('a') as f:
  for meta,z,e in planned:
   k=meta.get('n'),meta['mode'],meta.get('control')
   if k in done:continue
   if meta['mode'] in stop:r=dict(attempted=False,complete=False,reason='larger-after-first-incomplete')
   else:
    try:r=run('fold-e4' if meta['mode']!='plain-code0' else 'p13fold-e4',z,e)
    except TimeoutError:sys.exit(75)
    r['attempted']=True
    if not r['complete'] and meta['mode']!='control':stop.add(meta['mode'])
   r.update(meta)
   f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
   print({k:r.get(k) for k in ('n','mode','control','complete','paid','elapsed','reason','matches_expected')},flush=True)
   if r.get('complete') and not r.get('matches_expected'):sys.exit('STOP wrong complete answer')
