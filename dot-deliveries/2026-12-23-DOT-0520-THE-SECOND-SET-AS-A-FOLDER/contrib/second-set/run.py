#!/usr/bin/env python
"""Second-set exact-wire comparator. Python 3 standard library, no shell."""
import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
import threading
import time
from queue import Queue, Empty

HERE = pathlib.Path(__file__).resolve().parent
OBSERVER = {"ordinary", "linked-exact"}

def load():
    rows = []
    for path in sorted(HERE.glob("answers-*.jsonl")):
        rows.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines())
    if not rows or len({r["name"] for r in rows}) != len(rows):
        raise ValueError("missing or duplicate answer name")
    out = {}
    for r in rows:
        name = r["name"]
        if name != pathlib.PurePath(name).name or not name or "/" in name or "\\" in name:
            raise ValueError("unsafe answer name")
        path = HERE / "documents" / (name + ".json")
        parts = sorted(path.parent.glob(path.name + ".part-*"))
        if path.is_file() and parts:
            raise ValueError("both whole document and shards present")
        raw = path.read_bytes() if path.is_file() else b"".join(x.read_bytes() for x in parts)
        if not raw.endswith(b"\n") or hashlib.sha256(raw).hexdigest() != r["document_sha256"]:
            raise ValueError("document bytes differ: " + name)
        doc = json.loads(raw)
        if set(r["answers"]) != OBSERVER:
            raise ValueError("missing observer: " + name)
        out[name] = (r, doc["batch"] + "/" + doc["start"], raw[:-1])
    return out

def capture(argv, raw, timeout, max_bytes):
    """Bound the direct child; never buffer an entire stream or print its body."""
    start = time.monotonic()
    try:
        child = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, shell=False, bufsize=0)
    except OSError:
        return dict(exit=None, bytes=0, sha256=hashlib.sha256(b"").hexdigest(),
                    stderr_bytes=0, status="EXEC ERROR", seconds=0)
    q = Queue(maxsize=16)
    done = threading.Event()
    def send(kind, data):
        while not done.is_set():
            try: q.put((kind, data), timeout=.1); return
            except __import__("queue").Full: pass
    def drain(pipe, kind):
        try:
            while not done.is_set():
                data = pipe.read(65536)
                if not data: break
                send(kind, data)
        except OSError:
            send("read-error", b"")
        finally:
            pipe.close()
            send(kind + "-eof", b"")
    def feed():
        try:
            view = memoryview(raw)
            while view:
                n = child.stdin.write(view)
                if not n: break
                view = view[n:]
        except OSError: pass
        finally:
            child.stdin.close()
    threads = [threading.Thread(target=feed, daemon=True),
               threading.Thread(target=drain, args=(child.stdout,"stdout"), daemon=True),
               threading.Thread(target=drain, args=(child.stderr,"stderr"), daemon=True)]
    for t in threads: t.start()
    h, size, err, eof = hashlib.sha256(), 0, 0, set()
    status = "COMPLETE"
    try:
        while len(eof) < 2 or child.poll() is None:
            remaining = timeout - (time.monotonic() - start)
            if remaining <= 0:
                status = "NOT RUN time limit"; break
            try: kind, data = q.get(timeout=min(.1, remaining))
            except Empty: continue
            if kind == "stdout":
                h.update(data); size += len(data)
                if size > max_bytes:
                    status = "NOT RUN size limit"; break
            elif kind == "stderr":
                err += len(data)
                if err > max_bytes:
                    status = "NOT RUN size limit"; break
            elif kind == "read-error":
                status = "EXEC ERROR"; break
            else: eof.add(kind)
    finally:
        done.set()
        if child.poll() is None:
            child.kill()
        try: child.wait(timeout=2)
        except subprocess.TimeoutExpired: status = "EXEC ERROR"
        for t in threads: t.join(.1)
    return dict(exit=child.returncode, bytes=size, sha256=h.hexdigest(),
                stderr_bytes=err, status=status, seconds=round(time.monotonic()-start,3))

def compare(want, got):
    if got["status"] != "COMPLETE": return got["status"]
    return "MATCH" if (not got["stderr_bytes"] and all(want[k] == got[k] for k in
                            ("exit","bytes","sha256"))) else "DIFFERENT"

def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    try: boundary = args.index("--")
    except ValueError: boundary = len(args)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case", action="append", default=[])
    p.add_argument("--observer", choices=sorted(OBSERVER))
    p.add_argument("--timeout", type=float, help="Override seconds per child")
    p.add_argument("--max-bytes", type=int, help="Override output-size limit per stream")
    p.add_argument("--jsonl", action="store_true", help="Emit public digest summaries")
    opt = p.parse_args(args[:boundary])
    exe = args[boundary+1:]
    if not exe: p.error("supply evaluator command after --")
    if opt.timeout is not None and not (0 < opt.timeout <= 3600): p.error("invalid timeout")
    if opt.max_bytes is not None and opt.max_bytes <= 0: p.error("invalid max-bytes")
    try: rows = load()
    except (OSError, ValueError, KeyError) as exc:
        print("SET ERROR:", str(exc), file=sys.stderr); return 2
    if set(opt.case)-rows.keys(): p.error("unknown case(s): " + ",".join(sorted(set(opt.case)-rows.keys())))
    counts = {}; total = 0
    for name, (r, identifier, raw) in rows.items():
        if opt.case and name not in opt.case: continue
        for observer, want in r["answers"].items():
            if opt.observer and observer != opt.observer: continue
            deadline = opt.timeout if opt.timeout is not None else (60 if name.startswith("counter-") else 20)
            cap = opt.max_bytes if opt.max_bytes is not None else max(16*1024*1024,want["bytes"]+65536)
            got = capture([*exe, identifier, observer,"program-stdin",str(len(raw))], raw, deadline, cap)
            state = compare(want, got)
            counts[state] = counts.get(state,0)+1; total += 1
            if opt.jsonl:
                print(json.dumps(dict(name=name, observer=observer, verdict=state, expected_exit=want["exit"],
                                      expected_bytes=want["bytes"], expected_sha256=want["sha256"], **got)),flush=True)
            else: print(name,observer,state,flush=True)
    if opt.jsonl: print(json.dumps(dict(total=total, counts=counts)),flush=True)
    else: print(total,"purchases;",total-counts.get("MATCH",0),"not matching or not run",flush=True)
    return 0 if total and counts.get("MATCH",0)==total else 1

if __name__ == "__main__":
    sys.exit(main())
