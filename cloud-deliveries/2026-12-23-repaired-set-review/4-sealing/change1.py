"""python3 -B change1.py E3-FOLDER   trial change 1: the length of a tuple costs one work more, in the page, the descriptor and the files that hold its digest."""
import hashlib, json, sys, pathlib
f = pathlib.Path(sys.argv[1]); p, d = f/"EDITION.md", f/"descriptor.json"
t, raw = p.read_bytes().decode(), d.read_bytes()
def put(t, a, b):
    assert t.count(a) == 1, a
    return t.replace(a, b)
t = put(t, "| length.tuple | 1+bits(j) / bits(j) |", "| length.tuple | 2+bits(j) / bits(j) |")
x = json.loads(raw); assert json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()+b"\n" == raw, "not canonical"
assert x["rows"]["length.tuple"]["price"][0] == "1+bits(j)"; x["rows"]["length.tuple"]["price"][0] = "2+bits(j)"
new = json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()+b"\n"
t = put(t, hashlib.sha256(raw).hexdigest(), hashlib.sha256(new).hexdigest())
p.write_bytes(t.encode()); d.write_bytes(new)
for name in ("checks.json", "SST-map.json", "byte-cases.json"):
    b = (f/name).read_bytes(); (f/name).write_bytes(b.replace(hashlib.sha256(raw).hexdigest().encode(), hashlib.sha256(new).hexdigest().encode()))
