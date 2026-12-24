"""Exact bound 0606 runner on new mathematical starts. Public summaries only."""
import importlib.util,sys,json,hashlib,os
from pathlib import Path
from start import start,raw
Q=Path(__file__).resolve().parents[1];ROOT=Q/'program-helper';W=Path((ROOT/'private-build-path').read_text().strip());T=W/'stage';R=W/'eval4/evaluator'
# Executing only exact previous bound runner's functions.
spec=importlib.util.spec_from_file_location('bound_runner',ROOT/'bound-runner.py');m=importlib.util.module_from_spec(spec)
argv=sys.argv[:];sys.argv=['bound-runner',str(Q),str(T),str(R)]
spec.loader.exec_module(m);sys.argv=argv
m.SHIM=ROOT/'linux-shim';m.LOCK=Q.parent/'loom-workshop-r5/build.lock';m.BYTES=512*1024*1024
def ok(end,e):
 if not end:return False
 got=end.get('result')
 if e.get('reject'):return got in ('truth.0(⟨⟩)','option.0(⟨⟩)')
 expect='ramsey.0(⟨⟩)' if e['tag']==0 else f'ramsey.{e["tag"]}({e["mask"]})'
 return got==expect
if __name__=='__main__':
 rows=json.loads((ROOT/'PANEL.json').read_text());ids=set(sys.argv[1:])
 out=ROOT/'RUN.jsonl';done=set()
 if out.exists():
  for x in map(json.loads,out.read_text().splitlines()):done.add(x['name'])
 with out.open('a') as f:
  for c in rows:
   name=c['name']
   if name in done or (ids and name not in ids):continue
   b=raw(start(c['input'],name));assert hashlib.sha256(b).hexdigest()==c['start_sha256']
   try:
    with m.slot():exe,build=m.build(name,b)
    if not exe:r=dict(name=name,build=build,expect=c['expect'],complete=False,reason='native build refused')
    else:
     with m.slot():result=m.run_pair(exe,b,'ordinary')
     r=dict(name=name,build=build,expect=c['expect'],result=result,complete=result['equal_complete'],match=result['equal_complete'] and ok(result['reference']['end'],c['expect']))
   except TimeoutError:sys.exit(75)
   except Exception as e:r=dict(name=name,complete=False,reason=type(e).__name__+': '+str(e)[:150])
   f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
   print(name,'complete',r.get('complete'),'expected',r.get('match'),'result',r.get('result',{}).get('reference',{}).get('end'),'reasons',r.get('result',{}).get('reference',{}).get('reason'),r.get('result',{}).get('compiled',{}).get('reason'),r.get('reason'),flush=True)
   if r.get('complete') and not r.get('match'):sys.exit('STOP wrong complete')
