"""Supplemental unique topups and ten linked hand samples, same frozen caps."""
from native import *
D=Path(__file__).resolve().parent
def linked_capture(doc,r):
 W,C=r['W'],r['C'];cmd=unpack(r['cmd']);raw=encode(make_start(doc,cmd,W,C,r['key'],r['kind']))
 assert len(raw)==r['bytes'] and sha(raw)==r['sha256']
 start=time.monotonic();code=None;fault=None
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  try:
   child=subprocess.run([str(EXE),'DOT0332/'+r['key'],'linked-exact','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=4.8,preexec_fn=limits,check=False);code=child.returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as ex:fault='launch-'+str(ex.errno)
  out=read(o,True);err=read(e)
  if out['bytes']>CAP or err['bytes']>CAP:fault='stream-cap'
  if code is not None and code<0 and not fault:fault='signal-'+str(-code)
  if code==4 and not fault:fault='storage-exhaustion'
  pp=out.pop('projections');p=pp[0] if len(pp)==1 else None;value=p.get('result') if p else None
  sample=[p.get('selected_debit'),p.get('available')] if p else None;want=[[1,0],[W-1,C]]
  good=code==0 and fault is None and not err['bytes'] and out['pre']==0 and out['parse_error'] is None and len(pp)==1 and 'result' in p and value==r['shown'] and out['paid']==out['cumulative']==[W,C] and out['E']==r['E'] and sample==want
  return dict(key=r['key'],kind=r['kind'],cohort='hand-linked',op=r['op'],observer='linked-exact',doc_sha256=r['sha256'],outcome='return' if p and 'result' in p else 'incomplete',result=value,exit=code,incomplete=fault,stdout=out,stderr=err,sample=sample,expected_sample=want,wall_s=round(time.monotonic()-start,5),passed=good)
def main():
 assert sha(EXE.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 docs={k:json.loads((D/f'{k}-F.json').read_bytes()) for k in ('integer','fraction')}
 rows=[r for r in map(json.loads,(D/'predictions.jsonl').read_text().splitlines()) if r['cohort']=='hand']
 plan=[(r,True) for r in rows]+[(r,False) for r in map(json.loads,(D/'topup-predictions.jsonl').read_text().splitlines())]
 log=D/'native-extra.jsonl';done={(x['key'],x['observer']) for x in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
 pending=[(r,l) for r,l in plan if (r['key'],'linked-exact' if l else 'ordinary') not in done]
 i=0
 with log.open('a',buffering=1) as f:
  while i<len(pending):
   if (D/'STOP_AFTER_GROUP').exists():return
   with LOCK.open('ab') as l:
    fcntl.flock(l,fcntl.LOCK_EX); deadline=time.monotonic()+4.4;batch=0
    while i<len(pending) and batch<200:
     r,linked=pending[i];ans=linked_capture(docs[r['kind']],r) if linked else capture(EXE,docs[r['kind']],r)
     f.write(json.dumps(ans,separators=(',',':'),ensure_ascii=False)+'\n');i+=1;batch+=1
     if time.monotonic()>=deadline:break
   time.sleep(.015)
 print('extra complete',len(done)+i)
if __name__=='__main__':main()
