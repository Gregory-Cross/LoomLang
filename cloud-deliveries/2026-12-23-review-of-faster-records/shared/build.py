"""Compiled programs on Linux with any writer of records. The emitter, the bundle and the C texts of the repository are used as they are; only the
compiler, two header stand-ins (include/) and the way of starting a child differ (as in the review of stops and refusals, whose ref.py, headers and
build_reference.sh are copied here). `Shop(folder)` builds: one object for equal unit and headers, so many writers share all other units."""
import hashlib, json, os, secrets, subprocess, sys, threading
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]; M2 = REPO / "compiler/m2"
sys.path[:0] = [str(M2 / "machine"), str(M2), str(HERE)]
sys.dont_write_bytecode = True
import a1_bundle, a1_emit, ref
FLAGS = ("-std=c11", "-O0", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror")  # c_forms.FLAGS
WRITER = "compiler/m2/runtime/a1_records.c"; BASE = (REPO / WRITER).read_text(encoding="utf-8")
OBSERVERS = ("ordinary", "linked-exact")
def patched(patch, text=BASE):
    """The writer's text after a patch."""
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "w.c"; f.write_text(text, encoding="utf-8")
        subprocess.run(["patch", "-s", "-F0", str(f), str(patch)], check=True, stdout=subprocess.DEVNULL); return f.read_text(encoding="utf-8")
def arms():
    p = HERE.parent / "patches"
    return {"base": BASE, **{n: patched(p / (n + ".patch")) for n in ("clean", "macro", "clean-macro", "runs", "runs-macro") if (p / (n + ".patch")).is_file()}}
def raw(d): return d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
def child(program, wire, timeout=60):
    """exit, stdout bytes, stderr text, live record without its challenge"""
    r1, w1 = os.pipe(); r2, w2 = os.pipe()
    env = dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE=secrets.token_hex(16))
    with subprocess.Popen([str(program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, pass_fds=(w1, w2)) as p:
        os.close(w1); os.close(w2)
        try: out, err = p.communicate(wire, timeout=timeout)
        except BaseException: p.kill(); raise
        with os.fdopen(r1, "rb") as f: f.read()
        with os.fdopen(r2, "rb") as f: live = json.loads(f.read() or b"{}")
    live.pop("challenge", None); return p.returncode, out, err.decode("utf-8", "replace"), live
class Shop:
    def __init__(self, out, gcc="gcc", flags=FLAGS, include=HERE / "include"):
        self.out, self.gcc, self.flags, self.inc = Path(out), gcc, tuple(flags), ("-isystem", str(include)) if include else ()
        self.lock, self.done = threading.Lock(), {}; (self.out / "o").mkdir(parents=True, exist_ok=True)
    def object(self, units, name, extra=()):
        heads = {h: units[h] for h in units if h.endswith(".h")}
        key = hashlib.sha256(units[name] + b"".join(heads[h] for h in sorted(heads)) + repr((self.gcc, self.flags, extra)).encode()).hexdigest()[:24]
        with self.lock: mine = key not in self.done; e = self.done.setdefault(key, threading.Event())
        f = self.out / "o" / key
        if mine:
            f.mkdir(); [(f / n).write_bytes(b) for n, b in {name: units[name], **heads}.items()]
            m = subprocess.run([self.gcc, *self.flags, *self.inc, *extra, "-c", name, "-o", "unit.o"], cwd=f, capture_output=True, text=True); e.bad = m.stderr if m.returncode else ""; e.set()
        e.wait()
        if e.bad: raise SystemExit("%s: %s" % (name, e.bad[-1500:]))
        return f / "unit.o"
    def units(self, document, writer=None, mode="production", edits=()):
        u, _ = a1_bundle.bundle(raw(document), mode, None, 160 if mode == "development" else 0)
        if writer is not None:
            t = u["m1_records.c"].decode(); assert t.endswith(BASE); u["m1_records.c"] = (t[:len(t) - len(BASE)] + writer).encode()
        for n, a, b in edits:
            t = u[n].decode(); assert t.count(a) == 1, (n, t.count(a), a[:90]); u[n] = t.replace(a, b).encode()
        return u
    def link(self, units, name):
        p = self.out / name; m = subprocess.run([self.gcc, *[str(self.object(units, n)) for n in sorted(units) if n.endswith(".c")], *[f for f in self.flags if "sanitize" in f], "-o", str(p)], capture_output=True, text=True)
        if m.returncode: raise SystemExit(m.stderr[-1500:])
        return p
def wire(d, observer): return a1_emit.prepare(raw(d), observer)[1]
def ending(out):
    """The kind of ending that the last record tells."""
    r = json.loads(out.splitlines()[-1]) if out else {}; p = r.get("projection")
    if r.get("kind") == "check-reader": return "reader " + r["answer"]["kind"]
    if p is None: x = r.get("report", {}); return "refusal before entry: " + str(x.get("cause", x.get("detail")))
    if "stop" in p: return "stop: " + ("axis " + p["stop"]["axis"] if "axis" in p["stop"] else "stack guard" if p["stop"].get("cause") == "stack guard" else "schedule")
    return "return"
