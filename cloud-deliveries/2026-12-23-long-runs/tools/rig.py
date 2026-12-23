"""Build and run both sides on Linux. Environment: LOOM_REPO a copy of the repository, LOOM_WORK a scratch folder, LOOM_EVALUATOR the evaluator,
LOOM_CHECKS the folder `checks` of claude/cloud-2026-12-23-compiled-certificate (lab.py and its stand-ins for windows.h and io.h)."""
import hashlib, json, os, subprocess, sys, threading, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["LOOM_CHECKS"])
import lab                                                                                   # noqa: E402
from lab import a1_emit                                                                      # noqa: E402


def image(data, mode="production"):
    path, words = lab.build(data, lab.text(data, mode), mode)
    if path is None:
        raise RuntimeError(words)
    return path


class Taker(threading.Thread):
    """Takes a stream to its end and keeps its length, digest, lines, and the last bytes. `lines` calls f(line) for each line."""
    def __init__(self, pipe, f=None):
        super().__init__(daemon=True)
        self.pipe, self.f, self.n, self.lines, self.h, self.tail = pipe, f, 0, 0, hashlib.sha256(), b""

    def run(self):
        rest = b""
        while True:
            b = self.pipe.read(1 << 20)
            if not b:
                return
            self.n += len(b); self.lines += b.count(b"\n"); self.h.update(b)
            self.tail = (self.tail + b)[-65536:] if len(b) < 65536 else b[-65536:]
            if self.f:
                parts = (rest + b).split(b"\n")
                rest = parts.pop()
                for p in parts:
                    self.f(p)


def one():
    path = os.path.join(os.environ["LOOM_WORK"], "one")
    if not os.path.exists(path):
        subprocess.run(["gcc", "-O1", "-static", os.path.join(os.path.dirname(os.path.abspath(__file__)), "one.c"), "-o", path + ".%d" % os.getpid()], check=True)
        os.replace(path + ".%d" % os.getpid(), path)
    return path


def go(argv, data, env=None, fds=(), f=None):
    """dict: exit, seconds (wall), cpu, rss (KB, the kernel's high-water mark of this process), bytes, lines, sha256, tail, err"""
    t = time.monotonic()
    ur, uw = os.pipe()
    p = subprocess.Popen([one(), str(uw), *map(str, argv)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         env=env, pass_fds=(*fds, uw), bufsize=0)
    os.close(uw)
    out, err = Taker(p.stdout, f), Taker(p.stderr)
    out.start(); err.start()
    try:
        with p.stdin as s:
            v = memoryview(data)
            while v:
                v = v[s.write(v[:1 << 16]):]
    except BrokenPipeError:
        pass
    out.join(); err.join()
    p.wait()
    with os.fdopen(ur) as u:
        status, rss, user, system = map(int, u.read().split())
    code = os.waitstatus_to_exitcode(status)
    return dict(exit=code, seconds=round(time.monotonic() - t, 3), cpu=round((user + system) / 1e6, 3), rss=rss, bytes=out.n,
                lines=out.lines, sha256=out.h.hexdigest(), tail=out.tail, err=err.tail.decode(errors="replace").strip())


def evaluator(data, observer="ordinary", f=None, exe=None):
    return go([exe or os.environ["LOOM_EVALUATOR"], "x/x" if data[:1] != b"{" else key(data), observer, "program-stdin", str(len(data))], data, {}, f=f)


def key(data):
    d = json.loads(data)
    return d["batch"] + "/" + d["start"]


def compiled(path, data, observer="ordinary", f=None):
    offer = a1_emit.prepare(data, observer)[1]
    rr, rw = os.pipe(); lr, lw = os.pipe()
    try:
        env = dict(LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32)
        r = go([path], offer, env, (rw, lw), f=f)
        os.close(rw); os.close(lw); rw = None
        live = os.read(lr, 8192)
    finally:
        os.close(rr); os.close(lr)
        if rw is not None:
            os.close(rw); os.close(lw)
    r["live"] = json.loads(live) if live.endswith(b"}\n") else None
    return r


def answer(r):
    """The value or the stop in the last line."""
    try:
        d = json.loads(r["tail"].rstrip(b"\n").rsplit(b"\n", 1)[-1])
    except ValueError:
        return None
    return d.get("canonical_result") or d.get("result") or d.get("stop") or sorted(d)
