"""Makes the staged probe folder of a tree, with a build.json that the source gate can read. python3 -B manifest.py TREE OUT"""
import hashlib, importlib.util, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
tree, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("runner", tree / "reference/ocaml/run.py"); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
out.mkdir(parents=True)
names = R.stage_sources(out, True, R.lock_entries(R.SOURCE_LOCK + R.SWITCH_LOCKS["probe"], 18))
(out / "build.json").write_text(json.dumps(dict(profile="probe", source_inputs=[R.binding(out / n, n) for n in names])))
