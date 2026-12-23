"""Shared by the checks of card 0285. One run of the evaluator on exact bytes, read into one small answer."""
import glob, json, re, subprocess
BOTH = ("ordinary", "linked-exact")
other = lambda o: BOTH[o == BOTH[0]]
def name_of(raw):
    try: d = json.loads(raw.decode()); return "%s/%s" % (d["batch"], d["start"])
    except Exception: return "B/S"  # all of the author's documents that no reader can read are B/S
def evaluator(ref, raw, observer, timeout=120):
    p = subprocess.run([ref, name_of(raw), observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace").strip()
COUNT = re.compile(r"the start has (\d+) pre-entry faults; the pages fix no order among them, so no report is defined$")
SCREEN = re.compile(r"analysis as a live primitive operand|analysis operand")
def answer(code, out, err):
    """kind: document (message), report (the one record), count (n), screen, run (what the last record says)"""
    if code == 0 and out:
        lines = [json.loads(l) for l in out.splitlines()]
        if len(lines) == 1 and lines[0]["kind"] == "pre-entry": return "report", lines[0]
        last, paid = lines[-1], [0, 0]
        assert last["kind"] == "public-projection"
        for l in lines: paid = l.get("committed_pair", paid)
        p = last["projection"]
        ending = "return" if "result" in p else "failure" if "failure" in p else "stop " + (p["stop"].get("axis") or "host")
        return "run", dict(ending=ending, result=p.get("result"), paid=paid, records=len(lines))
    if code == 2 and not out:
        m = COUNT.search(err)
        if m: return "count", int(m.group(1))
        return ("screen" if SCREEN.search(err) else "document"), err
    return "other", [code, len(out), err]
def rows(folder):
    for f in sorted(glob.glob(folder + "/DOCUMENTS-0*.jsonl")) + [folder + "/SUPPLEMENT.jsonl"]:
        for n, line in enumerate(open(f, encoding="utf-8"), 1):
            r = json.loads(line); r["at"] = f.rsplit("/", 1)[1] + ":" + str(n); yield r
def changes(a, b, at=""):
    """The places where two documents differ, the smallest ones."""
    if type(a) is type(b) is dict:
        if list(a) != list(b) and set(a) == set(b): yield at + "/ (order)"
        for k in dict.fromkeys([*a, *b]):
            if k not in a or k not in b: yield at + "/" + k
            else: yield from changes(a[k], b[k], at + "/" + k)
    elif type(a) is type(b) is list and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)): yield from changes(x, y, at + "/%d" % i)
    elif type(a) is not type(b) or a != b: yield at
