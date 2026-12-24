"""check_pins.py ends as DIFFERENT for a digest in code that it can't account for. It can't run on Linux, but its search for digests can.
    python3 -B literals.py OLD NEW      names each file whose number of digests differs"""
import importlib.util, sys
from pathlib import Path
sys.dont_write_bytecode = True
got = []
for tree in map(Path, sys.argv[1:3]):
    spec = importlib.util.spec_from_file_location("pins", tree / "compiler/check_pins.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    found, _, total, _ = m.discover(tree, m.MAX_ENTRIES, tree / "compiler/m2/development/c_forms.py"); got.append({k: sum(v.values()) for k, v in found.items()}); print(tree.name, total, "digests in code")
odd = [k for k in set(got[0]) | set(got[1]) if got[0].get(k) != got[1].get(k)]; print("FAILED" if odd else "PASS", odd); sys.exit(bool(odd))
