"""pairs.py TREE [--twin] : pairs (reference, image) of records of edition 4's set, given to the three judges of broken_off_test.py.
TREE has the eight patches, A-FINAL.patch and AGREEMENT.patch. No image, no evaluator. With --twin both sides show the changed record.
Prints the pairs that a comparer calls agreement although they aren't the same whole record, and those on which the judges differ."""
import collections, json, lzma, sys, unittest.mock
from pathlib import Path
sys.dont_write_bytecode = True
tree = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(tree / "compiler/m2/development"))
import broken_off_test as B
K, A, M = B.K, B.A, B.M
starts = {json.loads(x)["start"]: x + b"\n" for x in (B.SET / "starts.jsonl").read_bytes().split(b"\n")[:-1]}
with lzma.open(B.SET / "records.jsonl.xz", "rt", encoding="utf-8", newline="\n") as f:
    records = {n: t.encode() for n, o, t in map(json.loads, f) if o == "ordinary" and t}
def ends(raw):
    last = json.loads(raw.splitlines()[-1])
    return "report" if last["kind"] == "pre-entry" else next(k for k in ("result", "failure", "stop") if k in last["projection"])
by = collections.defaultdict(list)
for n, t in records.items(): by[ends(t)].append(n)
print("records of the set by their end:", {k: len(v) for k, v in sorted(by.items())})
small = lambda k, m: sorted(by[k], key=lambda n: len(records[n]))[::max(1, len(by[k]) // m)][:m]
chosen = small("failure", 3) + small("result", 4) + small("stop", 6) + small("report", 2)
PROFILE = {}
for n in ("no head fits", "no head fits, in a subject"):       # two failures of edition 3, kept for the stream comparer's own test
    starts[n], records[n], PROFILE[n] = M.written(K.KEPT[n].start), b"".join(K.KEPT[n].lines), "a3b-pair"; chosen.append(n)
real = M.completed
def completed(row, ref, triples):         # the word for a frozen failure that a1_emit.py doesn't have yet
    if ref and ends(ref) == "failure":
        row = real(row, ref.replace(b'"failure":', b'"result":'), triples)
    else:
        row = real(row, ref, triples)
    return row
def last(raw, new):
    lines = raw.splitlines(True); r = json.loads(lines[-1]); new(r); return b"".join(lines[:-1]) + M.encode(r)
def swap(d, a, b, v): d[b] = v if v is not None else d[a]; del d[a]
def variants(name, raw):
    lines, kind = raw.splitlines(True), ends(raw)
    yield "the same whole record", raw
    for k in range(1, len(lines)):
        if k in (1, len(lines) // 2, len(lines) - 1): yield "the same, ends after a line %s" % ("before the last" if k == len(lines) - 1 else "earlier"), b"".join(lines[:k])
    yield "the same, last line cut", raw[:-9]
    yield "the same, without the last line feed", raw[:-1]
    yield "the same, last line twice", raw + lines[-1]
    if kind == "report": return
    j = json.loads(lines[-1])["projection"]
    if kind == "failure":
        yield "a result in place of the failure", last(raw, lambda r: swap(r["projection"], "failure", "result", {"natural": "0"}))
        yield "a result with the failure's own payload", last(raw, lambda r: swap(r["projection"], "failure", "result", None))
        yield "a stop in place of the failure", last(raw, lambda r: swap(r["projection"], "failure", "stop", {"cause": "memory guard"}))
        yield "a failure and a result", last(raw, lambda r: r["projection"].update(result={"natural": "0"}))
        yield "the same definition, another argument", last(raw, lambda r: r["projection"]["failure"]["payload"].update(arguments=[9]))
        yield "the same argument, another definition fails", last(raw, lambda r: r["projection"]["failure"]["payload"].update(definition="zz"))
        yield "a value held at the failure", last(raw, lambda r: r["projection"]["failure"].update(held=["v2"]))
        hit = next(i for i, x in enumerate(lines) if b'"selection":"unmatched"' in x)
        found = json.loads(lines[hit]); found["failure"]["argument_references"] = [["formed", 77]] * len(found["failure"]["argument_references"])
        yield "equal payload, other names in the search", b"".join(lines[:hit]) + M.encode(found) + b"".join(lines[hit + 1:])
        yield "a failure whose search says matched", b"".join(x.replace(b'"selection":"unmatched"', b'"selection":"matched"') if i == hit else x for i, x in enumerate(lines))
        yield "a failure without its search", b"".join(lines[:hit] + lines[hit + 1:])
        call = json.loads(lines[hit - 1]); before = json.loads(lines[hit - 2]) if hit > 1 else None
        if call["kind"] == "private-event" and before:
            stop = A.stop_record(call, before.get("latest_debit", [0, 0]), "memory guard")
            yield "a stop at the failing call, then the failure", b"".join(lines[:hit - 1]) + stop + b"".join(lines[hit:])
            yield "a stop at the failing call, then the bare failure", b"".join(lines[:hit - 1]) + stop + lines[-1]
    elif kind == "result":
        yield "a failure in place of the result", last(raw, lambda r: swap(r["projection"], "result", "failure", None))
    else:
        yield "a failure in place of the stop", last(raw, lambda r: swap(r["projection"], "stop", "failure", {"definition": "f", "arguments": []}))
EXITS = [(0, b""), (2, b""), (3, B.OUTPUT), (B.CRASH, b"")]
twin, odd, seen = "--twin" in sys.argv, collections.Counter(), collections.Counter()
table = collections.defaultdict(collections.Counter)
with unittest.mock.patch.object(M, "completed", completed):
    for name in chosen:
        B.DOCUMENTS[name] = starts[name]; whole = records[name]
        for what, out in variants(name, whole):
            B.RECORDS[name] = out if twin else whole
            for code, err in EXITS if not twin else EXITS[:1]:
                got = {}
                for judge in (B.streamed, B.compared):
                    try: got[judge.__name__] = judge(*(name, out, code, err), **({"profile": PROFILE[name]} if judge is B.compared and name in PROFILE else {}))
                    except Exception as e:      # a1_compare.py needs a frozen row: none can be made of this reference
                        got[judge.__name__] = "no such row"
                s, c = got["streamed"], got["compared"]
                table[(ends(whole), what, code)][(s, c)] += 1; seen["pairs"] += 1
for (kind, what, code), answers in table.items():
    for (s, c), n in answers.items():
        same = "" if c == "no such row" or s == (B.OPEN if c == "no verdict" else c) else "   <-- differ"
        yes = "" if B.RIGHT not in (s, c) or what == "the same whole record" else "   <-- AGREEMENT"
        odd[same + yes] += n
        print(f"{kind:8} exit {code:4} {what:52} stream: {s:21} a1_compare: {c}  ({n}){same}{yes}")
print("A report: the stand-in's live line says done, so a1_compare.py's word on it says nothing.")
print(seen["pairs"], "pairs;", {k.strip() or "alike": v for k, v in odd.items()})
