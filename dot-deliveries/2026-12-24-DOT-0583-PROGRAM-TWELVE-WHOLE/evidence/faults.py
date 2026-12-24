import pathlib,subprocess,tempfile,json,shutil,os
q=pathlib.Path('q0583').resolve();root=q.parent;p=q/'patched'; sh=pathlib.Path('reference/lean/E3-shelf')
faults=[
('constant admitted as rational factor','MathInt','∃ m n d e : Nat, 0<m ∧ 0<n','∃ m n d e : Nat, 0≤m ∧ 0<n'),
('composite modulus','Certificates','def PrimeList (p : Nat) : Prop := p=2 ∨ p=3 ∨ p=5 ∨ p=7','def PrimeList (p : Nat) : Prop := p=2 ∨ p=3 ∨ p=5 ∨ p=7 ∨ p=4'),
('miss degree half','Certificates','2*d.length≤fs.length-1 → PolyMath.Reduced p d →','2*d.length<fs.length-1 → PolyMath.Reduced p d →'),
('empty rows','Certificates','def ModCertGood (as : List Int) (rs : List (Nat×List (List Nat))) : Prop :=\n  2≤as.length ∧ as.getLastD 0=1 ∧ rs≠[]','def ModCertGood (as : List Int) (rs : List (Nat×List (List Nat))) : Prop :=\n  2≤as.length ∧ as.getLastD 0=1 ∧ True'),
('weaken joined theorem','Certificates','MathGauss.IrreducibleQ as ∧\n      ((j=1','True ∧\n      ((j=1'),
('weaken price uniqueness','Certificates','∀ q, Returns program x (ans j) q → q=price := by','∀ q, Returns program x (ans j) q → True := by'),
('change generated body','ProgramBodies1','⟨"f_monic", "s1"⟩','⟨"f_monic", "s1-FAULT"⟩'),
('change submitted graph','JSON',None,None)]
pins=json.loads((p/sh/'checks/poly_pins.json').read_text())
with tempfile.TemporaryDirectory(dir=q) as td:
 t=pathlib.Path(td); (t/sh/'checks').mkdir(parents=True)
 for f in list(pins)+[str(sh/'checks/poly_pins.json'),str(sh/'checks/poly_verify.py')]:
  d=t/f;d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p/f,d)
 for title,module,old,new in faults:
  f=sh/f'Shelf/Poly/{module}.lean' if module!='JSON' else pathlib.Path('examples/12-irreducible-polynomial/program.json')
  if not (t/f).exists():raise RuntimeError(f)
  original=(t/f).read_text()
  if old:
   assert original.count(old)==1,(title,original.count(old))
   changed=original.replace(old,new)
  else:
   data=json.loads(original); d=data['program']['definitions']['f_monic']['sites']['s1'];print('graph site',d)
   # replace site by legal literal zero; identity must detect, not a native semantic claim.
   d[2].reverse();changed=json.dumps(data)
  (t/f).write_text(changed)
  r=subprocess.run(['python',str(t/sh/'checks/poly_verify.py')],capture_output=True,text=True)
  assert r.returncode!=0
  print(title,'REFUSED',r.stderr.strip(),flush=True)
  if module!='JSON': 
   dest=q/'fault-lean'/f'{len(list((q/"fault-lean").glob("*.lean")))+1:02d}.lean';dest.parent.mkdir(exist_ok=True);dest.write_text(changed)
  (t/f).write_text(original)
