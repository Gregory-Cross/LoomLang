"""Build additive shelf patches (no repo writes), one per module <=90k.
Inputs are exact published 0547, 0551 and this card's proved sources."""
import sys,pathlib,re,json,hashlib,difflib
base=pathlib.Path(sys.argv[1]);new=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3]);out.mkdir(exist_ok=True)
p47=next((base/'dot-deliveries').glob('*0547*'));p51=next((base/'dot-deliveries').glob('*0551*'))
m={}
for n in ['PrimeProgram','PrimeMath','PrimeBridge','Addmod','CheckEntry','PowerDemo','Recurrences']:
 m[n]=p47/(n+'.lean')
for p in p51.glob('*.lean'):m[p.stem]=p
for p in new.glob('*.lean'):
 # Only modules affirmed in proof inventory passed. Unchecked source not silently installed.
 if p.name in set(json.load(open(new/'PATCH-PROVED.json'))['modules']):m[p.stem]=p
# Distinct independent fault modules not in aggregate; compile each on its own.
for j in range(5):m['Fault'+str(j)]=p47/('Fault'+str(j)+'.lean')
rows=[]
def emit(path,data,old=None):
 p='reference/lean/E3-shelf/'+path
 if old is None:
  patch=f'diff --git a/{p} b/{p}\nnew file mode 100644\n--- /dev/null\n+++ b/{p}\n@@ -0,0 +1,{len(data.splitlines())} @@\n'+''.join('+'+l+'\n' for l in data.splitlines())
 else:
  patch=f'diff --git a/{p} b/{p}\n'+''.join(difflib.unified_diff(old.splitlines(keepends=True),data.splitlines(keepends=True),fromfile='a/'+p,tofile='b/'+p))
 n=len(rows)+1;f=out/f'{n:04}-{path.replace("/","-")}.patch';f.write_text(patch)
 assert f.stat().st_size<90000,(f,f.stat().st_size)
 rows.append(dict(path=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bytes=f.stat().st_size,target=p,post_sha256=hashlib.sha256(data.encode()).hexdigest()))
for name,p in sorted(m.items()):
 s=p.read_text()
 s=re.sub(r'^import (\w+)[ \t]*$',lambda x:'import Shelf.Prime.'+x[1] if x[1] in m else x[0],s,flags=re.M)
 emit('Shelf/Prime/'+name+'.lean',s)
# root cloud Shelf.lean exact postimage in 0004; add only qualified module import.
inventory=json.load(open(new/'PATCH-PROVED.json'))
imports=inventory['aggregate']
emit('Shelf/Prime.lean',''.join('import Shelf.Prime.'+n+'\n' for n in imports))
old='import Shelf.Proved\nimport Shelf.Pell.ShelfAudit\n'
emit('Shelf.lean',old+'import Shelf.Prime\n',old)
emit('PRIME-CHECKS.md',"""# Prime certificate extension
Apply the exact two-proved-programs stages first; then these additive per-module patches in order.
The aggregate imports Shelf.Prime.Finish, and the final theorem is LoomE3.ShelfPrime.ordinaryYesPrime.
It has no well-formed input hypothesis. The exact Value-level E3 successful returned prime tag yields same-number question and PrimeNat. No native/compiler bridge claimed.
On an isolated Linux scratch copy with Lean 4.34.0 and exact package dependencies, run lake build from this directory under the shared build slot. Then run each independent fault module separately:
    lake env lean Shelf/Prime/Fault0.lean
    lake env lean Shelf/Prime/Fault1.lean
    lake env lean Shelf/Prime/Fault2.lean
    lake env lean Shelf/Prime/Fault3.lean
    lake env lean Shelf/Prime/Fault4.lean
The five fault modules intentionally reuse names, not imported together. Each proves a negation of universal prime soundness for a different mutated program. This does not make healthy soundness conditional. Healthy local guard-rejection proofs are imported via Shelf.Prime.PrimeReject and RowsReject. Their exact one-site mutation proof-break checks were previous card evidence.
These qualified-path combined-cloud build/check commands are NOT RUN for this packet. Standalone unqualified proof modules kernel-checked against exact matching core, package postimages and static import graph verified. Do not claim installation/independent acceptance.
""")
(out/'PATCH-BINDINGS.json').write_text(json.dumps({'files':rows,'base':'apply 0001..0006 exact bound cloud patches first','integrated_build':inventory['integrated_build']},indent=2)+'\n')
(out/'SHA256SUMS').write_text(''.join(f"{r['sha256']}  {r['path']}\n" for r in rows))
print(len(rows),sum(r['bytes'] for r in rows))
