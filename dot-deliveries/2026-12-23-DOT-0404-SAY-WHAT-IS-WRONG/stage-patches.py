import ast,hashlib,pathlib,re,shutil,json
from pathlib import Path
p=Path('inputs/reference/ocaml/run.py')
wanted={'READ_REGIONS','program_profile','guard_profile','guard_markers','sha256'}
ns=[]
for n in ast.parse(p.read_text()).body:
    if isinstance(n,ast.FunctionDef) and n.name in wanted:ns.append(n)
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name)and t.id in wanted for t in n.targets):ns.append(n)
e={'Path':Path,'re':re,'hashlib':hashlib}
exec(compile(ast.Module(body=ns,type_ignores=[]),str(p),'exec'),e)
rows=[]
for variant in ['path-only','joined']:
    d=Path(variant);raw=(d/'program.ml').read_bytes()
    lock={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
    projected=e['guard_profile'](e['program_profile'](raw,False,lock),False)
    shutil.copytree('prepare/staged',d/'prepare/staged')
    (d/'prepare/staged/program.ml').write_bytes(projected)
    (d/'delivery').mkdir();shutil.copy('delivery/compat.ml',d/'delivery/compat.ml')
    rows.append(dict(variant=variant,postimage=lock,staged_sha256=hashlib.sha256(projected).hexdigest(),staged_bytes=len(projected)))
Path('delivery/PATCH-STAGED.json').write_text(json.dumps(rows,indent=2)+'\n')
