import pathlib,subprocess,re,os,sys
q=pathlib.Path('q0528/work');r=q/'stage/reference/lean/E3';o=q/'olean';old=pathlib.Path('q0522/work/refactored/reference/lean/E3')
built={}
walk={'.'.join(p.relative_to(r).with_suffix('').parts) for p in (r/'LoomE3/Programs/Shortest').glob('*.lean')}
walk|={'LoomE3.Programs.ProofTools','LoomE3.Programs.ProofCompact'}
# Verified changed walk chain completed; already rebuilt all those modules.
def rec(m):
 if m in built:return built[m]
 f=r.joinpath(*m.split('.')).with_suffix('.lean');orig=old/f.relative_to(r)
 deps=[rec(x) for x in re.findall(r'^import (LoomE3\S*)',f.read_text(),re.M)]
 t=o.joinpath(*m.split('.')).with_suffix('.olean')
 diff=(not orig.exists()) or (f.read_bytes()!=orig.read_bytes()) or any(deps)
 if m in walk:
  assert t.exists()
  built[m]=diff;return diff
 if diff or not t.exists():
  if t.exists():t.unlink()
  t.parent.mkdir(parents=True,exist_ok=True)
  print('BUILD',m,flush=True)
  r0=subprocess.run(['bash',str(q/'run.sh'),'-o',str(t),str(f)],capture_output=True,text=True)
  print(r0.stdout,r0.stderr,flush=True)
  if r0.returncode or 'warning:' in r0.stdout+r0.stderr:raise SystemExit(1)
  built[m]=True
 else:built[m]=False
 return built[m]
rec('LoomE3');rec('Main')
print('MODULES',len(built),'changed or dependent',sum(built.values()))
