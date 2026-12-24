import json,hashlib,sys
from pathlib import Path
from start import start,raw
from ref import run
ROOT=Path(__file__).resolve().parent
def cases():
 for f,v,h,e in [('F1',[2,2,3,[2,1]],dict(tag=1,mask=3),dict(tag=0,mask=None)),('F2',[2,2,3,[0,0]],dict(tag=0,mask=None),dict(tag=1,mask=3)),('F3',[1,1,2,[0]],dict(tag=1,mask=1),dict(tag=0,mask=None)),('F4',[1,2,2,[1]],dict(reject=True),dict(tag=0,mask=None))]:
  yield f,'healthy',start(v,f+'-healthy'),h
  d=start(v,f+'-fault');defs=d['program']['definitions'];name={'F1':'search','F2':'neighbors','F3':'search','F4':'validRows'}[f];ss=defs[name]['sites']
  if f=='F1' or f=='F4':
   hit=[x for x in ss.values() if x[:2]==['call','eq'] and ss[x[2][0]][:2]==['call','bit']];assert len(hit)==1
   k=hit[0][2][1];assert ss[k]==['literal','n1' if f=='F1' else 'n0'];ss[k]=['literal','n0' if f=='F1' else 'n1']
  elif f=='F2':
   hit=[x for x in ss.values() if x[:2]==['call','eq'] and ss[x[2][0]]==['local','neighbors.mode']];assert len(hit)==1
   k=hit[0][2][1];assert ss[k]==['literal','n0'];ss[k]=['literal','n1']
  else:
   hit=[x for x in ss.values() if x[:2]==['prim','add'] and ss[x[2][0]]==['local','search.w'] and ss[x[2][1]]==['literal','n1']];assert len(hit)==1;hit[0][1]='sub'
  yield f,'fault',d,e
if __name__=='__main__':
 if sys.argv[1]=='freeze':
  h=hashlib.sha256()
  for f,a,d,e in cases():h.update(raw(d)+b'\n')
  print(h.hexdigest());sys.exit()
 out=ROOT/'FAULTS.jsonl';done=set()
 if out.exists():done={(x['fault'],x['arm']) for x in map(json.loads,out.read_text().splitlines())}
 with out.open('a') as g:
  for f,a,d,e in cases():
   if (f,a) in done:continue
   try:z=run(d,e)
   except TimeoutError:sys.exit(75)
   z.update(fault=f,arm=a);g.write(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n');g.flush()
   print(f,a,z['complete'],z['result'],z['match'],flush=True)
   if not z['match']:sys.exit('STOP')
