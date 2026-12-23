"""Append all 21 unused prior card documents in frozen content order, no execution."""
import argparse,hashlib,json,shutil,sys
from pathlib import Path
import run as r
p=argparse.ArgumentParser()
for k in ('public','work','delivery','prior'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();sys.path.insert(1,str((a.public/'compiler/m2/machine').resolve()));import a1_bundle,a1_emit
panel=r.load(a.work/'panel.json');prep=r.load(a.work/'prepared.json');assert len(panel)==len(prep)==252
shutil.copyfile(a.work/'panel.json',a.work/'PANEL-INITIAL.json');shutil.copyfile(a.work/'prepared.json',a.work/'PREPARED-INITIAL.json')
chosen={x['sha256'] for x in r.load(a.prior/'CHOSEN.json')['selected_documents']};files=[x for x in sorted((a.prior/'new-docs').glob('*.json')) if r.sha(x.read_bytes()) not in chosen];assert len(files)==21
out=[]
for f in files:
 raw=f.read_bytes();name='SUP-'+f.stem;out.append(dict(id=name,bank='SUP',name=f.stem,sha256=r.sha(raw),bytes=len(raw),prediction='prior exact 0304 document; compare unchanged actual reference'))
 (a.work/'docs'/(name+'.json')).write_bytes(raw)
 try:
  units,meta=a1_bundle.bundle(raw,'production',None,0);digest=r.sha(b''.join(k.encode()+b'\0'+bytes.fromhex(r.sha(v)) for k,v in sorted(units.items())))
  folder=a.work/'bundles'/digest;folder.mkdir(exist_ok=True)
  for k,v in units.items():
   if (folder/k).exists():assert (folder/k).read_bytes()==v
   else:(folder/k).write_bytes(v)
  offered={}
  for ob in r.OBS:
   _,offer,info=a1_emit.prepare(raw,ob);dst=a.work/'offers'/(name+'-'+ob+'.json');dst.write_bytes(offer);offered[ob]=r.sha(offer)
  prep.append(dict(id=name,bundle=digest,unit_sha={k:r.sha(v) for k,v in sorted(units.items())},offer_sha=offered,problem=None))
 except Exception as exc:prep.append(dict(id=name,bundle=None,problem=type(exc).__name__+': '+str(exc)[:300]))
r.dump(a.work/'panel.json',panel+out);r.dump(a.work/'prepared.json',prep);r.dump(a.delivery/'SUPPLEMENT-INPUTS.json',out)
print('supplement',len(out),'compiled candidates',sum(x['bundle'] is not None for x in prep[-21:]))
