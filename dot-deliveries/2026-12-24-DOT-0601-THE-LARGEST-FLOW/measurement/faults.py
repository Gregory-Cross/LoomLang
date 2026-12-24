import json,hashlib,sys
from pathlib import Path
from start import start
from measure import run
ROOT=Path(__file__).resolve().parent
def cases():
 for fid,v in [('F1',[2,0,1,[[0,1,1,1],[0,0,0,1]],1,1]),('F2',[4,0,3,[[0,1,1,1]],1,1]),('F3',[2,0,1,[[0,1,1,0]],0,0]),('F4',[2,0,1,[[0,1,1,0]],1,0])]:
  yield fid,'healthy',start(ROOT/'program.json',v,name=fid+'-healthy'),'reject'
  d=start(ROOT/'program.json',v,name=fid+'-fault')
  name={'F1':'edgeOK','F2':'allBalance','F3':'main','F4':'cutSum'}[fid];ss=d['program']['definitions'][name]['sites']
  if fid=='F1':
   hits=[x for x in ss.values() if x[:2]==['call','le']];assert len(hits)==1;hits[0][2].reverse()
  elif fid=='F2':
   hits=[x for x in ss.values() if x[:2]==['prim','sub']];assert len(hits)==1;k=hits[0][2][1];assert ss[k]==['literal','n1'];ss[k]=['literal','n2']
  elif fid=='F3':
   hits=[x for x in ss.values() if x[:2]==['call','eq'] and ss[x[2][0]][:2]==['call','bit'] and ss[x[2][1]]==['literal','n1']];assert len(hits)==1;ss[hits[0][2][1]]=['literal','n0']
  else:
   hits=[x for x in ss.values() if x[0]=='get' and ss[x[2]]==['literal','n2']];assert len(hits)==1;ss[hits[0][2]]=['literal','n3']
  yield fid,'fault',d,1
if __name__=='__main__':
 if sys.argv[1]=='freeze':
  h=hashlib.sha256()
  for f,a,d,e in cases():h.update(json.dumps(d,separators=(',',':')).encode()+b'\n')
  print(h.hexdigest());sys.exit()
 out=ROOT/'FAULTS.jsonl';done=set()
 if out.exists():done={(x['fault'],x['arm']) for x in map(json.loads,out.read_text().splitlines())}
 with out.open('a') as f:
  for fid,arm,d,e in cases():
   if (fid,arm) in done:continue
   try:a=run(d,e)
   except TimeoutError:sys.exit(75)
   a.update(fault=fid,arm=arm);f.write(json.dumps(a,ensure_ascii=False)+'\n');f.flush();print(fid,arm,a['result'],a['match'],flush=True)
   if not a['match']:sys.exit('stop fault panel')
