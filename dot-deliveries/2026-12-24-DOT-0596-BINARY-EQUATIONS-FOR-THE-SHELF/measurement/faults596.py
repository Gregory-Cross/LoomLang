import json,hashlib,sys
from pathlib import Path
from start import start
from measure import run
ROOT=Path(__file__).resolve().parent
def cases():
 # Generate copies of admitted graph in memory via public value adapter.
 for fid,defn,op,new,v,expect in [
  ('F1','parityLoop','xor','or',[2,[7],0,3],'linear.0(⟨⟩)'),
  ('F2','parityLoop','shr','one',[4,[8],0,8],'linear.0(⟨⟩)'),
  ('F3','rowsValid','lt','le',[2,[8],0,0],'linear.0(⟨⟩)'),
  ('F4','unsat','xor','add',[1,[1,1],1,3],'linear.1(⟨⟩)')]:
  d=start(ROOT/'fold-e4.json',v);d['start']=fid+'-healthy'
  yield fid,'healthy',d,'truth.0(⟨⟩)'
  # Fresh document, then replace exactly one AST node payload. F2 changes
  # amount local leaf into literal one (still same occurrence tree).
  d=start(ROOT/'fold-e4.json',v);d['start']=fid+'-fault'
  sites=d['program']['definitions'][defn]['sites']
  if fid=='F3':
   hits=[k for k,x in sites.items() if x[:2]==['call',op] and sites[x[2][0]][0]=='get'];assert len(hits)==1
   sites[hits[0]][1]=new
  else:
   hits=[k for k,x in sites.items() if x[:2]==['prim',op]];assert len(hits)==1
   if fid=='F2':
    amt=sites[hits[0]][2][1];assert sites[amt]==['local','parityLoop.s'];sites[amt]=['literal','one']
   else:sites[hits[0]][1]=new
  yield fid,'fault',d,expect
if __name__=='__main__':
 if sys.argv[1]=='freeze':
  h=hashlib.sha256()
  for fid,arm,d,e in cases():h.update(json.dumps(d,separators=(',',':')).encode()+b'\n')
  print(h.hexdigest());sys.exit()
 out=ROOT/'FAULTS.jsonl';done=set()
 if out.exists():done={(x['fault'],x['arm']) for x in map(json.loads,out.read_text().splitlines())}
 with out.open('a') as f:
  for fid,arm,d,e in cases():
   if (fid,arm) in done:continue
   z=run('fold-e4',d,e);z.update(fault=fid,arm=arm);f.write(json.dumps(z,ensure_ascii=False)+'\n');f.flush()
   print(fid,arm,z['complete'],z['result'],z['matches_expected'],flush=True)
   if not z['matches_expected']:sys.exit('stop')
