from pathlib import Path
import hashlib,json,subprocess,sys
q=Path('q0627');i=q/'inputs';T=Path(sys.argv[1]);T.mkdir()
m=json.loads((q/'public-inputs.json').read_text());rows={r['path']:r for r in m['files']}
h=lambda b:hashlib.sha256(b).hexdigest()
def get(p):
 b=(i/p).read_bytes();assert h(b)==rows[p]['sha256'];return b
for p in rows:
 if p.startswith('reference/ocaml/src/') or p in ('reference/ocaml/run.py','reference/ocaml/linux-quickstart.py','reference/ocaml/PROGRAM-INPUT.md'):
  f=T/p;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(get(p))
pp='cloud-deliveries/2026-12-24-last-lines-four/series/1-evaluator.patch'
parts=['diff --git '+x for x in get(pp).decode().split('diff --git ')[1:] if x.startswith('a/reference/ocaml/')]
r=subprocess.run(['patch','-p1','--batch','--forward','--fuzz=0'],cwd=T,input=''.join(parts),text=True,capture_output=True);print(r.returncode,r.stdout,r.stderr);assert r.returncode==0
P=i/'dot-deliveries/2026-12-24-DOT-0623-PRICES-OF-THE-LAST-TWO-PROGRAMS/measurement/source-bindings.json'
old=json.loads(P.read_text())
for p in sorted(T.rglob('*')):
 if p.is_file():
  rel=str(p.relative_to(T));assert rel in old and h(p.read_bytes())==old[rel]['sha256'],rel
  print(rel,h(p.read_bytes()))
assert set(old)=={str(p.relative_to(T)) for p in T.rglob('*') if p.is_file()}
print('exact source set matches bound 0623 prior source bindings')
