"""Answers 2 to 4 of ANSWERS.md in exact bytes, and what they would add to the records of the set.
    python3 -B names.py example START.json          the digests of one start
    python3 -B names.py set TREE EVALUATOR           sizes over the 552 documents, and: does the canonical form keep the record?"""
import hashlib, json, lzma, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.set_int_max_str_digits(0)
def text(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
def value(v):   # one spelling of a number: decimal
    return int(v[2][::-1], 2) if isinstance(v, list) and v[0] == "natural" else v
def below(v): return [] if isinstance(v, int) else v[1] if v[0] == "tuple" else v[4:]
def reached(pool, labels):
    seen, wait = {}, list(labels)
    while wait:
        l = wait.pop()
        if l not in seen: seen[l] = value(pool[l]); wait += below(seen[l])
    return seen
def parts(d):
    """[program, input] as canonical bytes. Names of definitions, sites and labels stay, since the lines show them."""
    literals = [s[1] for f in d["program"]["definitions"].values() for s in f["sites"].values() if s[0] == "literal"]
    n = d["declarations"]; n = n if isinstance(n, dict) else dict(n)
    label = d["admissions"][d["offered"][0]]
    return (b"loom-program-1\n" + text({"declarations": n, "pool": reached(d["pool"], literals + d["builtin_pool"]), "program": d["program"]}) + b"\n",
            b"loom-input-1\n" + text({"pool": reached(d["pool"], [label]), "value": label}) + b"\n")
sha3 = lambda b: hashlib.sha3_256(b).hexdigest()
def names(d): p, i = parts(d); return {"input": sha3(i), "program": sha3(p)}
if sys.argv[1] == "example":
    raw = open(sys.argv[2], "rb").read(); d = json.loads(raw); p, i = parts(d)
    print("start, SHA-256 of its bytes:", hashlib.sha256(raw).hexdigest(), len(raw)); print("start, SHA3-256 of its bytes:", sha3(raw))
    print(p.decode() + "  SHA3-256", sha3(p)); print(i.decode() + "  SHA3-256", sha3(i))
else:
    tree, ev = sys.argv[2:4]; E = tree + "/compiler/m2/editions/E4/tests/"
    docs = [l for l in open(E + "starts.jsonl", "rb").read().split(b"\n") if l]
    rec = {(n, o): t.encode() for n, o, t in map(json.loads, lzma.open(E + "records.jsonl.xz", "rt", encoding="utf-8", newline="\n"))}
    whole = sum(map(len, rec.values())); ctx = sum(t.count(b',"start_context":{') for t in rec.values()); full = sum(1 for t in rec.values() if t)
    member = len(b'"names":' + text({"input": "0" * 64, "program": "0" * 64}) + b","); line = len(text({"batch": "E4S", "kind": "run", "names": {"input": "0" * 64, "program": "0" * 64}, "observer": "ordinary", "start": "x" * 12})) + 1
    print("records", len(rec), "not empty", full, "bytes", whole, "lines with start_context", ctx)
    print(f"two digests in every start_context: +{member * ctx} bytes, {100 * member * ctx / whole:.2f} %"); print(f"one first line: +{line * full} bytes, {100 * line * full / whole:.2f} %")
    starts = sum(len(docs_) for docs_ in docs) * 2; print(f"the whole start as first line: +{starts} bytes, {100 * starts / whole:.2f} %")
    def one(l):
        d = json.loads(l); 
        try: a = names(d)
        except (KeyError, ValueError, IndexError, TypeError, AttributeError) as e: return "no digest: the document has no such parts"
        c = dict(d, declarations=dict(d["declarations"]) if isinstance(d["declarations"], list) and len(dict(map(tuple, d["declarations"]))) == len(d["declarations"]) else d["declarations"], pool={k: value(v) for k, v in d["pool"].items()})
        b = text(c); p = subprocess.run([ev, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
        return "same record" if p.stdout == rec[d["start"], "ordinary"] else "OTHER RECORD " + d["start"]
    with ThreadPoolExecutor(4) as pool: r = list(pool.map(one, docs))
    for k in sorted(set(r)): print("start rewritten in canonical form:", r.count(k), k)
    seen = {}
    for l in docs:
        try: seen.setdefault(names(json.loads(l))["program"], []).append(json.loads(l)["start"])
        except Exception: pass
    print("different programs in the set:", len(seen))
