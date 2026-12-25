"""Three real programs of a4-pair, each with something that no document of edition 4's set tries, against the records that a4_real.json names.
python3 -B a4_real.py NEW_FOLDER [EVALUATOR]     Linux, with gcc: a trial build, not the pinned one. Some 5 seconds. With EVALUATOR, the evaluator runs them too.

The set in editions/E4/tests is closed, so these stand here. Whoever changes the runtime, the emitter or the evaluator runs them, beside the set.
  p03-1001digit   a product of 3,322 by 3,322 binary digits. The set stops at 300
  p10-small1      16 parameters of one definition, 1,297 sites
  sort-4-drop     285 activations, 17 definitions, 2,204 lines"""
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine")]
import a1_bundle
import a1_emit
from c_forms import FLAGS

STANDINS = HERE.parent / "editions/E3/tests/linux"      # windows.h and io.h


def build(raw, folder):
    units, _ = a1_bundle.bundle(raw, "production", None, 0)
    folder.mkdir()
    for name, text in units.items():
        (folder / name).write_bytes(text)
    subprocess.run(["gcc", *FLAGS, "-isystem", str(STANDINS), *sorted(n for n in units if n.endswith(".c")), "-o", "program"], cwd=folder, check=True)
    return folder / "program"


def compiled(program, raw, observer):
    """The record, and what else went wrong: an exit, words on standard error, no word that it is ready, a block or an owner that isn't given back."""
    files = [open(program.parent / name, "w+b") for name in ("ready", "live")]
    ready, live = (f.fileno() for f in files)
    env = dict(LOOM_M1_READY=str(ready), LOOM_M2_LIVE=str(live), LOOM_M2_CHALLENGE=secrets.token_hex(16))
    p = subprocess.run([str(program)], input=a1_emit.prepare(raw, observer)[1], capture_output=True, env=env, pass_fds=(ready, live), timeout=60)
    said, count = [(f.seek(0), f.read(), f.close())[1] for f in files]
    n = json.loads(count or b"{}")
    closed = n.get("evidence") == "ok" and n["blocks_allocated"] == n["blocks_freed"] and n["owners_acquired"] == n["owners_released"]
    return p.stdout, [w for w, bad in (("exit %d" % p.returncode, p.returncode), (p.stderr.decode("utf-8", "replace")[:200], p.stderr), ("not ready", said != b"R"), ("not closed", not closed)) if bad]


def evaluated(evaluator, raw, observer):
    d = json.loads(raw)
    p = subprocess.run([evaluator, d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
    return p.stdout, [w for w, bad in (("exit %d" % p.returncode, p.returncode), (p.stderr.decode("utf-8", "replace")[:200], p.stderr)) if bad]


def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    if len(sys.argv) == 3 and not (os.path.isfile(sys.argv[2]) and os.access(sys.argv[2], os.X_OK)):
        raise SystemExit("There is no evaluator that can run at " + sys.argv[2])
    out = Path(sys.argv[1]).resolve()
    if out.exists():
        raise SystemExit("The folder exists already: choose another name.")
    out.mkdir()
    due_runs = 6 * (len(sys.argv) - 1)      # three programs, two observers, one side or two
    wrong = runs = 0
    for name, records in json.loads((HERE / "a4_real.json").read_text(encoding="utf-8")).items():
        raw = (HERE / "real" / (name + ".json")).read_bytes()
        program = build(raw, out / name)
        for observer, due in records.items():
            sides = [("compiled", *compiled(program, raw, observer))]
            if len(sys.argv) == 3:
                sides.append(("evaluator", *evaluated(os.path.abspath(sys.argv[2]), raw, observer)))
            for side, record, faults in sides:
                if [len(record), record.count(b"\n"), hashlib.sha256(record).hexdigest()] != due:
                    faults.append("another record")
                runs += 1
                wrong += bool(faults)
                print("FAILED" if faults else "ok", name, observer, side, "; ".join(faults))
    print("FAILED" if wrong or runs != due_runs else "PASS", runs, "runs of", due_runs, "due,", wrong, "wrong")
    return bool(wrong or runs != due_runs)


if __name__ == "__main__":
    sys.exit(main())
