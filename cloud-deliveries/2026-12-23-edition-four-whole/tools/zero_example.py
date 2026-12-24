"""The printed fragments of the certified stop in E4-i, from a run of the evaluator, and the price of 5 shifted left by 3 in WORDS.md. usage: zero_example.py TREE EVALUATOR"""
import json, subprocess, sys
from pathlib import Path
E = Path(sys.argv[1])/"compiler/m2/editions/E4"; p = E/"EDITION.md"; L = p.read_bytes().decode().split("\n")
d = json.loads(next(l for l in L if l.startswith('{"batch":"B","start":"s"'))); d["pool"] = {"x": 1, "y": 9}; d["program"]["definitions"]["d"]["sites"]["n"][1] = "shl"; d["grant"] = {"W": 6, "C": 1}
b = (json.dumps(d, separators=(",", ":"))+"\n").encode(); out = subprocess.run([sys.argv[2], "B/s", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, check=True).stdout.decode()
r = next(r for r in map(json.loads, out.split("\n")[:-1]) if r.get("event") == "shl"); print("left at the shift:", r["balances_before"])
if r["balances_before"][0] != 3: raise SystemExit("another W")
i = [k for k, l in enumerate(L) if l.startswith('[{"e4_price":{"a":1,"alpha":5')]; assert len(i) == 1; new = json.dumps(r["fragments"], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
print("changed" if L[i[0]] != new else "the same"); L[i[0]] = new; p.write_bytes("\n".join(L).encode())
w = E/"WORDS.md"; t = w.read_bytes().decode(); t = t.replace("is 40, for [40,6]", "is 40, for [39,6]"); w.write_bytes(t.encode())
