from pathlib import Path
import subprocess,sys,difflib,re
root=Path(sys.argv[1]);stage=Path(sys.argv[2]);out=root/'delivery';E=stage/'reference/lean/E4-shelf'
P=root/'inputs/cloud-deliveries/2026-12-24-proth-and-parity/proofs'
def showdiff(before,after,path):
 return ''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/'+path,tofile='b/'+path))
for i,name in enumerate(['01-proth.patch','02-rows.patch'],1):
 parts=['diff --git '+x for x in (P/name).read_text().split('diff --git ')[1:]]
 keep=[x for x in parts if not x.startswith('diff --git a/reference/lean/E4-shelf/Shelf4.lean ') and not x.startswith('diff --git a/reference/lean/E4-shelf/Shelf4/Prim.lean ')]
 a=(E/'Shelf4.lean').read_text();b=a+('import Shelf4.Proth.Cost\n' if i==1 else 'import Shelf4.Rows.Examples\n')
 if i==1:
  prim=(E/'Shelf4/Prim.lean').read_text()
  assert 'theorem xor_nat (x y:Nat)' in prim and 'theorem shl_nat (x y:Nat)' in prim
 p=showdiff(a,b,'reference/lean/E4-shelf/Shelf4.lean')+''.join(keep)
 (out/f'fitted-{name}').write_text(p)
 r=subprocess.run(['patch','-p1','--batch','--fuzz=0'],cwd=stage,input=p,text=True,capture_output=True)
 print(name,r.returncode,r.stdout,r.stderr);assert r.returncode==0
# Transplant exact new audit content, no deletion of joined claims.
p=(P/'03-audit.patch').read_text()
add='\n'.join(l[1:] for l in p.splitlines() if l.startswith('+') and not l.startswith('+++'))
start=add.index('/- Proth:');end=add.index('end RowsClaims')+len('end RowsClaims')
claims=add[start:end]+'\n\n'
f=E/'checks/Audit.lean';a=f.read_text();b=a.replace('  /- any program -/','  /- 16,17 -/ `LoomE4.ProthShelf.prothRun, `LoomE4.ProthShelf.yes_iff_good, `LoomE4.ProthShelf.Price.allowance_returns, `LoomE4.ProthShelf.Price.allowance_unique,\n    `LoomE4.ProthShelf.Price.exactGoodPrice, `LoomE4.ShelfRows.rowsRun, `LoomE4.ShelfRows.exampleSat, `LoomE4.ShelfRows.exampleUnsat, `LoomE4.ShelfRows.program_admitted,\n  /- any program -/').replace('/-! The programs -/',claims+'/-! The programs -/').replace('  same4 "13-code-distance" LoomE4.ShelfCode.program','  same4 "13-code-distance" LoomE4.ShelfCode.program\n  same4 "program-proth" ProthGenerated.program\n  same4 "program-rows" LoomE4.ShelfRows.program')
assert claims in b
d=showdiff(a,b,'reference/lean/E4-shelf/checks/Audit.lean')
f=E/'README.md';a=f.read_text();b=a.replace('# Proofs about three programs of edition 4','# Proofs about five programs of edition 4').replace('This folder has three of them written','This folder has three existing programs written')
b=b.replace('For 08 it also proves','Two additional proposed shelf programs have proofs here: 16 Proth prime, data/program-proth.json; 17 packed binary equations, data/program-rows.json.\n\nFor 08 it also proves')
r0=add.index('**Program 16.**');r1=add.index('- Two inputs, one of each kind')+len('- Two inputs, one of each kind, get their yes (`exampleSat`, `exampleUnsat`).')
s=add[r0:r1]
# added-only text doesn't include context; insert before existing heading or disclaimer
marker='**Both editions.**'
assert marker in b;b=b.replace(marker,s+'\n\n'+marker)
d+=showdiff(a,b,'reference/lean/E4-shelf/README.md')
f=E/'checks/check.py';a=f.read_text()
b=a.replace('SHELF = {', 'EXTRA = {"program-proth": ("16-proth-prime", ("lt", "s1")), "program-rows": ("17-binary-equations", ("lt", "s1"))}\nDATA.update({f"reference/lean/E4-shelf/data/{n}.json": where for n, (_, where) in EXTRA.items()})\nSHELF = {',1)
b=b.replace('    began = time.time()', '''    for name, (shelfname, _) in EXTRA.items():
        shelf = place.parents[2] / f"examples/{shelfname}/program.json"
        if shelf.exists() and shelf.read_bytes() != (place / f"data/{name}.json").read_bytes():
            say(f"{name}: shelf/data mismatch")
            return 1
    began = time.time()''',1)
b=b.replace('or "one definition: " not in out:', 'or any(f"program: data/{n} is that of the theorems" not in out for n in EXTRA) or "one definition: " not in out:')
b=b.replace('    for f in SHELF:', '    for f in list(SHELF) + [f"examples/{name}/program.json" for name, _ in EXTRA.values() if (ROOT / f"examples/{name}/program.json").exists()]:',1)
b=b.replace('    *((f"the file of program {n[:2]} asks another question"', '    *((f"the file of {n} asks another question", f"reference/lean/E4-shelf/data/{n}.json", None, None) for n in EXTRA),\n    *((f"the file of program {n[:2]} asks another question"',1)
d+=showdiff(a,b,'reference/lean/E4-shelf/checks/check.py')
(out/'fitted-03-audit.patch').write_text(d)
r=subprocess.run(['patch','-p1','--batch','--fuzz=0'],cwd=stage,input=d,text=True,capture_output=True)
print('03-audit',r.returncode,r.stdout,r.stderr);assert r.returncode==0
