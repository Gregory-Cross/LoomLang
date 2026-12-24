#!/usr/bin/env python
"""Run the second set for edition 3 against an evaluator and compare its records byte for byte. See README.md."""
import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
import threading
import time
from queue import Queue, Empty, Full

HERE = pathlib.Path(__file__).resolve().parent
OBSERVER = {"ordinary", "linked-exact"}

ANSWERS = "d3e2a4c4ae85139d326aac6fa8b057b1c4c4c9eab75b6c4f0ce1d684e3864d5f"  # SHA-256 of answers.jsonl, which holds that of each document

COUNT = 70  # so that a set that lost or gained a line is refused, even if somebody renews the digest above

def document(name):
    """The stored bytes. One document is too long to store: it is get-257-256 with 65,280 more fields."""
    if name != "get-65537-65536": return (HERE / "documents" / (name + ".json")).read_bytes()
    raw = document("get-257-256")
    for old, new in ((b'["v",', b"[" + b'"v",' * 65281), (b'"i":256', b'"i":65536'), (b"counter-index-257", b"counter-index-65537")):
        if raw.count(old) != 1: raise ValueError("document bytes differ: get-257-256")
        raw = raw.replace(old, new)
    return raw

def load():
    data = (HERE / "answers.jsonl").read_bytes()
    if hashlib.sha256(data).hexdigest() != ANSWERS: raise ValueError("answers.jsonl was changed")
    out = {}; lines = data.decode("utf-8").splitlines()
    if len(lines) != COUNT: raise ValueError(f"{len(lines)} programs in place of {COUNT}")
    for line in lines:
        r = json.loads(line); raw = document(r["name"])
        if hashlib.sha256(raw).hexdigest() != r["document_sha256"]:
            raise ValueError("document bytes differ: " + r["name"])
        doc = json.loads(raw)
        if r["name"] in out: raise ValueError("stands twice: " + r["name"])
        out[r["name"]] = (r, doc["batch"] + "/" + doc["start"], raw[:-1])
    return out

def capture(argv, raw, timeout, max_bytes, keep=None):
    """Bound the direct child; never print its output, and hold it only in `keep`, if that is given."""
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
            except Full: pass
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
                if keep is not None: keep += data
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
    counts = {}; total = 0; whole = len(rows) * len(OBSERVER)
    for name, (r, identifier, raw) in rows.items():
        if opt.case and name not in opt.case: continue
        for observer in sorted(OBSERVER):
            want = r[observer]
            if opt.observer and observer != opt.observer: continue
            deadline = opt.timeout if opt.timeout is not None else (60 if name.startswith("loop-") else 20)
            cap = opt.max_bytes if opt.max_bytes is not None else max(16*1024*1024,want["bytes"]+65536)
            got = capture([*exe, identifier, observer,"program-stdin",str(len(raw))], raw, deadline, cap)
            state = compare(want, got)
            counts[state] = counts.get(state,0)+1; total += 1
            if opt.jsonl:
                print(json.dumps(dict(name=name, observer=observer, verdict=state, expected_exit=want["exit"],
                                      expected_bytes=want["bytes"], expected_sha256=want["sha256"], **got)),flush=True)
            else: print(name,observer,state,flush=True)
    if counts.get("MATCH", 0) != total: code, word = 1, "FAILED"
    elif total != whole: code, word = 3, "NOT THE WHOLE SET"
    else: code, word = 0, "PASS"
    if opt.jsonl: print(json.dumps(dict(verdict=word, whole=whole, total=total, counts=counts)),flush=True)
    else: print(f"{word}: {counts.get('MATCH', 0)} of {total} runs match, {whole} in the set",flush=True)
    return code

if __name__ == "__main__":
    sys.exit(main())
