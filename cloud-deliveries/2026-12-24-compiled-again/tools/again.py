"""Build one start as a compiled program on Linux, and run it beside the evaluator. Written before opening 0606's scripts.
  python3 -B again.py build TREE START.json NEW_FOLDER [--opt=-O0]
  python3 -B again.py compare PROGRAM EVALUATOR START.json OBSERVER    both at once, streams compared block by block as they run
  python3 -B again.py one compiled|evaluator PROGRAM START.json OBSERVER count|file=PATH|null
TREE holds compiler/m2 and is not changed. Its emitter, bundle and C text are used as they are; replaced are the compiler
(this machine's gcc instead of the pinned one, and its digest is not asked for) and two header stand-ins of editions/E3/tests/linux."""
import hashlib, json, os, resource, secrets, subprocess, sys, threading, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.set_int_max_str_digits(0)
BLOCK = 1 << 16

def emitter(tree):
    m2 = Path(tree).resolve() / "compiler/m2"
    sys.path[:0] = [str(m2 / "development"), str(m2 / "machine")]
    return m2

def build(tree, start, folder, opt="-O0"):
    m2 = emitter(tree)
    import a1_bundle
    from c_forms import FLAGS
    folder = Path(folder); folder.mkdir(parents=True)
    raw = Path(start).read_bytes()
    begun = time.perf_counter()
    units, meta = a1_bundle.bundle(raw, "production", None, 0)
    emitted = time.perf_counter() - begun
    for name, text in units.items(): (folder / name).write_bytes(text)
    flags = [opt if f == "-O0" else f for f in FLAGS]
    command = ["gcc", *flags, "-isystem", str(m2 / "editions/E3/tests/linux"), *sorted(n for n in units if n.endswith(".c")), "-o", "program"]
    begun = time.perf_counter()
    made = subprocess.run(command, cwd=folder, capture_output=True, text=True)
    if made.returncode: raise SystemExit(made.stderr)
    row = dict(emit_s=round(emitted, 3), gcc_s=round(time.perf_counter() - begun, 3), command=" ".join(command), units=len(units), flags=meta["flags"],
               program_sha256=hashlib.sha256((folder / "program").read_bytes()).hexdigest(), sources=meta["sources"])
    (folder / "build.json").write_text(json.dumps(row, indent=1) + "\n")
    return row

class Child:
    """A started program. Its input is written by a thread, its standard error is read by another."""
    def __init__(self, kind, program, tree, start, observer, out=subprocess.PIPE):
        raw, self.live, fds, env = Path(start).read_bytes(), None, (), {}
        document = json.loads(raw)
        if kind == "compiled":
            emitter(tree)
            import a1_emit
            wire = a1_emit.prepare(raw, observer)[1]
            ready, w1 = os.pipe(); live, w2 = os.pipe()
            fds, env = (w1, w2), dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE=secrets.token_hex(16))
            command = [str(Path(program).resolve())]
        else:
            wire = raw
            command = [str(Path(program).resolve()), document["batch"] + "/" + document["start"], observer, "program-stdin", str(len(raw))]
        self.kind, self.begun = kind, time.perf_counter()
        self.p = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=out, stderr=subprocess.PIPE, env=env, pass_fds=fds)
        for fd in fds: os.close(fd)
        if fds: self.ready, self.live = os.fdopen(ready, "rb"), os.fdopen(live, "rb")
        self.err = b""
        def feed():
            try: self.p.stdin.write(wire); self.p.stdin.close()
            except BrokenPipeError: pass
        def listen(): self.err = self.p.stderr.read()
        self.threads = [threading.Thread(target=f, daemon=True) for f in (feed, listen)]
        for t in self.threads: t.start()
    def end(self):
        for t in self.threads: t.join()
        _, status, used = os.wait4(self.p.pid, 0)
        self.p.returncode = os.waitstatus_to_exitcode(status)
        row = dict(kind=self.kind, exit=self.p.returncode, wall_s=round(time.perf_counter() - self.begun, 4), cpu_s=round(used.ru_utime + used.ru_stime, 4), user_s=round(used.ru_utime, 4), peak_kb=used.ru_maxrss, stderr=self.err.decode("utf-8", "replace")[-300:])
        if self.live:
            assert self.ready.read() == b"R", "the program didn't say that it is ready"
            n = json.loads(self.live.read() or b"{}")
            row["closed"] = bool(n) and n["blocks_allocated"] == n["blocks_freed"] and n["owners_acquired"] == n["owners_released"] and n["evidence"] == "ok"
        return row

class Stream:
    def __init__(self): self.sha, self.size, self.lines, self.last = hashlib.sha256(), 0, 0, b""
    def take(self, b):
        self.sha.update(b); self.size += len(b); self.lines += b.count(b"\n"); self.last = (self.last + b)[-4000000:] if b.count(b"\n") < 2 else b[-4000000:]
    def row(self): return dict(bytes=self.size, lines=self.lines, sha256=self.sha.hexdigest(), last=ending(self.last))

def ending(tail):
    if not tail.endswith(b"\n"): return "BROKEN OFF"
    d = json.loads(tail[:-1].split(b"\n")[-1])
    return json.dumps(d.get("projection", d).get("result", d.get("projection", d)), ensure_ascii=False)[:20000]

def compare(program, tree, evaluator, start, observer):
    a, b = Child("evaluator", evaluator, tree, start, observer), Child("compiled", program, tree, start, observer)
    streams, different, at = (Stream(), Stream()), None, 0
    rest = [b"", b""]; open_ = [True, True]
    while any(open_) or any(rest):
        for i, c in enumerate((a, b)):
            if open_[i] and not rest[i]:
                got = os.read(c.p.stdout.fileno(), BLOCK)
                if got: streams[i].take(got); rest[i] = got
                else: open_[i] = False
        n = min(map(len, rest))
        if different is None and rest[0][:n] != rest[1][:n]:
            different = at + next(k for k in range(n) if rest[0][k] != rest[1][k])
        if not n:                                             # one has ended: whatever the other still has is a difference
            if any(rest): different = at if different is None else different; rest = [b"", b""]
            continue
        at += n; rest = [r[n:] for r in rest]
    ea, eb = a.end(), b.end()
    same = different is None and streams[0].sha.digest() == streams[1].sha.digest() and streams[0].size == streams[1].size
    ok = same and ea["exit"] == eb["exit"] == 0 and eb["closed"] and not ea["stderr"] and not eb["stderr"]
    return dict(verdict="SAME" if ok else "DIFFERENT", first_difference=different, evaluator=dict(ea, **streams[0].row()), compiled=dict(eb, **streams[1].row()))

def one(kind, program, tree, start, observer, sink):
    """count: a pipe whose reader only counts. file=PATH: the record goes to a file. null: to /dev/null."""
    if sink == "count":
        c, n = Child(kind, program, tree, start, observer), 0
        while got := os.read(c.p.stdout.fileno(), BLOCK): n += len(got)
        return dict(c.end(), bytes=n, sink=sink)
    path = "/dev/null" if sink == "null" else sink[5:]
    with open(path, "wb") as f: row = Child(kind, program, tree, start, observer, f).end()
    return dict(row, bytes=None if sink == "null" else os.path.getsize(path), sink=sink.split("=")[0])

if __name__ == "__main__":
    word, *rest = sys.argv[1:] or [""]
    tree = os.environ.get("LOOM_TREE", ".")
    if word == "build":
        opt = [x[6:] for x in rest if x.startswith("--opt=")]; rest = [x for x in rest if not x.startswith("--")]
        print(json.dumps({k: v for k, v in build(*rest, *opt).items() if k != "sources"}))
    elif word == "compare": print(json.dumps(compare(rest[0], tree, *rest[1:])))
    elif word == "one": print(json.dumps(one(rest[0], rest[1], tree, *rest[2:])))
    else: raise SystemExit(__doc__)
