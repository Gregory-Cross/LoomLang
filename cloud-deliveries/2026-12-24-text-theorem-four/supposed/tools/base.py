"""LOOM_TREE: the repository's tree. LOOM_WORK: a folder for the images. LOOM_TEXTS: lean/texts of the delivery cloud-2026-12-24-text-theorem.
Build an emitted text with a1_single.c in place of `root`, and run scripts of calls."""
import json, os, re, subprocess, sys, tempfile, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
TREE, WORK, TEXTS = (Path(os.environ.get(n, ".")).resolve() for n in ("LOOM_TREE", "LOOM_WORK", "LOOM_TEXTS"))
class Bench:
    def __init__(self, tree, folder, mode="production", runtime=None, compiler=os.environ.get("CC_NAME","gcc"), flags=(), last=None):
        m2 = Path(tree) / "compiler/m2"
        sys.dont_write_bytecode = True
        for p in (m2 / "development", m2 / "machine"):
            if str(p) not in sys.path: sys.path.insert(0, str(p))
        import a1_bundle, a1_emit, c_forms
        self.bundle, self.emit = a1_bundle, a1_emit
        self.flags = [compiler, *c_forms.FLAGS, "-isystem", str(m2 / "editions/E3/tests/linux"), *flags]
        self.folder, self.mode, self.edits = Path(folder), mode, runtime or []
        self.last = list(last or [])
        self.folder.mkdir(parents=True, exist_ok=True)
        self.count = 0
    def units(self, document, change=None):
        units, _ = self.bundle.bundle(raw(document), self.mode, None, 160 if self.mode == "development" else 0)
        for unit, old, new in self.edits:
            t = units[unit].decode()
            if t.count(old) != 1: raise SystemExit("found %d times: %r" % (t.count(old), old[:80]))
            units[unit] = t.replace(old, new).encode()
        if change: units["program.c"] = change(units["program.c"].decode()).encode()
        return units
    def image(self, document, change=None, single=True):
        units = self.units(document, change)
        if single:
            text = units["program.c"].decode()
            begin = text.index("static __attribute__((noinline)) m1_status root(run *r) {\n")
            end = re.compile(r"\n\}\n(?=static|m1_status a1_root)").search(text, begin).end()
            frame = max(map(int, re.findall(r"^cell frame\[(\d+)\]", text, re.M)))
            units["program.c"] = (text[:begin] + "#define FRAME %d\n#include \"a1_single.c\"\n" % frame + text[end:]).encode()
            units["a1_single.c"] = (HERE / "a1_single.c").read_bytes()
        headers = {n: b for n, b in units.items() if n.endswith(".h") or n == "a1_single.c"}
        parts = []
        for n in sorted(units):
            if not n.endswith(".c") or n == "a1_single.c": continue
            # an object is made once for all images and all processes: its name is the digest of all that it is made from
            key = hashlib.sha256(units[n] + b"".join(headers[h] for h in sorted(headers)) + n.encode() + " ".join(self.flags).encode()).hexdigest()[:20]
            at = WORK / "objects" / key
            if not (at / "unit.o").exists():
                with tempfile.TemporaryDirectory(dir=self.folder) as d:
                    for h, x in headers.items(): Path(d, h).write_bytes(x)
                    Path(d, n).write_bytes(units[n])
                    done = subprocess.run([*self.flags, "-c", n, "-o", "unit.o"], cwd=d, capture_output=True, text=True)
                    if done.returncode: raise SystemExit("%s: %s" % (n, done.stderr[-2500:]))
                    at.mkdir(parents=True, exist_ok=True); os.replace(Path(d, "unit.o"), at / "unit.o")
            parts.append(str(at / "unit.o"))
        self.count += 1
        program = self.folder / ("image%d" % self.count)
        wrap = ["-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc"] if single else []
        done = subprocess.run([self.flags[0], *parts, *wrap, *self.last, "-o", str(program)], capture_output=True, text=True)
        if done.returncode: raise SystemExit(done.stderr[-2500:])
        return program
    def run(self, program, document, script=None, observer="ordinary", subject=None):
        """exit, standard output, the message, the live record, the states"""
        wire = self.emit.prepare(raw(document), observer)[1]
        if subject: # the digest of the image covers the literals' values; one image takes others only under its own digest
            wire, n = re.subn(rb'"subject":"[0-9a-f]{64}"', b'"subject":"%s"' % subject.encode(), wire); assert n == 1
        with tempfile.TemporaryDirectory(dir=self.folder) as d:
            r1, w1 = os.pipe(); r2, w2 = os.pipe()
            env = dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE="0" * 32, ASAN_OPTIONS="detect_leaks=0")
            if script is not None:
                Path(d, "script").write_text("".join("%s %d\n" % c for c in script))
                env.update(LOOM_SINGLE=d + "/script", LOOM_STATES=d + "/states")
            p = subprocess.Popen([str(program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, pass_fds=(w1, w2))
            os.close(w1); os.close(w2)
            out, err = p.communicate(wire, timeout=30)
            os.read(r1, 2); live = b"".join(iter(lambda: os.read(r2, 65536), b"")); os.close(r1); os.close(r2)
            states = [json.loads(x) for x in Path(d, "states").read_text().splitlines()] if script is not None and Path(d, "states").exists() else []
        return p.returncode, out, err.decode(errors="replace"), json.loads(live or b"{}"), states
def raw(s): return (json.dumps(s, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
