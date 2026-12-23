import pathlib,sys,resource,json
p=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(p));from capture import capture,sha
from template import doc,encode
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
exe=pathlib.Path(sys.argv[1]).resolve();assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
for k in ('success','unmatched'):
 d=doc(kind=k);b=encode(d)
 for obs in ('ordinary','linked-exact'):
  z,r,e=capture(exe,b,d['batch']+'/'+d['start'],obs)
  old=(p/'baseline'/f'baseline-{k}-{obs}.jsonl').read_bytes()
  print(json.dumps(dict(kind=k,observer=obs,exact=r==old and z['exit']==0 and not e,**z)))
