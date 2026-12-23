"""python3 -B rows1.py E3-FOLDER   for trial change 1: the new document and the corrected sentence rows."""
import hashlib, json, sys, pathlib
f = pathlib.Path(sys.argv[1]); t = f/"tests"; n = "cut-of-work-one-below-a-length"
d = json.loads((t/"documents/prices-of-length.json").read_bytes())
d.update(start=n, pool={"n": 5, "t": ["tuple", ["n", "n", "n"]]}, declarations=[], grant={"W": 5, "C": 99})
d["program"]["definitions"]["d"]["sites"] = {"x": ["length", "a"], "a": ["literal", "t"]}      # entry 1, literal 1, length 2+2: one more than 5
(t/"documents"/(n+".json")).write_bytes(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()+b"\n")
page = (f/"EDITION.md").read_text(encoding="utf-8"); out = []
for r in map(json.loads, open(t/"sentences.jsonl", encoding="utf-8")):
    if r["words"].startswith("PROPOSED · Use descriptor.json"):
        r["words"] = "PROPOSED · Use descriptor.json exactly as supplied, SHA-256 `%s`." % hashlib.sha256((f/"descriptor.json").read_bytes()).hexdigest()
    if r["words"].startswith("| length.tuple |"):
        r["words"] = r["words"].replace("1+bits(j)", "2+bits(j)"); r["tests"].insert(0, n)
    out.append(r)
(t/"sentences.jsonl").write_bytes("".join(json.dumps(r, ensure_ascii=False)+"\n" for r in out).encode())
