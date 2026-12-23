import importlib.util,pathlib,json,fcntl
from capture import capture
p=pathlib.Path('q0404');root=next((p/'inputs/dot-deliveries').glob('*0394*'))
spec=importlib.util.spec_from_file_location('gen',root/'generate.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
with open('loom-workshop-r5/build.lock','a')as lk:
 fcntl.flock(lk,fcntl.LOCK_EX)
 for n in (261376,262144):
  d,b,w,v=g.make('names',n)
  for arm in ('old','path-only','final'):
   exe=p/'build/evaluator' if arm=='old' else p/arm/'build/evaluator'
   a,x,y=capture(exe,[d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],b)
   if x and a['exit']==0:
    rows=list(map(json.loads,x.splitlines()));events=[r for r in rows if r['kind']=='private-event'];pr=rows[-1]['projection'];a.update(result=pr.get('result'),paid=events[-1]['committed_pair'],count=len(events),matches_expected=pr.get('result')==v and events[-1]['committed_pair']==w)
   print(json.dumps(dict(n=n,arm=arm,entry_length=len(d['program']['entry']),definitions=len(d['program']['definitions']),**a),ensure_ascii=False))
