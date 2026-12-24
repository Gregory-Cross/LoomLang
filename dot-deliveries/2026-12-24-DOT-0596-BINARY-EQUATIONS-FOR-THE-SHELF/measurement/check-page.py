import json,hashlib,sys
from pathlib import Path
from finder import pack,find
from start import start
from measure import run
ROOT=Path(__file__).resolve().parent
def cases():
 sat=find(*pack(json.loads((ROOT/'system-sat.json').read_text())))
 unsat=find(*pack(json.loads((ROOT/'system-unsat.json').read_text())))
 for k,v,e in [('SAT',sat,'linear.0(⟨⟩)'),('UNSAT',unsat,'linear.1(⟨⟩)'),('flip',sat[:-1]+[sat[-1]^1],'truth.0(⟨⟩)'),('zero',unsat[:-1]+[0],'truth.0(⟨⟩)'),('wide',[sat[0],[sat[1][0]+16,*sat[1][1:]],*sat[2:]],'truth.0(⟨⟩)')]:
  d=start(ROOT/'fold-e4.json',v);d['start']=k
  yield k,d,e
if __name__=='__main__':
 if sys.argv[1]=='freeze':
  h=hashlib.sha256()
  for k,d,e in cases():h.update(json.dumps(d,separators=(',',':')).encode()+b'\n')
  print(h.hexdigest());sys.exit()
 done=set();o=ROOT/'PAGE-RESULTS.jsonl'
 if o.exists():done={json.loads(a)['control'] for a in o.read_text().splitlines()}
 with o.open('a') as f:
  for k,d,e in cases():
   if k in done:continue
   z=run('fold-e4',d,e);z['control']=k;f.write(json.dumps(z,ensure_ascii=False)+'\n');f.flush();print(k,z['complete'],z['paid'],z['matches_expected'],flush=True)
   if not z['matches_expected']:sys.exit('stop')
