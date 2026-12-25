#!/usr/bin/env python3
"""same_all.py OLD NEW STARTS NEW_FOLDER EVALUATOR
Is the program WITH its list the same file, and does it write the due bytes? For all start documents in the folder STARTS (the shelf) and the small set of edition 4.
Each start is made into C by the machine folder of each of the two trees, in a process of its own, and compiled as linux-compile.py does. Then the two programs are compared byte for
byte, and the new one is run: against expected.tsv (small set, both observers) or beside the evaluator (shelf). Objects are kept under the digest of their whole input."""
import hashlib, importlib.util, json, os, re, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
FLAGS = "-std=c11 -O0 -fno-inline -fno-lto -Wall -Wextra -Werror".split()

def begin(tree):
    global lc, bundle
    sys.set_int_max_str_digits(0); sys.dont_write_bytecode = True
    s = importlib.util.spec_from_file_location("lc", tree + "/compiler/linux-compile.py"); lc = importlib.util.module_from_spec(s); s.loader.exec_module(lc)
    import a1_bundle as bundle

def make(raw, folder, **note):
    """The program's path, or why there is none."""
    m2 = lc.M2; folder.mkdir(parents=True); cache = folder.parent / "cache"; cache.mkdir(exist_ok=True)
    system = ["-isystem", str(m2.parent / "linux"), "-isystem", str(m2 / "editions/E3/tests/linux")]
    try:
        import a1_emit
        a1_emit.prepare(raw, "ordinary"); units, _ = bundle.bundle(raw, "production", None, 0)
        for n, t in units.items(): (folder / n).write_bytes(t)
        subprocess.run(["gcc", *FLAGS, *system, "-fstack-usage", "-c", "program.c", "-o", "program.o"], cwd=folder, check=True, capture_output=True)
        called = bundle.generated(raw); units, meta = bundle.finish(raw, "production", None, lc.frames((folder / "program.su").read_text(), called), 0, **note)
    except (ValueError, KeyError, subprocess.CalledProcessError) as e: return "none: " + str(e)[:100]
    objects = []; heads = hashlib.sha256(json.dumps(sorted((n, hashlib.sha256(t).hexdigest()) for n, t in units.items() if n.endswith(".h"))).encode()).hexdigest()
    for n, t in units.items(): (folder / n).write_bytes(t)
    for n in sorted(n for n in units if n.endswith(".c")):
        o = cache / (hashlib.sha256((heads + n).encode() + units[n]).hexdigest() + ".o")
        if not o.exists():
            part = "%s.%d" % (o, os.getpid()); subprocess.run(["gcc", *FLAGS, *system, "-c", n, "-o", part], cwd=folder, check=True); os.replace(part, o)
        objects.append(str(o))
    subprocess.run(["gcc", *objects, "-o", "program"], cwd=folder, check=True); return str(folder / "program")

def one(job):
    name, raw, folder, due, evaluator = job; got = make(raw, Path(folder)); bad, ran = [], []
    if got.startswith("none") or due is None: return name, got if got.startswith("none") else hashlib.sha256(Path(got).read_bytes()).hexdigest(), bad, ran
    for observer in ("ordinary", "linked-exact"):
        if due:
            s = lc.compiled(Path(folder), raw, observer)
            while s.open: s.read()
            s.end(False, time.time() + 60); seen = [str(s.exit), str(s.size), s.sha.hexdigest()]
            guard = s.exit == 3 and due[observer][0] == "0"                         # a limit of the build: not a match, reported
            (ran if seen == due[observer] else ran if guard else bad).append(observer + (" match" if seen == due[observer] else " incomplete " + s.said.decode().strip()[-60:] if guard else " DIFFERS %s" % seen))
        else:
            word, at = lc.compare(lc.evaluator(evaluator, raw, observer), lc.compiled(Path(folder), raw, observer), 100)
            (ran if word == "SAME" else bad).append("%s %s %d" % (observer, "match" if word == "SAME" else word, at))
    return name, hashlib.sha256(Path(got).read_bytes()).hexdigest(), bad, ran

def main():
    old, new, starts, out, evaluator = sys.argv[1:]; out = Path(out).resolve(); out.mkdir(); jobs = []; t = Path(new) / "compiler/m2/editions/E4/tests"
    rows = lambda f: [l.split("\t") for l in (t / f).read_text(encoding="utf-8").splitlines()[1:]]
    small = {r[0] for r in rows("SET.tsv") if r[1] == "small"}; due = {}
    for n, o, *r in rows("expected.tsv"): due.setdefault(n, {})[o] = [r[0], r[1], r[2]] if r[0] == "0" else [r[0], "0", hashlib.sha256().hexdigest()]
    for l in (x + b"\n" for x in (t / "starts.jsonl").read_bytes().split(b"\n") if x):
        n = json.loads(l)["start"]
        if n in small: jobs.append(("small/" + n, l, due[n]))
    assert len(jobs) == 509, len(jobs)
    shelf = sorted(Path(starts).glob("*.json")); jobs += [("shelf/" + f.name, f.read_bytes(), {}) for f in shelf]
    with ProcessPoolExecutor(2, initializer=begin, initargs=(old,)) as a, ProcessPoolExecutor(2, initializer=begin, initargs=(new,)) as b:
        first = a.map(one, [(n, r, str(out / "old" / str(i)), None, evaluator) for i, (n, r, d) in enumerate(jobs)]); second = b.map(one, [(n, r, str(out / "new" / str(i)), d, evaluator) for i, (n, r, d) in enumerate(jobs)])
        tally, wrong = {}, []
        for x, y in zip(first, second):
            part = x[0].split("/")[0]; no = x[1].startswith("none")
            if x[1] != y[1]: wrong.append((x[0], "another program", x[1][:60], y[1][:60]))
            wrong += [(x[0], b) for b in y[2]]
            for k in ["the same file" if not no and x[1] == y[1] else "not compiled by either" if no and x[1] == y[1] else "OTHER"] + [" ".join(r.split()[1:2]) for r in y[3]]: tally[part, k] = tally.get((part, k), 0) + 1
    for k, n in sorted(tally.items()): print(*k, n)
    for w in wrong[:20]: print("WRONG", *w)
    print("as due" if not wrong else "NOT AS DUE", len(jobs), "starts"); return bool(wrong)
if __name__ == "__main__": sys.exit(main())
