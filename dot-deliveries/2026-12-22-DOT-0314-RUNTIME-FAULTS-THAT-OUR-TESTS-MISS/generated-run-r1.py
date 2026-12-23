"""Three pure generated report string mutations; isolated source/object/link."""
import argparse,hashlib,json,resource,contextlib,time
from pathlib import Path
import run as r
p=argparse.ArgumentParser()
for k in ('public','work','delivery','prior','standins','lock'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
for k in vars(a):setattr(a,k,getattr(a,k).resolve())
resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1))
real_lock=r.locked;held=None
@contextlib.contextmanager
def grouped(path):
 global held
 if held is not None:
  assert path.resolve()==held;yield
 else:
  with real_lock(path):
   held=path.resolve()
   try:yield
   finally:held=None
r.locked=grouped
b=r.Builder(a);base={(x['id'],x['observer']):x for x in r.rows(a.work/'baseline.jsonl')};refs={(x['id'],x['observer']):x for x in r.rows(a.work/'reference.jsonl')};rows=[]
for f in r.load(a.delivery/'GENERATED-FAULTS.json'):
 with grouped(a.lock):
  u=b.units(f['bundle']);text=u['program.c'].decode();assert r.sha(text.encode())==f['base_sha256'];k=f['offset'];assert text[k:k+len(f['old'])]==f['old'];mut=(text[:k]+f['new']+text[k+len(f['old']):]).encode();assert r.sha(mut)==f['mutated_sha256'];changed=dict(u);changed['program.c']=mut
  folder=a.work/'generated-mutants'/f['id'];folder.mkdir(parents=True,exist_ok=True)
  for name,data in changed.items():
   if name.endswith('.h') or name=='program.c':(folder/name).write_bytes(data)
  objects=[];success=True
  for name in r.UNITS:
   obj,s=b.object(folder,changed,name) if name=='program.c' else b.object(a.work/'bundles'/f['bundle'],u,name)
   if s['status']!=0 or s['error']:success=False;break
   objects.append(obj)
  exe=folder/'image';st=r.call(a,['gcc',*map(str,objects),'-o',str(exe)]) if success else None;built=success and st['status']==0 and not st['error'];entry={'mutation':f['id'],'built':built,'image_sha256':r.sha(exe.read_bytes()) if built else None,'observations':[]}
  for ob in r.OBS:
   old=base.get((f['document'],ob));agree=refs.get((f['document'],ob),{}).get('exact_agreement',False)
   if not built or not old or not old['complete']:entry['observations'].append(dict(observer=ob,status='NOT RUN',reference_agreed=agree));continue
   raw=(a.work/'offers'/(f['document']+'-'+ob+'.json')).read_bytes();run,data,err=r.child(a,exe,raw);baseline=(a.work/'baseline-raw'/(f['document']+'-'+ob+'.jsonl')).read_bytes();old_err=(a.work/'baseline-raw'/(f['document']+'-'+ob+'.err')).read_bytes();rev=data.replace(('"'+f['new_key']+'":').encode(),('"'+f['old_key']+'":').encode());predict=run['exit']==old['run']['exit'] and run['ready'] and not run['error'] and rev==baseline and err==old_err and data!=baseline
   entry['observations'].append(dict(observer=ob,reference_agreed=agree,status='verified' if predict else 'not-verified',first_difference_line=r.first_diff(baseline,data),actual=run))
  rows.append(entry)
print(json.dumps(rows,indent=2))
