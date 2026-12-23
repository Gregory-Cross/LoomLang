import argparse,contextlib,json,resource
from pathlib import Path
import run as r
p=argparse.ArgumentParser()
for k in ('public','work','delivery','prior','standins','lock'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
for k in vars(a):setattr(a,k,getattr(a,k).resolve())
resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1));real=r.locked;held=None
@contextlib.contextmanager
def group(path):
 global held
 if held is not None:assert path.resolve()==held;yield
 else:
  with real(path):
   held=path.resolve()
   try:yield
   finally:held=None
r.locked=group
id='E3-add13-C';ob='ordinary';base=next(x for x in r.rows(a.work/'baseline.jsonl') if (x['id'],x['observer'])==(id,ob));ref=next(x for x in r.rows(a.work/'reference.jsonl') if (x['id'],x['observer'])==(id,ob));assert base['complete'] and ref['exact_agreement'];b=r.Builder(a)
with group(a.lock):
 exe,build=b.build(base['bundle'],'N15');assert exe is not None
 offer=(a.work/'offers'/(id+'-'+ob+'.json')).read_bytes();run,data,err=r.child(a,exe,offer)
old=(a.work/'baseline-raw'/(id+'-'+ob+'.jsonl')).read_bytes();oe=(a.work/'baseline-raw'/(id+'-'+ob+'.err')).read_bytes();ok=run['error'] is None and run['exit']==base['run']['exit'] and run['ready'] and err==oe;first=r.first_diff(old,data);row={'mutation':'N15','id':id,'observer':ob,'status':'noticed' if ok and data!=old else 'unchanged' if ok else 'unknown','run':run,'first_difference_line':first,'build_sha':build['image_sha256']}
print(json.dumps(row,indent=2));r.dump(a.work/'N15-EXTRA.json',row)
