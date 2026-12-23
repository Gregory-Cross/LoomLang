import pathlib,sys,json,base64,resource
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
from capture import capture,strict_lines,sha
from template import encode
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
E=pathlib.Path(sys.argv[1]);assert sha(E.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
x=next(q for q in map(json.loads,(P/'rerun/added.jsonl').open())if q['kind']=='binder-twice');d=json.loads(base64.b64decode(x['input_b64']));d['grant']={'W':18,'C':3};d['start']+='-exact';b=encode(d)
for obs in ('ordinary','linked-exact'):
 z,r,e=capture(E,b,d['batch']+'/'+d['start'],obs);q=strict_lines(r);ev=[x for x in q if x['kind']=='private-event'];paid=[sum(x['event_debit'][i]for x in ev)for i in (0,1)]
 p=[x['projection']for x in q if x['kind']=='public-projection'][0]
 locs=[{'occurrence':x['occurrence'],'activation':x.get('activation'),'source':x.get('source'),'terminal':x['terminal']}for x in ev if x.get('definition')=='f' and x.get('event')=='local' and x.get('occurrence') in ('u','k')]
 good=z['exit']==0 and not e and paid==[18,3] and p.get('result')=='⟨7,9⟩' and len(locs)==2 and [x['activation']for x in locs]==[2,3] and (obs=='ordinary' or (p.get('selected_debit'),p.get('available'))==([10,3],[0,0]))
 print(json.dumps(dict(observer=obs,match=good,paid=paid,projection=p,local_events=locs,**z,input_b64=base64.b64encode(b).decode(),stdout_b64=base64.b64encode(r).decode(),stderr_b64=base64.b64encode(e).decode()),ensure_ascii=True,separators=(',',':')))
