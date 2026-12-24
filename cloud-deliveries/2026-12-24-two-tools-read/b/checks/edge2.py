import sys; sys.path.insert(0, sys.argv[1])
from look import *
A = Path(sys.argv[2]); ck = load(sys.argv[3]); base = json.loads((A / "bases/add.json").read_bytes())
for op, big, p in (("add", 48000, 1050840), ("add", 48000, 1050841), ("sub", 48000, 1050835), ("sub", 48000, 1050836), ("compare", 0, 3996402), ("compare", 0, 3996403)):
    d = json.loads(json.dumps(base)); d["batch"] = "B" * p; d["program"]["definitions"]["d"]["sites"]["r"] = ["prim", op, ["a", "b"]]
    if big: d["pool"]["three"] = ["natural", big, "1" * big]; d["grant"] = dict(W=10**9, C=10**9)
    raw = a1_emit.written(d); r = look(ck, raw, lab.text(raw), ("ordinary",), always=True)["ordinary"]; print(op, p, r[0], r[1][:150])
