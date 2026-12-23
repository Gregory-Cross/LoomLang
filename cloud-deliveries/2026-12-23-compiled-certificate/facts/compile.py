"""What notices a broken property of the C side? The accepted text leaf.c (and programs with calls) with one thing changed.
Order of the possible witnesses: compiler, linker, the runtime's own refusal, the record, nobody. If the layouts of two units differ, nothing is run."""
import json, subprocess, shutil, sys
from pathlib import Path
import docs, rig, witness
HERE = Path(__file__).resolve().parent
LEAF = docs.contributor()[0]
FLAGS = [f for f in rig.CC[1:]]
PRE = b"#define LOOM_A1 1\n#define LOOM_A2 1\n#define LOOM_A3 1\n#define A1_FILL 0\n#define A1_DEPTH 64\n"


def units(data=LEAF, mode="production"):
    u, _ = rig.a1_bundle.bundle(data, mode, None, 1 if mode == "development" else 0)
    return dict(u)


def trial(name, u, flags=FLAGS, extra={}, run=(), cc="gcc", observers=("ordinary", "linked-exact"), quiet=False):
    """run: the starts to run, or () if the program is not to be run."""
    at = HERE / "w/trial"
    shutil.rmtree(at, ignore_errors=True); at.mkdir(parents=True)
    for n, b in u.items(): (at / n).write_bytes(b)
    said = "compiles"
    for n in [n for n in u if n.endswith(".c")] + ["shim.c"]:
        p = subprocess.run([cc, *flags, *extra.get(n, []), "-I", str(at), "-I", str(rig.SHIM), "-c", str(at / n if n != "shim.c" else rig.SHIM / n), "-o", str(at / (n[:-2] + ".o"))], capture_output=True)
        if p.returncode:
            err = next((l for l in p.stderr.decode(errors="replace").splitlines() if "error" in l), "?")
            print(f"{name:62} | COMPILER, {n}: {err.split('error: ')[-1][:110]}", flush=True); return
        if p.stderr: said = "compiles with a warning"
    p = subprocess.run([cc, *map(str, at.glob("*.o")), "-o", str(at / "image")], capture_output=True)
    if p.returncode:
        err = next((l for l in p.stderr.decode(errors="replace").splitlines() if "multiple" in l or "undefined" in l), p.stderr.decode()[:200])
        print(f"{name:62} | {said}; LINKER: {err.split(': ', 1)[-1][-110:]}", flush=True); return
    said += ", links"
    if not run: print(f"{name:62} | {said}; NOT RUN", flush=True); return
    got = []
    for data in run:
        for o in observers:
            r = rig.run(at / "image", rig.a1_emit.prepare(data, o)[1])
            f = rig.judge(rig.reference(data, o), r)
            got.append((f or "equal", r[2].decode(errors="replace").strip()))
    different = [g for g in got if g[0] != "equal"]
    print(f"{name:62} | {said}; {len(got) - len(different)} of {len(got)} records equal {str(different[0])[:170] if different else ''}", flush=True)


def edit(u, n, old, new, times=1):
    old, new = old.encode(), new.encode()
    assert u[n].count(old) == times, (n, old, u[n].count(old))
    return {**u, n: u[n].replace(old, new)}


def prefix(u, names, old, new):
    return {n: b.replace(old.encode(), new.encode(), 1) if n in names else b for n, b in u.items()}
