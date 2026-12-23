"""Select inspected pure staging functions from patched run.py, no Windows build or other script code."""
import ast,pathlib,hashlib,json,re
D=pathlib.Path(__file__).resolve().parent;root=D.parent/'patched/reference/ocaml';script=root/'run.py'
a=ast.parse(script.read_text());chosen={'program_profile','guard_markers','guard_profile','sha256'}
const={'SOURCE_LOCK','SWITCH_LOCKS','READ_REGIONS','REGULAR_SOURCES','MODULES','INTERFACES','SITE_TABLES','GUARD_SITES'}
env={'hashlib':hashlib,'re':re}
for n in a.body:
 if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in const:
  env[n.targets[0].id]=ast.literal_eval(n.value)
 if isinstance(n,ast.FunctionDef) and n.name in chosen:
  exec(compile(ast.Module(body=[n],type_ignores=[]),'patched-run-pure-stage','exec'),env)
assert const|chosen <= set(env)
locked={}
for line in (env['SOURCE_LOCK']+env['SWITCH_LOCKS']['regular']).splitlines():
 h,s,k=line.split(' ',2);assert k not in locked
 locked[k]=dict(path=k,bytes=int(s),sha256=h)
assert len(locked)==18
out=D.parent/'prepared/staged';out.mkdir(parents=True)
rs=[]
for k,v in locked.items():
 raw=(root/'src'/('probe_switch_regular.ml' if k=='probe_switch.ml' else k)).read_bytes()
 assert len(raw)==v['bytes'] and hashlib.sha256(raw).hexdigest()==v['sha256'],k
 if k in env['READ_REGIONS']:st=env['program_profile'](raw,False,v,k)
 else:st=raw
 st=env['guard_profile'](st,False)
 if k in env['REGULAR_SOURCES']:
  assert (len(st),hashlib.sha256(st).hexdigest())==env['REGULAR_SOURCES'][k],k
 else:assert st==raw,k
 (out/k).write_bytes(st);rs.append(dict(path=k,bytes=len(st),sha256=hashlib.sha256(st).hexdigest(),source=v))
for module,(size,hh) in env['SITE_TABLES'].items():
 b=(root/'src'/(module+'-sites.json')).read_bytes()
 assert len(b)==size and hashlib.sha256(b).hexdigest()==hh
size,hh=env['GUARD_SITES'];b=(root/'src/guard-sites.json').read_bytes();assert len(b)==size and hashlib.sha256(b).hexdigest()==hh
(D/'REGULAR-STAGE.json').write_text(json.dumps(rs,indent=2)+'\n');print('18 patched source and regular locks, site-table and guard inventory hashes pass.')
