"""Use only inspected exact bound regular staging functions; skip Windows execution."""
import ast,hashlib,json,pathlib,re
from pathlib import Path
p=Path('inputs/reference/ocaml/run.py')
a=ast.parse(p.read_text())
wanted={'MODULES','INTERFACES','SOURCE_LOCK','SWITCH_LOCKS','READ_REGIONS','REGULAR_SOURCES','lock_entries','program_profile','guard_markers','guard_profile','stage_sources','sha256'}
nodes=[]
for n in a.body:
    if isinstance(n,ast.FunctionDef) and n.name in wanted:nodes.append(n)
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in wanted for t in n.targets):nodes.append(n)
e={'Path':Path,'HERE':p.parent,'re':re,'hashlib':hashlib}
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),e)
rows=e['lock_entries'](e['SOURCE_LOCK']+e['SWITCH_LOCKS']['regular'],18)
for name,lock in rows.items():
    f=p.parent/'src'/('probe_switch_regular.ml' if name.name=='probe_switch.ml' else str(name))
    b=f.read_bytes();assert len(b)==lock['bytes'] and hashlib.sha256(b).hexdigest()==lock['sha256']
out=Path('prepare/staged')
names=e['stage_sources'](out,False,rows)
ans=[]
for name in names:
    b=(out/name).read_bytes();actual=(len(b),hashlib.sha256(b).hexdigest())
    lock=rows[Path(name)]; expected=e['REGULAR_SOURCES'].get(name,(lock['bytes'],lock['sha256']))
    assert actual==expected,(name,actual,expected)
    ans.append(dict(name=name,bytes=actual[0],sha256=actual[1]))
Path('delivery/STAGED.json').write_text(json.dumps(ans,indent=2)+'\n')
print('18 exact staged regular source locks')
