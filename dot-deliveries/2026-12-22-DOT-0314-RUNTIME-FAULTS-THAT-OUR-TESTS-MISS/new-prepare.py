"""Append one independently frozen ordinary tuple-subject witness, no evaluation."""
import argparse,sys,shutil
from pathlib import Path
import run as r
p=argparse.ArgumentParser()
for k in ('public','work','delivery'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();sys.path.insert(1,str((a.public/'compiler/m2/machine').resolve()));import a1_bundle,a1_emit
panel=r.load(a.work/'panel.json');prep=r.load(a.work/'prepared.json');assert len(panel)==len(prep)==273;shutil.copyfile(a.work/'panel.json',a.work/'PANEL-BEFORE-NEW.json');shutil.copyfile(a.work/'prepared.json',a.work/'PREPARED-BEFORE-NEW.json')
raw=(a.delivery/'NEW-TUPLE-SUBJECT.json').read_bytes();assert r.sha(raw)=='e4186de80689ae6f05aad546da99a920c13b71b04590fcde9071ae0271a45e17';id='NEW-tuple-subject';(a.work/'docs'/(id+'.json')).write_bytes(raw)
panel.append(dict(id=id,bank='NEW',name='tuple-subject',sha256=r.sha(raw),bytes=len(raw),prediction={'paid':[2,0],'events':2,'result':'option.0(⟨⟩)','linked':[[1,0],[1,0]],'subject_header':{'arity':0,'kind':'tuple'}}))
try:
 units,meta=a1_bundle.bundle(raw,'production',None,0);digest=r.sha(b''.join(k.encode()+b'\0'+bytes.fromhex(r.sha(v)) for k,v in sorted(units.items())));folder=a.work/'bundles'/digest;folder.mkdir(exist_ok=True)
 for k,v in units.items():
  if (folder/k).exists():assert (folder/k).read_bytes()==v
  else:(folder/k).write_bytes(v)
 offered={}
 for ob in r.OBS:
  _,offer,info=a1_emit.prepare(raw,ob);(a.work/'offers'/(id+'-'+ob+'.json')).write_bytes(offer);offered[ob]=r.sha(offer)
 prep.append(dict(id=id,bundle=digest,unit_sha={k:r.sha(v) for k,v in sorted(units.items())},offer_sha=offered,problem=None))
except Exception as exc:prep.append(dict(id=id,bundle=None,problem=type(exc).__name__+': '+str(exc)[:300]))
r.dump(a.work/'panel.json',panel);r.dump(a.work/'prepared.json',prep);print('new witness prepared:',prep[-1]['bundle'] is not None)
