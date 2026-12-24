"""Create an exact, reviewable all-additions unified diff against the card base.
Usage: python -B make_patch.py <sealed-inputs> <reassembled-delivery> <output-diff> <manifest>
The prior proof source is retrieved from the two verified earlier output manifests,
including their exact text shards. New sources are in this delivery. No Git action.
"""
from pathlib import Path
import hashlib,json,re,difflib,sys
inputs,delivery,patch,manifest=map(Path,sys.argv[1:])
def digest(b):return hashlib.sha256(b).hexdigest()
def get_bound(folder,name):
 m=json.loads((folder/'OUTPUT_BINDINGS.json').read_text())
 fs={r['path']:r for r in m['files']}
 if name in fs:
  b=(folder/name).read_bytes();assert digest(b)==fs[name]['sha256'] and len(b)==fs[name]['bytes'];return b
 recon=folder/'RECONSTRUCTION.json';b=recon.read_bytes();assert digest(b)==fs['RECONSTRUCTION.json']['sha256']
 rec=next(r for r in json.loads(b)['files'] if r['path']==name)
 data=b''
 for r in rec['parts']:
  p=(folder/r['path']).read_bytes();assert digest(p)==r['sha256']==fs[r['path']]['sha256'] and len(p)==r['bytes'];data+=p
 assert digest(data)==rec['sha256'] and len(data)==rec['bytes'];return data
old=next((inputs/'dot-deliveries').glob('*0506*')); math=next((inputs/'dot-deliveries').glob('*0501*'))
assert digest((old/'OUTPUT_BINDINGS.json').read_bytes())=='b0a0888a9eb8609adccb214687bcfce41351b65f28f2df3398f6c7fdde3f2301'
assert digest((math/'OUTPUT_BINDINGS.json').read_bytes())=='c446b88d0910cd9133205d75baae562052f9c5ea30d9f830d478fd8ed5325d9d'
base='reference/lean/E3/LoomE3/Programs/'
modules={}
for n in ['Shelf10','Ladder','Entry','Finish','Turn','BadEntry','Join','JoinRows','InverseEntry']:
 modules[n]=(base+'Pell10/'+n+'.lean',get_bound(old,n+'.lean'))
for n in ['Period','LoopBridge']:
 modules[n]=(base+'Pell10/'+n+'.lean',get_bound(math,n+'.lean'))
for n in ['RejectSites','Reject0','Reject1','Reject2']:
 path=delivery/'LoomE3/Programs/Pell10'/f'{n}.lean';modules[n]=(base+'Pell10/'+n+'.lean',path.read_bytes())
for n in ['PellWhole','PellLocal','RoadComparison']:
 path=delivery/'LoomE3/Programs'/f'{n}.lean';modules[n]=(base+'Pell10/'+n+'.lean',path.read_bytes())
for n in ['Inverse','LocalEval']:
 modules[n]=(base+n+'.lean',(delivery/'LoomE3/Programs'/f'{n}.lean').read_bytes())
recs=[];parts=[]
for name,(target,b) in sorted(modules.items()):
 s=b.decode('utf-8');changed=[]
 for line in s.splitlines(keepends=True):
  m=re.fullmatch(r'import ([A-Za-z][A-Za-z0-9_]*)(\n?)',line)
  if m and m[1] in modules:
   imported=modules[m[1]][0].removeprefix('reference/lean/E3/').removesuffix('.lean').replace('/','.')
   line='import '+imported+m[2]
  changed.append(line)
 out=''.join(changed).encode();lines=len(out.splitlines());assert lines<=1200,(target,lines)
 recs.append({'target':target,'source_sha256':digest(b),'target_sha256':digest(out),'bytes':len(out),'lines':lines})
 # all target paths are new at the stated base; no modifications to existing source or import entry
 assert not (inputs/target).exists(),target
 parts.append('diff --git a/'+target+' b/'+target+'\nnew file mode 100644\n')
 parts.extend(difflib.unified_diff([],out.decode().splitlines(keepends=True),fromfile='/dev/null',tofile='b/'+target))
payload=''.join(parts).encode();patch.write_bytes(payload)
manifest.write_text(json.dumps({'base':'4f07c55f64c65d85cfdf6802b48e21183f93eb77','patch_sha256':digest(payload),'patch_bytes':len(payload),'files':recs,'namespace_rebuild':'NOT RUN (flat-source proof kernel checked)'},indent=2)+'\n')
print(len(recs),max(r['lines'] for r in recs),len(payload),digest(payload))
