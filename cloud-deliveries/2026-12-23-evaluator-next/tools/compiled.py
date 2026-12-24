"""The programs of the kept test as compiled programs: the same digests as kept.json?  python3 -I -B compiled.py TREE     Linux, gcc
They are built as the sealed set of edition 3 builds its own. Another implementation than the evaluator, so equal digests confirm the table."""
import collections, hashlib, importlib.util, json, os, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
tree = Path(sys.argv[1]).resolve()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


K, T = load("kept", tree / "reference/ocaml/tests/kept.py"), load("e3", tree / "compiler/m2/editions/E3/tests/run.py")
table = json.loads((tree / "reference/ocaml/tests/kept.json").read_bytes()); seen = collections.Counter()
with tempfile.TemporaryDirectory() as folder:
    os.mkdir(folder + "/build"); side = T.Compiled(str(tree), folder + "/build"); null = os.open(os.devnull, os.O_WRONLY)
    for name, want in table.items():
        doc = K.PROGRAMS[name][0]; raw = json.dumps(doc, ensure_ascii=False).encode()
        try: program = side.build("p%d" % sum(seen.values()), doc, "production", [])
        except Exception as e: seen["no image"] += 2; print(name, "no image:", repr(e)[:160]); continue
        for o in K.OBSERVERS:
            p = subprocess.run([str(program)], input=side.emit.prepare(raw, o)[1], capture_output=True, pass_fds=(null,), env=dict(LOOM_M1_READY=str(null), LOOM_M2_LIVE=str(null), LOOM_M2_CHALLENGE="0" * 32))
            same = [p.returncode, len(p.stdout), hashlib.sha256(p.stdout).hexdigest()] == want[o]; seen["equal" if same else "DIFFERENT"] += 1
            if not same: print(name, o, p.returncode, len(p.stdout), p.stderr[:150])
print(dict(seen))
