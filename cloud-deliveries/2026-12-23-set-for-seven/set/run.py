#!/usr/bin/env python3
"""Hold an evaluator, or a compiled program behind a launcher, against the set. Python 3.8 or newer, nothing else.

    python3 run.py --cmd "./my-evaluator --observer {observer}"  [--set small|large] [--only NAME,...] [--jobs N] [--seconds N] [--out FILE] [--show N]

The command gets the document on standard input, with one line feed at the end. In the command {observer} is replaced by ordinary or
linked-exact, {key} by BATCH/START, {bytes} by the length of the input, {file} by a file with the same bytes. It must write the record to
standard output and end with exit 0, or, for a document that the page refuses, write nothing and end with exit 2. README.md says it at length.

A run is one of
  match       the same bytes and the same exit
  different   the program came to an end of its own and says something else
  incomplete  it stopped at a limit, crashed, was too slow, or was withheld. This is a failed run. It is never a match
What stands on standard error is shown and never judged. The exit of this script is 0 only if every run is a match."""
import argparse, csv, hashlib, json, lzma, os, shlex, subprocess, sys, tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))

def load(folder, which):
    docs = {}
    with open(os.path.join(folder, "starts.jsonl"), "rb") as f:
        for line in f: docs[json.loads(line)["start"]] = line
    with open(os.path.join(folder, "SET.tsv"), encoding="utf-8", newline="") as f: rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    want = {}
    with open(os.path.join(folder, "expected.tsv"), encoding="utf-8") as f:
        next(f)
        for l in f:
            n, o, x, b, h = l.rstrip("\n").split("\t"); want[n, o] = (int(x), int(b), h)
    return docs, [r for r in rows if which == "large" or r["set"] == "small"], want

def judge(want, code, out):
    """want = (exit, bytes, sha256); code = the exit, None if there was none in time, negative for a signal"""
    if code is None: return "incomplete", "no end in time"
    if code < 0: return "incomplete", f"ended by signal {-code}"
    if want[0] == 2:
        if code == 2 and not out: return "match", ""
        if code == 2: return "different", "the document is refused, but standard output isn't empty"
        if code == 0: return "different", "the document must be refused, and the program ran it"
        return "incomplete", f"exit {code} where exit 2 is due"
    if code == 0:
        if len(out) == want[1] and hashlib.sha256(out).hexdigest() == want[2]: return "match", ""
        return "different", "other bytes"
    if code == 2 and not out: return "different", "the program refuses a document that the page admits"
    return "incomplete", f"exit {code}" + (", which is no end of a run" if not out else " after a part of the record")

def where(a, b, path=""):
    """the first places at which two values differ, as paths"""
    if type(a) != type(b): return [f"{path}: expected {short(a)}, got {short(b)}"]
    if isinstance(a, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k not in b: out.append(f"{path}.{k}: missing")
            elif k not in a: out.append(f"{path}.{k}: superfluous")
            else: out += where(a[k], b[k], f"{path}.{k}")
        return out
    if isinstance(a, list):
        out = [q for i, (x, y) in enumerate(zip(a, b)) for q in where(x, y, f"{path}[{i}]")]
        return out + ([f"{path}: expected {len(a)} items, got {len(b)}"] if len(a) != len(b) else [])
    return [] if a == b else [f"{path}: expected {short(a)}, got {short(b)}"]
def short(v): s = json.dumps(v, ensure_ascii=False); return s if len(s) < 90 else s[:87] + "..."
def explain(want, got):
    a, b = want.split(b"\n"), got.split(b"\n")
    for i in range(max(len(a), len(b))):
        x, y = a[i] if i < len(a) else None, b[i] if i < len(b) else None
        if x == y: continue
        if not y: return f"line {i + 1} is missing" if x else "the last line feed is missing or doubled"
        if not x: return f"line {i + 1} is superfluous"
        try: p = where(json.loads(x), json.loads(y))
        except ValueError: return f"line {i + 1} is no JSON"
        return f"line {i + 1}: " + ("; ".join(p[:4]) if p else "the same members, written in another way (order, spaces, escapes)")
    return "no difference"

def main(argv=None):
    if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(); p.add_argument("--cmd", required=True); p.add_argument("--set", choices=("small", "large"), default="small")
    p.add_argument("--only", default=""); p.add_argument("--jobs", type=int, default=2); p.add_argument("--seconds", type=float, default=30)
    p.add_argument("--out"); p.add_argument("--show", type=int, default=10); p.add_argument("--folder", default=HERE); a = p.parse_args(argv)
    docs, rows, want = load(a.folder, a.set); only = set(filter(None, a.only.split(",")))
    if only:
        rows = [r for r in rows if r["name"] in only]
        if len(rows) != len(only): sys.exit("a name isn't in this set")
    if not rows: sys.exit("no document is selected")
    jobs = [(r, o) for r in rows for o in ("ordinary", "linked-exact")]
    def one(job):
        r, o = job; data = docs[r["name"]]; name = None
        try:
            if "{file}" in a.cmd:
                fd, name = tempfile.mkstemp(suffix=".json"); os.write(fd, data); os.close(fd)
            sub = {"{observer}": o, "{key}": json.loads(data)["batch"] + "/" + r["name"], "{bytes}": str(len(data)), "{file}": name or ""}
            cmd = shlex.split(a.cmd)
            for k, v in sub.items(): cmd = [c.replace(k, v) for c in cmd]
            try: q = subprocess.run(cmd, input=data, capture_output=True, timeout=a.seconds); code, out, err = q.returncode, q.stdout, q.stderr
            except subprocess.TimeoutExpired as e: code, out, err = None, e.stdout or b"", e.stderr or b""
        finally:
            if name: os.unlink(name)
        return (r, o, *judge(want[r["name"], o], code, out), out, err.decode("utf-8", "replace").strip())
    with ThreadPoolExecutor(a.jobs) as ex: done = list(ex.map(one, jobs))
    count = Counter(d[2] for d in done); bad = [d for d in done if d[2] != "match"]; rec = {}
    if any(d[2] == "different" for d in bad):
        with lzma.open(os.path.join(a.folder, "records.jsonl.xz"), "rt", encoding="utf-8") as f:
            for l in f: n, o, t = json.loads(l); rec[n, o] = t.encode()
    lines = []
    for r, o, v, why, out, err in bad:
        more = explain(rec[r["name"], o], out) if v == "different" and why == "other bytes" else ""
        lines.append(f"{v}\t{r['name']}\t{o}\t{why}{': ' + more if more else ''}\tkey {r['key']}, {r['place']}: {r['sentence']}" + (f"\tstandard error: {err[:200]}" if err else ""))
    for l in lines[:a.show]: print(l)
    if len(lines) > a.show: print(f"... and {len(lines) - a.show} more (--show, --out)")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f: f.write("".join(l + "\n" for l in lines))
    names = {d[0]["name"] for d in bad}
    print(f"{len(rows)} documents, {len(jobs)} runs: {count['match']} match, {count['different']} different, {count['incomplete']} incomplete. "
          + ("Every run is a match" if not bad else f"FAILED: {len(names)} documents don't match"))
    return 1 if bad else 0
if __name__ == "__main__": sys.exit(main())
