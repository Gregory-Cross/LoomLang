"""Local Linux diagnostic only; use repository's locked regular/probe source transform, not the Windows builder."""
import fcntl, importlib.util, os, pathlib, resource, subprocess, sys
resource.setrlimit(resource.RLIMIT_AS, (1024**3,1024**3))
P=pathlib.Path
root=P(sys.argv[1]).resolve()
out=P(sys.argv[2]).resolve()
probe='--probe' in sys.argv[3:]
spec = importlib.util.spec_from_file_location("staging", root / 'reference' / 'ocaml' / 'run.py')
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
out.mkdir()
locks=r.lock_entries(r.SOURCE_LOCK + r.SWITCH_LOCKS['probe' if probe else 'regular'],18)
expect=locks.copy()
for name,bound in (r.PROBE_SOURCES if probe else r.REGULAR_SOURCES).items(): expect[P(name)]=r.expected_binding(name,bound)
names=r.stage_sources(out,probe,locks)
for name in names:
    if r.binding(out/name,name)!=expect[P(name)]: raise RuntimeError(name)
print('matched staged',len(names),'sources')
with (out.parent.parent/'native.lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    subprocess.run(['ocamlopt','-version'],check=True)
    cmd=['ocamlopt','-o','evaluator']
    for m in r.MODULES:
        if m in r.INTERFACES: cmd.append(m+'.mli')
        cmd.append(m+'.ml')
    subprocess.run(cmd, cwd=out,check=True)
