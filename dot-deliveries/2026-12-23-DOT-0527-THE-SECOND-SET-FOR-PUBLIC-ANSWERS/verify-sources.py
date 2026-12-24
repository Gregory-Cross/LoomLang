"""Verify all exact sealed inputs and regular-profile transformation, no unbound source fetch."""
import pathlib,hashlib,json,importlib.util
r=pathlib.Path(__file__).resolve().parents[1]; q=next((r/'inputs/dot-deliveries').glob('*0520*')); j=json.loads((r/'public-inputs.json').read_text())
for i in j['files']:
 b=(r/'inputs'/i['path']).read_bytes();assert len(b)==i['bytes'] and hashlib.sha256(b).hexdigest()==i['sha256']
sp=importlib.util.spec_from_file_location('bound_ref',r/'inputs/reference/ocaml/run.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
locks=m.lock_entries(m.SOURCE_LOCK+m.SWITCH_LOCKS['regular'],18);out=r/'staged';out.mkdir(exist_ok=True)
m.stage_sources(out,False,locks)
for x in json.loads((q/'STAGED.json').read_text()):
 b=(out/x['path']).read_bytes();p=r.parent/'q0520/build-clean'/x['path']
 assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'] and b==p.read_bytes()
compat=next((r/'inputs/dot-deliveries').glob('*0302*'))/'evaluator/compat.ml'
assert compat.read_bytes()==(r.parent/'q0520/build-clean/compat.ml').read_bytes()
assert hashlib.sha256((r.parent/'q0520/build-clean/evaluator').read_bytes()).hexdigest()=='a89b0fde391e77b6c8eb12edfa3654400d4ab5ff7dbf7bc5db6102e51f1e6b09'
print(len(j['files']),'input bindings, 18 staged sources, compat + binary digest passed')
