import json,pathlib,sys,copy,hashlib
from machines import machines,compile,path,delta
q=pathlib.Path(sys.argv[1]);d=q/'delivery'
source=next((q/'inputs').rglob('2026-12-23-DOT-0344-AN-EVALUATOR-FROM-THE-TEXT-ON-LIVE-MEMORY'))/'model.py'
import importlib.util
spec=importlib.util.spec_from_file_location('draft0344',source);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
# Same bound model, but fix r(else) per draft text; no else body in our generated graphs.
for machine in machines():
 v,y=path(machine);predict=delta(machine,v);r=[]
 for mode in ('mutual','dispatch'):
  doc=compile(machine,mode);md=copy.deepcopy(doc);md['grant']['L']=10_000_000
  meter=mod.Model(md);m=meter.run()
  assert m['outcome']=='return' and m['value']==y,(machine,mode,m)
  W,C=m['paid'];doc['grant']={'W':W,'C':C}
  raw=(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n').encode()
  (d/(doc['start']+'.json')).write_bytes(raw)
  events=m['events'];r.append(dict(id=doc['start'],result=m['value'],W=W,C=C,E=len(events),peak_L_draft=m['peak'],max_R=max(e['R']+ (e['g'] if e['row'] in ('entry','call') else 0) for e in events),max_V_at_event=max(e['V']+(e['g'] if e['row'] not in ('entry','call','jump') else 0) for e in events),rooms={k:meter.room(k) for k in meter.defs},jumps=sum(e['row']=='jump' for e in events),ordinary_calls=sum(e['row']=='call' for e in events),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
 assert (r[1]['W']-r[0]['W'],r[1]['C']-r[0]['C'])==predict,(r,predict)
 print(json.dumps(dict(machine=machine['id'],visits=v,result=y,predicted_delta=predict,arms=r)),flush=True)
