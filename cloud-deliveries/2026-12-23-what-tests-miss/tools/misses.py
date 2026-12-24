"""Is there a document that nobody would miss?   python3 misses.py TREE
Three cheap looks at a set: documents that are equal but for their name (batch, start, and how labels, definitions and sites are called); documents none of whose
keys stands in this document alone; and, for the shapes of lines that a record has (event, end, row, kinds of operands), documents that show no shape alone."""
import collections, json, lzma, re, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
T = Path(sys.argv[1]) / "compiler/m2/editions/E4/tests"; docs = {json.loads(l)["start"]: l for l in (T / "starts.jsonl").read_bytes().split(b"\n")[:-1]}


def plain(line):
    """the document with its names replaced by numbers in the order in which they are met"""
    d = json.loads(line); seen = {}
    if json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode() != line: raise TypeError      # its spelling is what it is for
    d["start"] = ""
    names = {*d["pool"], *d["admissions"], *d["program"]["definitions"]}
    for f in d["program"]["definitions"].values(): names |= {*f.get("parameters", []), *f["sites"]}
    keep = {"option", "order", "truth", "entry", "prim", "local", "literal", "let", "call", "tuple", "case", "case_of", "get", "length", "natural", "add", "sub", "compare", "", "mul", "divmod", "shl", "shr", "and", "or", "xor", "var", "con"}
    def go(x):
        if isinstance(x, dict): return {go(k): go(v) for k, v in x.items()}
        if isinstance(x, list): return [go(v) for v in x]
        if isinstance(x, str): return ".".join(p if p not in names or p in keep else seen.setdefault(p, f"n{len(seen)}") for p in x.split("."))
        return x
    order = {k: d[k] for k in ("program", "pool", "admissions", "offered", "builtin_pool", "selection", "context", "grant", "declarations")}; order.update(d)
    return json.dumps(go(order), sort_keys=True)


same = collections.defaultdict(list)
for n, l in docs.items():
    try: same[plain(l)].append(n)
    except (TypeError, KeyError, AttributeError): same[l.replace(n.encode(), b"")].append(n)      # a document that the reader refuses for its shape
twins = [v for v in same.values() if len(v) > 1]; print("equal but for names:", twins or "none")
keys = {l.split("\t")[0]: set(l.split("\t")[1].split(" ")) for l in (T / "KEYS.tsv").read_text(encoding="utf-8").splitlines()[1:]}
often = collections.Counter(k for v in keys.values() for k in v); nokey = {n for n, v in keys.items() if all(often[k] > 1 for k in v)}
shapes = {}
for n, o, t in map(json.loads, lzma.open(T / "records.jsonl.xz", "rb")):
    s = shapes.setdefault(n, set())
    if not t: s.add("refused"); continue
    for x in map(json.loads, t.splitlines()):
        if x["kind"] != "private-event": s.add(x["kind"] + str(x.get("transition")) + str((x.get("report") or {}).get("cause"))); continue
        f = x["fragments"]; stop = x["terminal"].get("stop") or {}; q = f[0] if f else {}
        price = next((v for k, v in q.items() if k.endswith("price") and isinstance(v, dict)), {}); nums = tuple(sorted((k, v) for k, v in price.items() if k in ("a", "b", "gamma", "R", "T")))
        s.add(json.dumps([x["event"], x["phase"], stop.get("after"), stop.get("axis"), nums, x["deficits"], len(x["pending_arguments"]), len(x.get("pending_primitives", []))]))
seen = collections.Counter(k for v in shapes.values() for k in v); noshape = {n for n, v in shapes.items() if all(seen[k] > 1 for k in v)}
new = {n for n in docs if any(k.startswith("M.") for k in keys[n])}; both = (nokey & noshape) - new
print(len(docs), "documents;", len(nokey), "have no key alone;", len(noshape), "show no shape of a line alone;", len(both), "older ones neither:"); print(" ".join(sorted(both)))
