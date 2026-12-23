"""Write the programs of 0299's maker and its own predictions, one JSON object a line.

usage: python3 -B generate.py MAKER_FOLDER OUT.jsonl [COUNT]
MAKER_FOLDER holds a copy of maker.py and model.py (the object under test). Prints the stream digest: SHA-256 over
4-byte big-endian length + document bytes (with the LF), as the report defines it."""
import collections, hashlib, json, sys
sys.path.insert(0, sys.argv[1]); from maker import make, wire; from model import run
n = int(sys.argv[3]) if len(sys.argv) > 3 else 10000; h = hashlib.sha256(); c = collections.Counter()
with open(sys.argv[2], "w", encoding="utf-8") as f:
    for s in range(n):
        d, aim = make(s); b = wire(d); h.update(len(b).to_bytes(4, "big") + b); r = run(d); c[r["status"]] += 1
        f.write(json.dumps({"seed": s, "aim": aim, "text": b.decode(), "status": r["status"], "result": r["result"], "detail": r["detail"],
            "paid": r["paid"], "events": [[e["site"], e["visit"], e["row"], e["w"], e["c"], e["status"]] for e in r["events"]]}, separators=(",", ":")) + "\n")
print(n, h.hexdigest(), dict(c))
