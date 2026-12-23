"""Compile an E3 start with the repository's emitter and gcc on Linux, run it, compare the whole stream with the evaluator.

usage: python3 -B compiled.py REPOSITORY EVALUATOR SHIM_FOLDER NEW_FOLDER FILE...    (a file holds one start or a list)
Importable: Compiler(repo, shim, out).build(document, mode, edits) -> program; run(program, wire) -> (exit, stdout, stderr, live).
The repository runs its images on Windows only. SHIM_FOLDER has windows.h and io.h, a few inline functions over POSIX calls;
no text of the runtime or of the generated program changes. edits: (unit, old, new), each must occur once, for planted faults."""
import hashlib, json, os, pathlib, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
FLAGS = ["-std=gnu11", "-O0", "-fno-inline", "-w"]
raw = lambda d: d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()

class Compiler:
    def __init__(self, repo, shim, out):
        m2 = pathlib.Path(repo).resolve() / "compiler/m2"
        sys.path[:0] = [str(m2 / "machine"), str(m2 / "development"), str(m2)]
        import a1_bundle, a1_emit
        self.b, self.e, self.shim, self.out = a1_bundle, a1_emit, pathlib.Path(shim).resolve(), pathlib.Path(out).resolve()
        (self.out / "objects").mkdir(parents=True, exist_ok=True); self.lock, self.objects = threading.Lock(), {}
    def unit(self, units, name):
        """One object for equal unit and headers."""
        heads = b"".join(units[h] for h in sorted(units) if h.endswith(".h"))
        key = hashlib.sha256(name.encode() + units[name] + heads).hexdigest()[:20]
        with self.lock:
            mine = key not in self.objects; event = self.objects.setdefault(key, threading.Event())
        folder = self.out / "objects" / key
        if mine:
            folder.mkdir(exist_ok=True)
            for n, b in units.items():
                if n == name or n.endswith(".h"): (folder / n).write_bytes(b)
            r = subprocess.run(["gcc", *FLAGS, "-I", str(self.shim), "-c", name, "-o", "unit.o"], cwd=folder, capture_output=True, text=True)
            event.failed = r.stderr if r.returncode else ""; event.set()
        event.wait()
        if event.failed: raise RuntimeError(event.failed[-1500:])
        return str(folder / "unit.o")
    def build(self, document, mode="production", edits=()):
        units, _ = self.b.bundle(raw(document), mode, None, 160 if mode == "development" else 0)
        for unit, old, new in edits:
            t = units[unit].decode()
            if t.count(old) != 1: raise RuntimeError("found %d times: %r" % (t.count(old), old))
            units[unit] = t.replace(old, new).encode()
        program = self.out / (hashlib.sha256(raw(document) + mode.encode() + repr(edits).encode()).hexdigest()[:20] + ".image")
        r = subprocess.run(["gcc", *[self.unit(units, n) for n in sorted(units) if n.endswith(".c")], "-o", str(program)], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stderr[-1500:])
        return program
    def wire(self, document, observer): return self.e.prepare(raw(document), observer)[1]

def run(program, wire):
    ready, w = os.pipe(); live, lw = os.pipe()
    env = dict(LOOM_M1_READY=str(w), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32)
    p = subprocess.Popen([str(program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, pass_fds=(w, lw))
    os.close(w); os.close(lw)
    try: out, err = p.communicate(wire, timeout=60)
    finally: p.kill()
    with os.fdopen(live, "rb") as f: line = f.read()
    os.close(ready)
    return p.returncode, out, err.decode("utf-8", "replace"), json.loads(line) if line.strip() else {}

def reference(exe, document, observer):
    d = json.loads(raw(document)); data = raw(document)
    r = subprocess.run([str(exe), d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=60)
    return r.returncode, r.stdout, r.stderr.decode("utf-8", "replace")

if __name__ == "__main__":
    c, exe = Compiler(sys.argv[1], sys.argv[3], sys.argv[4]), sys.argv[2]
    jobs = [(f, d) for f in sys.argv[5:] for x in [json.load(open(f, encoding="utf-8"))] for d in (x if isinstance(x, list) else [x])]
    def one(job):
        f, d = job
        try: program = c.build(d)
        except Exception as e: return f, "NOT COMPILED: " + str(e)[:160]
        res = []
        for o in ("ordinary", "linked-exact"):
            a, b = run(program, c.wire(d, o)), reference(exe, d, o)
            res.append("same" if a[1] == b[1] and a[0] == b[0] else "DIFFER exit %s/%s bytes %d/%d %s" % (a[0], b[0], len(a[1]), len(b[1]), a[2][:120]))
        program.unlink(); return f, " | ".join(res)
    n = {}
    with ThreadPoolExecutor(4) as pool:
        for f, s in pool.map(one, jobs):
            n[s.split(":")[0].split(" exit")[0]] = n.get(s.split(":")[0].split(" exit")[0], 0) + 1
            if s != "same | same": print(pathlib.Path(f).name, s)
    print(n)
