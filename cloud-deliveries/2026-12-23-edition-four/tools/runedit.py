import sys
a=open(sys.argv[1],encoding="utf-8").read()
def r(x,y):
    global a
    assert a.count(x)==1,(a.count(x),x[:80]); a=a.replace(x,y)
r('[--set small|large] [--only NAME,...] [--jobs N] [--seconds N] [--out FILE] [--show N]\n','[--set small|large] [--only NAME,...] [--jobs N] [--seconds N] [--out FILE] [--show N] [--renamed]\n    python3 run.py --check                                                      is the set whole? Nothing is run\n')
r("README.md says it at length.\n","README.md says it at length.\n\nBefore each run the script holds the folder against itself: a document that is missing, one too many, or changed is named, and nothing is run.\n")
r("import argparse, csv, hashlib, json, lzma, os, shlex, subprocess, sys, tempfile","import argparse, csv, hashlib, json, lzma, os, secrets, shlex, subprocess, sys, tempfile")
r('''def load(folder, which):
    docs = {}
    with open(os.path.join(folder, "starts.jsonl"), "rb") as f:
        for line in f: docs[json.loads(line)["start"]] = line
''','''FILES = ("KEYS.tsv", "README.md", "SET.tsv", "expected.tsv", "records.jsonl.xz", "run.py", "run_test.py", "starts.jsonl")
def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def whole(folder):
    """what is wrong with the folder, as a list of sentences. Empty if it is whole"""
    sha = lambda b: hashlib.sha256(b).hexdigest(); bad = []; read = lambda n: open(os.path.join(folder, n), "rb").read()
    try:
        table = [l.split("\\t") for l in read("SET.tsv").decode().splitlines()[1:]]; want = {r[0]: r[7] for r in table}; have = {}
        for i, line in enumerate(read("starts.jsonl").splitlines(keepends=True) if False else read("starts.jsonl").split(b"\\n")[:-1], 1):
            try: n = json.loads(line)["start"]
            except (ValueError, KeyError, TypeError): bad.append(f"line {i} of starts.jsonl is no document"); continue
            if n in have: bad.append(f"{n} stands twice in starts.jsonl")
            have[n] = sha(line + b"\\n")
        if len(want) != len(table): bad.append("a name stands twice in SET.tsv")
        lists = {"expected.tsv": [tuple(l.split("\\t")[:2]) for l in read("expected.tsv").decode().splitlines()[1:]]}
        exp = {tuple(l.split("\\t")[:2]): l.split("\\t")[3:] for l in read("expected.tsv").decode().splitlines()[1:]}
        rec = {}
        for l in lzma.decompress(read("records.jsonl.xz")).decode().split("\\n")[:-1]: n, o, t = json.loads(l); rec[n, o] = [str(len(t.encode())), sha(t.encode())]
        lists["records.jsonl.xz"] = list(rec); lists["KEYS.tsv"] = [(l.split("\\t")[0], "") for l in read("KEYS.tsv").decode().splitlines()[1:]]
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
    for l in text.split("\\n")[:-1]:
        o = json.loads(l); o["batch"], o["start"] = batch, start; out.append(dump(o) + "\\n")
    return dump(d).encode() + b"\\n", "".join(out)

def load(folder, which):
    docs = {}
    with open(os.path.join(folder, "starts.jsonl"), "rb") as f:
        for line in f.read().split(b"\\n")[:-1]: docs[json.loads(line)["start"]] = line + b"\\n"
''')
r('read("starts.jsonl").splitlines(keepends=True) if False else ','')
r('p.add_argument("--cmd", required=True)','p.add_argument("--cmd"); p.add_argument("--check", action="store_true"); p.add_argument("--renamed", action="store_true")')
r('a = p.parse_args(argv)\n','''a = p.parse_args(argv)
    if bool(a.cmd) == a.check: p.error("either --cmd or --check")
    bad = whole(a.folder)
    if bad: print("THE SET ISN'T WHOLE, nothing was run:"); print(*bad[:a.show], sep="\\n"); print(f"... and {len(bad) - a.show} more" if len(bad) > a.show else "", end=""); return 1
    if a.check: print(f"whole: {len(load(a.folder, 'large')[0])} documents, {len(load(a.folder, 'small')[1])} in the small set"); return 0
''')
r('''    if not rows: sys.exit("no document is selected")
''','''    if not rows: sys.exit("no document is selected")
    records = {}
    def stored():
        if not records:
            with lzma.open(os.path.join(a.folder, "records.jsonl.xz"), "rt", encoding="utf-8", newline="\\n") as f:
                for l in f: n, o, t = json.loads(l); records[n, o] = t
        return records
    fresh = {}
    if a.renamed:      # names of this run alone; a document with white space of its own keeps its text
        batch = "R" + secrets.token_hex(4)
        for r in rows:
            n = r["name"]
            if docs[n] != dump(json.loads(docs[n])).encode() + b"\\n": continue
            fresh[n] = new = "s" + secrets.token_hex(4)
            for o in ("ordinary", "linked-exact"):
                line, t = other_names(docs[n], stored()[n, o], batch, new); records[n, o] = t; want[n, o] = (want[n, o][0], len(t.encode()), hashlib.sha256(t.encode()).hexdigest())
            docs[n] = line
''')
r('"{key}": json.loads(data)["batch"] + "/" + r["name"]','"{key}": json.loads(data)["batch"] + "/" + json.loads(data)["start"]')
r('''    count = Counter(d[2] for d in done); bad = [d for d in done if d[2] != "match"]; rec = {}
    if any(d[2] == "different" for d in bad):
        with lzma.open(os.path.join(a.folder, "records.jsonl.xz"), "rt", encoding="utf-8") as f:
            for l in f: n, o, t = json.loads(l); rec[n, o] = t.encode()
''','''    count = Counter(d[2] for d in done); bad = [d for d in done if d[2] != "match"]
''')
r('explain(rec[r["name"], o], out)','explain(stored()[r["name"], o].encode(), out)')
r('''key {r['key']}, {r['place']}: {r['sentence']}"''','''{r['section']}. This document is here for {r['key']}: {r['fact']}"''')
r('''incomplete. "
''','''incomplete. " + (f"{len(fresh)} documents under other names. " if a.renamed else "")
''')
open(sys.argv[2],"w",encoding="utf-8",newline="\n").write(a)
