import sys,pathlib,json,resource,hashlib
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
from draw import panel
from replay import render
from notation import canonical,inverse,parse
from mark import Marks
from marked_model import Marked
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
a=[json.loads(x)for x in (P/'rerun/originals/panel.jsonl').open()];b=[json.loads(x)for x in (P/'rerun/model-final.jsonl').open()]
N=0;E=0
for (i,f,d),x,y in zip(panel(),a,b,strict=True):
 assert x['id']==i==y['id'] and x['family']==f==y['family'];assert y=={k:x[k]for k in y}
 start_sha=hashlib.sha256(canonical(d)).hexdigest()
 for arm in ('scope','last'):
  r=x['native_'+arm];assert r['status']=='match' and r['exit']==0 and not r['stderr'] and r['start_sha256']==start_sha and r['peak']==y[arm] and r['paid']==y['paid'] and r['result']==render(y['value']) and r['events']==y['events']
  N+=1;E+=r['events']
print('PASS 3000 exact model fields, 6000 prior native summaries matched regenerated starts/result/paid/peak/events; not new native',N,E)
for q in json.loads((P/'CHANGE.json').read_text()):
 m=Marked(q['start'],q['arm']=='last');z=m.run()
 assert all(z[k]==q[k]for k in ('paid','peak','value'))
 assert q['native']['status']=='match' and q['native']['peak']==z['peak'] and q['native']['paid']==z['paid'] and q['native']['result']==render(z['value'])
 print('old source-change model and archive',q['name'],q['arm'],z['peak'],z['paid'])
d=P/'rerun/corrected-readers';d.mkdir()
for f in sorted((P/'readers').glob('case-*.loom')):
 if f.name.endswith(('.final.loom','.marked.loom')):continue
 text=f.read_text();g,mp,_=parse(text,external_pool=True);m=Marks(g).run();(d/f.name).write_text(m.annotated(text,mp));(d/f.with_suffix('.json').name).write_text(json.dumps(m.data(),ensure_ascii=False,indent=2)+'\n')
 print('static reader case',f.name,'names',len(m.names),'points',len(m.points))
