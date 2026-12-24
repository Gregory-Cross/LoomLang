"""Plants again each drawn fault that the first 552 documents don't see, and asks the new documents.   python3 closed.py ROWS.jsonl STARTS.jsonl RECORDS.jsonl [PART PARTS]
One line for each fault: class, place in the draw, file:line, the new documents that fail (or none)."""
import json, sys
import lab


def new_documents(starts, records):
    """the new documents, laid as files for ask.c, with the records of the evaluator without a fault"""
    want = {}
    for n, o, code, text in map(json.loads, open(records, "rb")): want.setdefault(n, {})[o] = (code, len(text.encode()), lab.hashlib.sha256(text.encode()).hexdigest())
    b = open(starts, "rb").read(); docs = [(json.loads(l)["start"], l + b"\n", want[json.loads(l)["start"]]) for l in b.split(b"\n")[:-1]]
    return lab.laid("new-" + lab.hashlib.sha256(b + repr(sorted(want.items())).encode()).hexdigest()[:12], docs)


if __name__ == "__main__":
    part, parts = map(int, sys.argv[4:6]) if len(sys.argv) > 5 else (0, 1); listed = new_documents(*sys.argv[2:4])
    rows = [r for r in map(json.loads, open(sys.argv[1], encoding="utf-8")) if "out" not in r and not r["e4n"]]; rows.sort(key=lambda r: (r["cls"], r["n"]))
    assert not lab.seen_by(lab.EV / "evaluator", listed)
    for r in rows[part::parts]:
        ev, why = lab.build(lab.WORK / f"closed{part}", [(r["file"], r["start"], r["end"], r["new"])])
        s = lab.seen_by(ev, listed); print(json.dumps(dict(cls=r["cls"], n=r["n"], place=f"{r['file']}:{r['line']}", new_documents=sorted(s)), ensure_ascii=False), flush=True)
