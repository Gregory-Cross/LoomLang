"""ctext.py TREE OUT : for every kept start that TREE's compiler takes: the digests of its program text, and of the rest of its bundle. Production mode, the default depth."""
import hashlib, json, sys, collections
from pathlib import Path
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
tree = Path(sys.argv[1]); sys.path.insert(0, str(tree / "compiler/m2/machine")); import a1_bundle, a1_emit
sha = lambda b: hashlib.sha256(b).hexdigest(); out = {}; units = {}
for i, line in enumerate(open("starts.jsonl", encoding="utf-8")):
    where, t = json.loads(line); d = json.loads(t)
    try: u, m = a1_bundle.bundle(a1_emit.written(d), "production", None, 0)
    except Exception as e: out[i] = ["refused", type(e).__name__ + ": " + str(e)]; continue
    p = u.pop("program.c"); r = sha(repr(sorted(u.items())).encode()); prof = d["context"]["descriptors"]["profile"]
    out[i] = ["image", sha(p), prof, a1_emit.edition_name(prof), m.get("subject"), m.get("export") if isinstance(m.get("export"), str) else None]
    if r not in units: units[r] = [a1_emit.edition_name(prof), {k: v.decode() for k, v in u.items()}]
json.dump([out, units], open(sys.argv[2], "w"))
