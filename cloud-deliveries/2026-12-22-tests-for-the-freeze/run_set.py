"""Runs the whole set against an evaluator or against compiled programs and says for each failure which sentence of EDITION.md is broken.

  python3 -B run_set.py evaluator PROGRAM [today|frozen] [all] [NAME...]
  python3 -B run_set.py compiled REPOSITORY [today|frozen] [all] [NAME...]

PROGRAM has the command line of reference/ocaml (KEY OBSERVER program-stdin COUNT, the document on standard input). REPOSITORY is a tree with
compiler/m2; its programs are built here with gcc, in a temporary folder. `today` (the default) expects the records with today's names; `frozen` those
under the decided rule: the k-th value formed is value k, no member `interned`, and the labels K0 and H0 only.
`all` adds the documents of more/. Names run only these documents.
Exact are: exit, and every byte of the records or of the report; for a refused document that it is refused without a record (exit 2), and the number
of grounds where one is given. Messages are not compared. A compiled program waits where it has no rules yet; that is said and is no failure.
The broken sentence is read from faults/SIGNS.jsonl: which documents failed, and where, under each planted fault. Without a like fault it is read from the
sentences that the failing documents are for, and up to three are named. Exit 0: all as expected. Exit 1: something differs."""
import concurrent.futures as cf, gzip, hashlib, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tools"))
import observe
SENTENCES = dict(l.rstrip("\n").split("\t", 1) for l in open(HERE / "rules/sentences.tsv", encoding="utf-8"))
def shape(code, out, err):
    m = re.search(r"has (\d+) pre-entry faults", err)
    return dict(exit=code, sha256=hashlib.sha256(out).hexdigest() if code == 0 else None, grounds=int(m[1]) if code and m else None)
def first(want, out, err, code):
    """The first place where the records differ, in words."""
    if code: return "refused (exit %d): %s" % (code, err[:160])
    if want is None: return "accepted, though it must be refused"
    a, b = want.split("\n"), out.decode("utf-8", "replace").split("\n")
    for i, (x, y) in enumerate(zip(a, b), 1):
        if x != y:
            try: x, y = json.loads(x), json.loads(y)
            except ValueError: return "line %d is not JSON" % i
            def go(p, q, way):
                if type(p) is type(q) is dict:
                    for k in sorted(p.keys() | q.keys()):
                        if k not in p: return "%s/%s is not expected" % (way, k)
                        if k not in q: return "%s/%s is missing" % (way, k)
                        if p[k] != q[k]: return go(p[k], q[k], way + "/" + k)
                if type(p) is type(q) is list and len(p) == len(q):
                    for n, (r, s) in enumerate(zip(p, q)):
                        if r != s: return go(r, s, "%s/%d" % (way, n))
                return "%s: expected %s, found %s" % (way, json.dumps(p, ensure_ascii=False)[:90], json.dumps(q, ensure_ascii=False)[:90])
            return "line %d (%s at %s): %s" % (i, x.get("event", x.get("transition", x["kind"])), x.get("site", "-"), go(x, y, "") or "the order or the writing of the members")
    return "%d lines expected, %d found" % (len(a), len(b)) if len(a) != len(b) else "only the last line end"
def place(why):
    """The kind of a difference without its numbers: the event or line, and the member that differs."""
    if why.startswith("refused"): return "refused"
    why = re.sub(r"^line \d+ \((\S+) at [^)]*\): ", r"\1 ", why); m = re.match(r"(\S+ \S*?)( is |: |$)", why)
    return re.sub(r"\d+", "#", m[0] if m and "/" in why else why)
def similar(failed, signs, but=None):
    """The planted fault whose failures look most like these. failed: {document: place}. Returns (likeness, row)."""
    best = (0, None)
    for f in signs:
        if f["id"] == but: continue
        seen = f["seen"]; both = failed.keys() & seen.keys()
        if both:
            s = (sum(1 if failed[n] == seen[n] else .4 for n in both)) / len(failed.keys() | seen.keys())
            if s > best[0]: best = (s, f)
    return best
def blame(failed, signs, asks, all_asks, but=None):
    """The sentences most likely broken, the best first, and the planted fault that failed in the same way, if there is one."""
    s, f = similar(failed, signs, but)
    if f and s >= .9: return f["breaks"][:1], f
    docs, lost = {}, set(failed)
    for n, a in all_asks.items():
        for x in a: docs.setdefault(x, set()).add(n)
    return sorted({x for n in failed for x in asks[n]}, key=lambda x: (-len(docs[x] & lost) / len(docs[x] | lost), min(asks[n].index(x) for n in docs[x] & lost)))[:3], None
def main():
    kind, program, *rest = sys.argv[1:]; began = time.time(); names = rest.pop(0) if rest and rest[0] in ("today", "frozen") else "today"
    parts = ["set", "more"] if rest else ["set"]; rest = [x for x in rest if x != "all"]
    rows = [dict(json.loads(l), part=p) for p in parts for l in open(HERE / p / "EXPECTED.jsonl", encoding="utf-8")]; rows = [r for r in rows if not rest or r["name"] in rest]
    assert rows, "no document of that name"
    records = {}
    for p in parts:
      for l in gzip.open(HERE / p / ("records-%s.jsonl.gz" % names), "rt", encoding="utf-8"): n, o, t = json.loads(l); records[n, o] = t
    with tempfile.TemporaryDirectory() as folder:
        if kind == "compiled":
            import compiled; machine = compiled.Compiled(program, folder)
        def one(r):
            raw = (HERE / r["part"] / (r["name"] + ".json")).read_bytes(); assert hashlib.sha256(raw).hexdigest() == r["document_sha256"], r["name"]
            if kind == "compiled": got = machine.answers(r["name"], raw, observe.OBSERVERS)
            else:
                got = {}
                for o in observe.OBSERVERS:
                    try: got[o] = observe.evaluator(program, raw, o)
                    except subprocess.TimeoutExpired: got[o] = (7, b"", "no answer in 20 s")
            if isinstance(got, str): return r, None
            bad = []
            for o in observe.OBSERVERS:
                rule = "frozen" if r["labels"] and kind == "compiled" else names                 # compiled programs already refuse other labels
                want, have = r[rule][o], shape(*got[o]); want = {k: want[k] for k in ("exit", "sha256", "grounds")}
                if kind == "compiled" and have["grounds"] is None: have["grounds"] = want["grounds"] if have["exit"] == want["exit"] else None   # its reader in front doesn't count
                if want != have: bad.append((o, first(records.get((r["name"], o)) if rule == names else None, got[o][1], got[o][2], got[o][0]) if want["grounds"] == have["grounds"] or not have["exit"] else "%s grounds expected, %s found" % (want["grounds"], have["grounds"])))
            return r, bad
        with cf.ThreadPoolExecutor(os.cpu_count()) as pool: done = list(pool.map(one, rows))
    waits = [r["name"] for r, bad in done if bad is None]; failed = [(r, bad) for r, bad in done if bad]
    signs = [json.loads(l) for l in open(HERE / "faults/SIGNS.jsonl", encoding="utf-8")] if (HERE / "faults/SIGNS.jsonl").exists() else []
    if os.environ.get("PLACES"): print(json.dumps({r["name"]: place(bad[0][1]) for r, bad in failed})); return bool(failed)
    for r, bad in failed:
        print("FAILED %s   (%s)" % (r["name"], ", ".join(o for o, _ in bad))); print("   ", bad[0][1]); alone = {r["name"]: place(bad[0][1])}
        s, f = blame(alone, [x for x in signs if r["name"] in x["seen"] and x["seen"][r["name"]] == alone[r["name"]]], {r["name"]: r["asks"]}, {r["name"]: r["asks"]})
        print("    broken: %s  %s" % (s[0], SENTENCES[s[0]][:300])); print("    this document is for: " + " ".join(r["asks"][:10]))
    if failed:
        s, f = blame({r["name"]: place(bad[0][1]) for r, bad in failed}, signs, {r["name"]: r["asks"] for r, _ in failed}, {r["name"]: r["asks"] for r in rows})
        print("TOGETHER this is the sentence that is broken%s:" % (", the same failures as with the planted fault %s, %s" % (f["id"], f["title"]) if f else ", the likeliest first (no planted fault failed like this)"))
        for x in s: print("    %s  %s" % (x, SENTENCES[x]))
    if waits: print("waiting for rules in the compiler: %d documents" % len(waits))
    print("%d documents, %d as expected, %d failed, %d waiting; names of %s; %.0f s" % (len(done), len(done) - len(failed) - len(waits), len(failed), len(waits), names, time.time() - began))
    return bool(failed)
if __name__ == "__main__": sys.exit(main())
