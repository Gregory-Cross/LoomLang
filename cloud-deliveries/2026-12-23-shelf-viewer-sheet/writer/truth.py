"""truth.py NEWTREE CASES REFERENCE: is what the new text says true of the document?

The patch's own _outer_problem is asked about EVERY document, also those where prepare never asks it, and its sentence is
checked against the document by a reader written here. It must stay silent where the reference evaluator accepts."""
import collections, json, re, sys
sys.path.insert(0, sys.argv[1] + "/compiler/m2/machine")
import a1_emit
NAMES = {dict: "object", list: "array", str: "string", bool: "boolean", int: "number", float: "number", type(None): "null"}
ref = {r["id"]: r for r in map(json.loads, open(sys.argv[3], encoding="utf-8"))}
n, bad = collections.Counter(), []
for line in open(sys.argv[2], encoding="utf-8"):
    c = json.loads(line)
    try: d = a1_emit.decode(c["doc"].encode())
    except ValueError: n["not decoded"] += 1; continue
    runs = ref[c["id"]]["code"] != 2
    try: a1_emit._outer_problem(d); n["silent, evaluator " + ("accepts" if runs else "refuses")] += 1; continue
    except ValueError as e: t = str(e)
    if runs: bad.append(["evaluator accepts", c["id"], c["what"], t, ref[c["id"]]["text"][:80]]); n["names a fault, evaluator accepts"] += 1; continue
    if t.startswith("Prepare document root"): ok = type(d) is not dict
    else:
        m = re.fullmatch(r"Prepare (/.*?): (?:missing member; expected (.*)|expected (.*); found (.*))", t, re.S)
        if not m: n["a sentence of another form"] += 1; continue
        *path, last = [p.replace("~1", "/").replace("~0", "~") for p in m[1][1:].split("/")]
        x = d
        for p in path: x = x[p]
        ok = last not in x if m[2] else last in x and NAMES[type(x[last])] == m[4] and m[4] not in m[3].split(" or ")
    if " ; " not in c["what"] and c["what"].startswith("/"): # one fault: is it the one named?
        at, name = c["what"].split(" ")[0], t[8:].split(": ")[0]
        n["one fault, " + ("named" if (name + "/").startswith(at + "/") else "ANOTHER PLACE NAMED")] += 1
        if not (name + "/").startswith(at + "/"): bad.append(["another place", c["id"], c["what"], t, ref[c["id"]]["text"][:80]])
    n["true" if ok else "FALSE"] += 1
    if not ok: bad.append(["false", c["id"], c["what"], t])
print(dict(n)); print(len(bad)); [print(json.dumps(b, ensure_ascii=False)[:300]) for b in bad[:60]]
sys.exit(bool(bad))
