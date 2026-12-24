#!/usr/bin/env python3
"""Hold an evaluator, or a compiled program behind a launcher, against the set. Python 3.8 or newer, nothing else.

    python3 run.py --cmd "./my-evaluator --observer {observer}"  [--set small|large] [--only NAME,...] [--jobs N] [--seconds N] [--out FILE] [--show N] [--renamed]
    python3 run.py --check                                                      is the set whole? Nothing is run

The command gets the document on standard input, with one line feed at the end. In the command {observer} is replaced by ordinary or
linked-exact, {key} by BATCH/START, {bytes} by the length of the input, {file} by a file with the same bytes. It must write the record to
standard output and end with exit 0, or, for a document that the page refuses, write nothing there, end with exit 2 and say `refused:` at the beginning of a line on
standard error. README.md says it at length.

Before each run the script holds the folder against itself: a document that is missing, one too many, or changed is named, and nothing is run.

A run is one of
  match       the same bytes and the same exit
  different   the program came to an end of its own and says something else, or what it wrote before it broke off isn't the beginning of the record (E4-e)
  incomplete  it stopped at a limit, crashed, was too slow, was withheld, or ended with exit 2 without the line of a refusal. This is a failed run. It is never a match
What stands on standard error is shown. One thing there is judged: exit 2 is a refusal only if a line begins with one of the words of REFUSES (E4-e). The exit of this script is 0 only if every run is a match."""
import argparse, csv, hashlib, json, lzma, os, re, secrets, shlex, subprocess, sys, tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))

FILES = ("KEYS.tsv", "README.md", "SET.tsv", "expected.tsv", "records.jsonl.xz", "run.py", "run_test.py", "starts.jsonl")
REFUSES = re.compile(rb"(?m)^(?:refused|program|document|reader):")      # E4-e. Crashes, storage and wrong commands end with exit 2 too, some with words
def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def whole(folder):
    """what is wrong with the folder, as a list of sentences. Empty if it is whole"""
    sha = lambda b: hashlib.sha256(b).hexdigest(); bad = []; read = lambda n: open(os.path.join(folder, n), "rb").read()
    try:
        table = [l.split("\t") for l in read("SET.tsv").decode().splitlines()[1:]]; want = {r[0]: r[7] for r in table}; have = {}
        for i, line in enumerate(read("starts.jsonl").split(b"\n")[:-1], 1):
            try: n = json.loads(line)["start"]
            except (ValueError, KeyError, TypeError): bad.append(f"line {i} of starts.jsonl is no document"); continue
            if n in have: bad.append(f"{n} stands twice in starts.jsonl")
            have[n] = sha(line + b"\n")
        if len(want) != len(table): bad.append("a name stands twice in SET.tsv")
        lists = {"expected.tsv": [tuple(l.split("\t")[:2]) for l in read("expected.tsv").decode().splitlines()[1:]]}
        exp = {tuple(l.split("\t")[:2]): l.split("\t")[3:] for l in read("expected.tsv").decode().splitlines()[1:]}
        rec = {}
        for l in lzma.decompress(read("records.jsonl.xz")).decode().split("\n")[:-1]: n, o, t = json.loads(l); rec[n, o] = [str(len(t.encode())), sha(t.encode())]
        lists["records.jsonl.xz"] = list(rec); lists["KEYS.tsv"] = [(l.split("\t")[0], "") for l in read("KEYS.tsv").decode().splitlines()[1:]]
        for n in sorted(set(want) - set(have)): bad.append(f"{n} is missing in starts.jsonl")
        for n in sorted(set(have) - set(want)): bad.append(f"{n} is one too many: SET.tsv doesn't have it")
        for n in sorted(set(have) & set(want)):
            if have[n] != want[n]: bad.append(f"{n} is changed: not the bytes that SET.tsv names")
        for f, got in lists.items():
            due = [(n, o) for n in want for o in (("ordinary", "linked-exact") if f != "KEYS.tsv" else ("",))]
            for n in sorted({n for n, _ in set(due) ^ set(got)}): bad.append(f"{f} and SET.tsv differ at {n}")
            if len(got) != len(set(got)): bad.append(f"a row stands twice in {f}")
        for k in sorted(set(exp) & set(rec)):
            if exp[k] != rec[k]: bad.append(f"{k[0]}, {k[1]}: records.jsonl.xz has another record than expected.tsv names")
        sums = dict(reversed(l.split("  ", 1)) for l in read("SHA256SUMS").decode().splitlines())
        for f in sorted(set(FILES) ^ set(sums)): bad.append(f"SHA256SUMS and the list of files differ at {f}")
        for f in sorted(set(FILES) & set(sums)):
            if sha(read(f)) != sums[f]: bad.append(f"{f} isn't the file that SHA256SUMS names")
    except (OSError, ValueError, IndexError, lzma.LZMAError) as e: bad.append(f"{type(e).__name__}: {e}")
    return bad

def other_names(line, text, batch, start):
    """the same document and its record under another batch and start, for a program that would know the names of this set"""
    d = json.loads(line); d["batch"], d["start"] = batch, start; out = []
    for l in text.split("\n")[:-1]:
        o = json.loads(l); o["batch"], o["start"] = batch, start; out.append(dump(o) + "\n")
    return dump(d).encode() + b"\n", "".join(out)

def load(folder, which):
    docs = {}
    with open(os.path.join(folder, "starts.jsonl"), "rb") as f:
        for line in f.read().split(b"\n")[:-1]: docs[json.loads(line)["start"]] = line + b"\n"
    with open(os.path.join(folder, "SET.tsv"), encoding="utf-8", newline="") as f: rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    want = {}
    with open(os.path.join(folder, "expected.tsv"), encoding="utf-8") as f:
        next(f)
        for l in f:
            n, o, x, b, h = l.rstrip("\n").split("\t"); want[n, o] = (int(x), int(b), h)
    return docs, [r for r in rows if which == "large" or r["set"] == "small"], want

def judge(want, code, out, err):
    """want = (exit, bytes, sha256); code = the exit, None if there was none in time, negative for a signal; err = standard error"""
    if code is None: return "incomplete", "no end in time"
    if code < 0: return "incomplete", f"ended by signal {-code}"
    if code == 2 and not out and not REFUSES.search(err): return "incomplete", "exit 2, and no line on standard error begins with `refused:`: a program that refuses a document says so (E4-e)"
    if want[0] == 2:
        if code == 2 and not out: return "match", ""
        if code == 2: return "different", "the document is refused, but standard output isn't empty"
        if code == 0: return "different", "the document must be refused, and the program ran it"
        return "incomplete", f"exit {code} where exit 2 is due"
    if code == 0:
        if len(out) == want[1] and hashlib.sha256(out).hexdigest() == want[2]: return "match", ""
        return "different", "other bytes"
    if code == 2 and not out: return "different", "the program refuses a document that the page admits"
    return "incomplete", f"exit {code}" + (", which is no end of a run" if not out else " after some output")

def stopped(due, latest, cause):
    """the line that a program writes in place of the paid line `due`, if it stops there of its own accord. latest = the debit before it"""
    k = next(i for i, f in enumerate(due["fragments"]) if f["phase"] in ("FullHold", "Hold")); pair = due["fragments"][k]["pair"]; spent = [x - y for x, y in zip(due["committed_pair"], due["event_debit"])]; n = due["committed_prefix_before"]
    stop = dict({m: due[m] for m in ("definition", "occurrence", "site", "visit")}, after="hold", cause=cause, committed_pair=spent, committed_prefix=n, outstanding_at_stop=pair, phase="HostStop", scheduled_stage="after_full_hold")
    line = dict(due, attempted_debit=None, committed_pair=spent, committed_prefix_after=n, debit_attempted=False, event_debit=[0, 0], holds_consumed=[], holds_released=[pair], latest_debit=latest, phase="HostStop", settled=due["balances_before"],
                terminal=dict(stop=stop), fragments=due["fragments"][:k + 1] + [dict(phase="HostStop", after="hold", cause=cause, outstanding=pair), dict(phase="Release", pair=pair)])
    if "primitive" in due: line["primitive"] = dict.fromkeys(("position_check", "result_source", "route"), "unreached")
    return line

def own_stop(want, got):
    """the cause, if a compiled program tells in the record that it had no room for one more call or line (E4-e). The lines before are right, and after the stop come
    only the cuts of open analyses and a projection with the same cause. The line of the stop may be cut off, and what follows it may be missing"""
    a, b = want.split(b"\n"), got.split(b"\n")
    try:
        i = next(i for i, x in enumerate(b) if x != a[i]); due = json.loads(a[i]); before = [json.loads(x) for x in a[:i]]; latest = next((x["latest_debit"] for x in reversed(before) if x["kind"] == "private-event"), [0, 0]); opened = []
        for x in before:
            if x.get("transition") == "analysis-enter": opened.append(x)
            elif x.get("transition") == "analysis-select": opened.pop()
        for cause in ("stack guard", "memory guard") if due["event"] == "call" else ("memory guard",):
            stop = stopped(due, latest, cause); at = stop["terminal"]["stop"]
            after = [dict(x, transition="analysis-subject-cut", available=stop["settled"], committed_prefix=stop["committed_prefix_after"], stop=at) for x in reversed(opened)]
            shown = dict(later_readable_state={}, public_actions=[], stop=dict(cause=cause)); chosen = next((x for x in before if x["kind"] == "private-event" and [x["definition"], x["occurrence"], x["visit"]] == due["start_context"]["selection"]), None)
            if due["observer"] == "linked-exact": shown.update(available=(chosen or stop)["settled"], selected_debit=chosen["event_debit"] if chosen else [0, 0])
            after.append(dict({k: due[k] for k in ("batch", "observer", "start")}, kind="public-projection", private_projection_accesses=[], projection=shown))
            if "".join(dump(x) + "\n" for x in [stop, *after]).encode().startswith(b"\n".join(b[i:])): return f"{cause} at {stop['site']}, visit {stop['visit']}" + (", cut off" if len(b) == i + 1 else "")
    except (StopIteration, ValueError, KeyError, IndexError, TypeError, AttributeError, RecursionError): pass
    return None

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
    p = argparse.ArgumentParser(); p.add_argument("--cmd"); p.add_argument("--check", action="store_true"); p.add_argument("--renamed", action="store_true"); p.add_argument("--set", choices=("small", "large"), default="small")
    p.add_argument("--only", default=""); p.add_argument("--jobs", type=int, default=2); p.add_argument("--seconds", type=float, default=30)
    p.add_argument("--out"); p.add_argument("--show", type=int, default=10); p.add_argument("--folder", default=HERE); a = p.parse_args(argv)
    if bool(a.cmd) == a.check: p.error("either --cmd or --check")
    bad = whole(a.folder)
    if bad: print("THE SET ISN'T WHOLE, nothing was run:"); print(*bad[:a.show], sep="\n"); print(f"... and {len(bad) - a.show} more" if len(bad) > a.show else "", end=""); return 1
    if a.check: print(f"whole: {len(load(a.folder, 'large')[0])} documents, {len(load(a.folder, 'small')[1])} in the small set"); return 0
    docs, rows, want = load(a.folder, a.set); only = set(filter(None, a.only.split(",")))
    if only:
        rows = [r for r in rows if r["name"] in only]
        if len(rows) != len(only): sys.exit("a name isn't in this set")
    if not rows: sys.exit("no document is selected")
    records = {}
    def stored():
        if not records:
            with lzma.open(os.path.join(a.folder, "records.jsonl.xz"), "rt", encoding="utf-8", newline="\n") as f:
                for l in f: n, o, t = json.loads(l); records[n, o] = t
        return records
    fresh = {}
    if a.renamed:      # names of this run alone; a document with white space of its own keeps its text
        batch = "R" + secrets.token_hex(4)
        for r in rows:
            n = r["name"]
            if docs[n] != dump(json.loads(docs[n])).encode() + b"\n": continue
            fresh[n] = new = "s" + secrets.token_hex(4)
            for o in ("ordinary", "linked-exact"):
                line, t = other_names(docs[n], stored()[n, o], batch, new); records[n, o] = t; want[n, o] = (want[n, o][0], len(t.encode()), hashlib.sha256(t.encode()).hexdigest())
            docs[n] = line
    jobs = [(r, o) for r in rows for o in ("ordinary", "linked-exact")]
    def one(job):
        r, o = job; data = docs[r["name"]]; name = None
        try:
            if "{file}" in a.cmd:
                fd, name = tempfile.mkstemp(suffix=".json"); os.write(fd, data); os.close(fd)
            sub = {"{observer}": o, "{key}": json.loads(data)["batch"] + "/" + json.loads(data)["start"], "{bytes}": str(len(data)), "{file}": name or ""}
            cmd = shlex.split(a.cmd)
            for k, v in sub.items(): cmd = [c.replace(k, v) for c in cmd]
            try: q = subprocess.run(cmd, input=data, capture_output=True, timeout=a.seconds); code, out, err = q.returncode, q.stdout, q.stderr
            except subprocess.TimeoutExpired as e: code, out, err = None, e.stdout or b"", e.stderr or b""
        finally:
            if name: os.unlink(name)
        return (r, o, *judge(want[r["name"], o], code, out, err), out, err.decode("utf-8", "replace").strip())
    with ThreadPoolExecutor(a.jobs) as ex: done = list(ex.map(one, jobs))
    for i, (r, o, v, why, out, err) in enumerate(done):      # E4-e: an incomplete run is no agreement, but what it wrote must be the beginning of the record
        if not (v == "incomplete" and out or why == "other bytes") or stored()[r["name"], o].encode().startswith(out): continue
        own = own_stop(stored()[r["name"], o].encode(), out) if want[r["name"], o][0] == 0 else None
        if own: done[i] = (r, o, "incomplete", f"the program's own stop, {own}", out, err)
        elif v == "incomplete":
            done[i] = (r, o, "different", f"{why}, and what it wrote isn't the beginning of the record: {explain(stored()[r['name'], o].encode(), out)}", out, err)
    count = Counter(d[2] for d in done); bad = [d for d in done if d[2] != "match"]
    lines = []
    for r, o, v, why, out, err in bad:
        more = explain(stored()[r["name"], o].encode(), out) if v == "different" and why == "other bytes" else ""
        lines.append(f"{v}\t{r['name']}\t{o}\t{why}{': ' + more if more else ''}\t{r['section']}. This document is here for {r['key']}: {r['fact']}" + (f"\tstandard error: {err[:200]}" if err else ""))
    for l in lines[:a.show]: print(l)
    if len(lines) > a.show: print(f"... and {len(lines) - a.show} more (--show, --out)")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f: f.write("".join(l + "\n" for l in lines))
    names = {d[0]["name"] for d in bad}
    print(f"{len(rows)} documents, {len(jobs)} runs: {count['match']} match, {count['different']} different, {count['incomplete']} incomplete. " + (f"{len(fresh)} documents under other names. " if a.renamed else "")
          + ("Every run is a match" if not bad else f"FAILED: {len(names)} documents don't match"))
    return 1 if bad else 0
if __name__ == "__main__": sys.exit(main())
