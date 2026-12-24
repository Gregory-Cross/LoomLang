"""Compile a start on Linux and compare its record with the evaluator's as both run. No record is kept.
  python3 -B pair.py build   TREE START.json NEW_FOLDER [64]      with "64": one step, the fixed limit of 64 open calls
  python3 -B pair.py compare TREE FOLDER EVALUATOR START.json [ordinary|linked-exact] [SECONDS]
  python3 -B pair.py alone   TREE FOLDER|EVALUATOR START.json     one side, its record only counted and digested
TREE is the base with the eight patches. SAME needs: both exits 0, no text on standard error, both records end in a line of the
kind public-projection, equal lengths, equal bytes, more than none."""
import hashlib, json, os, re, resource, subprocess, sys, tempfile, time
from pathlib import Path
FLAGS = "-std=c11 -O0 -fno-inline -fno-lto -Wall -Wextra -Werror".split()
BLOCK = 1 << 20
def machine(tree):
    m2 = Path(tree).resolve() / "compiler/m2"; sys.path.insert(0, str(m2 / "machine")); return m2
def build(tree, start, folder, fixed=False):
    m2 = machine(tree); import a1_bundle
    raw = Path(start).read_bytes(); folder = Path(folder); folder.mkdir(parents=True); shim = str(m2 / "editions/E3/tests/linux")
    def gcc(units, *more):
        for n, b in units.items(): (folder / n).write_bytes(b)
        subprocess.run(["gcc", *FLAGS, "-isystem", shim, *more], cwd=folder, check=True)
    begun = time.time(); units, meta = a1_bundle.bundle(raw, "production", None, 0)
    if not fixed:
        gcc(units, "-fstack-usage", "-c", "program.c", "-o", "program.o")
        use = {m[1]: int(m[2]) for m in re.finditer(r"(?m)^\S+:(\w+)\t(\d+)\tstatic", (folder / "program.su").read_text())}
        units, meta = a1_bundle.finish(raw, "production", None, {f: use[f] for f in a1_bundle.generated(raw)}, 0)
    gcc(units, *sorted(n for n in units if n.endswith(".c")), "-o", "program")
    return dict(open_calls=meta["stack"]["D"] if "stack" in meta else a1_bundle.DEPTH, seconds=round(time.time() - begun, 2),
                program=hashlib.sha256((folder / "program").read_bytes()).hexdigest(), program_c=hashlib.sha256(units["program.c"]).hexdigest())
class Side:
    def __init__(self, tree, program, start, observer):
        raw = Path(start).read_bytes(); d = json.loads(raw); program = Path(program).resolve(); fds, env = (), {}
        if program.is_dir():
            machine(tree); import a1_emit
            raw = a1_emit.prepare(raw, observer)[1]; self.ready, w = os.pipe(); fds = (w,); env = {"LOOM_M1_READY": str(w)}
            command = [str(program / "program")]
        else: command = [str(program), d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(raw))]
        self.err = tempfile.TemporaryFile(); given = tempfile.TemporaryFile(); given.write(raw); given.seek(0)
        self.begun = time.time(); self.p = subprocess.Popen(command, stdin=given, stdout=subprocess.PIPE, stderr=self.err, env=env, pass_fds=fds)
        for f in fds: os.close(f)
        self.fd = self.p.stdout.fileno()
        import fcntl; fcntl.fcntl(self.fd, 1031, BLOCK)   # F_SETPIPE_SZ
        self.sha, self.size, self.lines, self.tail, self.held, self.open = hashlib.sha256(), 0, 0, b"", b"", True
    def read(self):
        b = os.read(self.fd, BLOCK)
        if b: self.sha.update(b); self.size += len(b); self.lines += b.count(b"\n"); self.tail = (self.tail + b)[-(1 << 16):]; self.held = b
        else: self.open = False
    def end(self, kill=False):
        if kill: self.p.kill()
        self.p.stdout.close(); _, status, use = os.wait4(self.p.pid, 0); self.p.returncode = os.waitstatus_to_exitcode(status); self.err.seek(0)
        try: last = json.loads(self.tail[:-1].split(b"\n")[-1]) if self.tail.endswith(b"\n") else {}
        except ValueError: last = {}
        return dict(exit=self.p.returncode, bytes=self.size, lines=self.lines, sha256=self.sha.hexdigest(), end=last.get("projection") if last.get("kind") == "public-projection" else None,
                    said=self.err.read(300).decode(errors="replace"), paid=[int(x) for x in (re.findall(rb'"committed_pair":\[(\d+),(\d+)\]', self.tail) or [(0, 0)])[-1]], wall_s=round(time.time() - self.begun, 2), cpu_s=round(use.ru_utime + use.ru_stime, 2), peak_kb=use.ru_maxrss)
def judge(a, b, at, different, capped):
    if different is not None: return "DIFFERENT"
    if capped: return "CUT OFF"
    whole = all(x["exit"] == 0 and not x["said"] and x["end"] for x in (a, b))
    return "SAME" if whole and at == a["bytes"] == b["bytes"] > 0 else "NOT WHOLE"
def compare(tree, folder, evaluator, start, observer="ordinary", seconds=3000):
    a, b = Side(tree, evaluator, start, observer), Side(tree, folder, start, observer); at, different, capped, limit = 0, None, False, time.time() + float(seconds)
    while different is None and not capped:
        for s in (a, b):
            if s.open and not s.held: s.read()
        n = min(len(a.held), len(b.held))
        if not n:
            if a.held or b.held: different = at      # one ended early
            elif not (a.open or b.open): break
            continue
        if a.held[:n] != b.held[:n]: different = at + next(i for i in range(n) if a.held[i] != b.held[i])
        at += n; a.held, b.held = a.held[n:], b.held[n:]; capped = time.time() > limit
    stop = capped or different is not None; ea, eb = a.end(stop), b.end(stop)
    return dict(verdict=judge(ea, eb, at, different, capped), compared=at, first_difference=different, observer=observer, evaluator=ea, compiled=eb)
def alone(tree, program, start):
    s = Side(tree, program, start, "ordinary")
    while s.open: s.read()
    return s.end()
if __name__ == "__main__":
    word, *r = sys.argv[1:] or [""]
    if word == "build": print(json.dumps(build(*r[:3], fixed="64" in r[3:])))
    elif word == "compare": print(json.dumps(compare(*r), ensure_ascii=False))
    elif word == "alone": print(json.dumps(alone(*r), ensure_ascii=False))
    else: raise SystemExit(__doc__)
