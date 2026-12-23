"""stage.py REPO OUT : the staged probe sources of REPO with their build.json, as the source gate wants them (pins of run.py kept)."""
import sys,json; from pathlib import Path
sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]+'/reference/ocaml'); import run
out=Path(sys.argv[2]); out.mkdir(parents=True); locks=run.lock_entries(run.SOURCE_LOCK+run.SWITCH_LOCKS['probe'],18)
names=run.stage_sources(out,True,locks)
for n in names:
    want=run.expected_binding(n,run.PROBE_SOURCES[n]) if n in run.PROBE_SOURCES else locks[Path(n)]
    assert run.binding(out/n,n)==want,n
(out/'build.json').write_text(json.dumps({'profile':'probe','source_inputs':[run.binding(out/n,n) for n in names]}))
