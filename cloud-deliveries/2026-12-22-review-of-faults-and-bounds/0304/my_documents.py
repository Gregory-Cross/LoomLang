"""my_documents.py OUTDIR : the documents of this review. One for each of my faults that the 52 miss (named after the fault), and two that join several (J1, J2)."""
import json, sys
from pathlib import Path
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
def doc(name, sites, pool, offered="x", root="r", fs=None, W=200, C=60, decl=(), sel=("d","entry",1), schedule="no-external-interruption"):
    pool = dict(pool); pool.setdefault("e", ["tuple", []]); pool.setdefault("none", ["case","option",2,0,"e"])
    defs = {"d": {"parameters": ["p"], "root": root, "sites": sites}}; defs.update(fs or {})
    d = {"admissions": {"h0": offered}, "batch": "R304", "builtin_pool": ["e","none"],
      "context": {"admission":"A0","admission_map":"M0","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},
                  "export":"b","program":"P0","schedule":schedule,"scope":"serial-root"},
      "declarations": [list(x) for x in decl], "grant": {"C": C, "W": W}, "offered": ["h0"], "pool": pool,
      "program": {"definitions": defs, "entry": "d"}, "selection": list(sel), "start": name}
    b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    if name == "F28": b = b.replace(b'"B0"', b'"\xed\xa0\x80"')
    (out/(name+".json")).write_bytes(b)
L = lambda x: ["literal", x]
p = ["local", "d.p"]
doc("F04", {"r": ["length","a"], "a": p}, {"v0":0,"v1":1,"x":["tuple",["v0","v1"]]})
doc("F05", {"r": ["tuple",["a"]], "a": p}, {"x":7}, W=2, C=0)
doc("F08", {"r": ["prim","compare",["a","b"]], "a": p, "b": L("v1")}, {"x":2,"v1":1}, schedule={"selection":["d","r",1],"after":"hold","cause":"timer"})
doc("F10", {"c": ["case_of","s","option",[[0,"b"]],"o"], "s": ["call","f",["a"]], "a": p, "b": L("x"), "o": L("x")}, {"x":2}, root="c",
    fs={"f": {"parameters":["q"], "root":"c", "sites": {"c": ["case_of","s","option",[],"o"], "s": ["local","f.q"], "o": L("x")}}})
two = [("a",2),("b",2)]
rule = lambda pats, body: {"patterns": pats, "body": body}
doc("F11", {"r": ["call","f",["a"]], "a": p}, {"v1":1,"v2":2,"x":["case","b",2,1,"e"]}, decl=two,
    fs={"f": {"parameters":["q"], "rules":[rule([["con","a",1,[]]],"m"), rule([["con","b",1,[]]],"n")], "sites":{"m":L("v1"),"n":L("v2")}}})
doc("F13", {"r": ["call","f",["a","b"]], "a": L("v1"), "b": p}, {"v1":1,"x":["case","a",2,1,"e"]}, decl=two,
    fs={"f": {"parameters":["q","s"], "rules":[rule([["var","u"],["con","a",0,[]]],"m"), rule([["var","u"],["var","w"]],"n")],
              "sites":{"m":["local","f.r0.u"],"n":["local","f.r1.u"]}}})
doc("F15", {"r": ["case_of","a","a",[[0,"m"],[1,"n"]],None], "a": p, "m": L("v1"), "n": L("v2")}, {"v1":1,"v2":2,"x":["case","b",2,1,"e"]}, decl=two)
doc("F16", {"r": ["case_of","i","option",[],"o"], "i": ["case_of","a","option",[],"u"], "a": p, "o": L("x"), "u": L("x")}, {"x":2}, W=1)
doc("F17", {"r": ["call","f",["i"]], "i": ["case_of","a","option",[],"u"], "a": p, "u": L("x")}, {"x":2},
    fs={"f": {"parameters":["q"], "root":"s", "sites":{"s":["local","f.q"]}}})
doc("F18", {"r": ["let","i","b"], "i": ["case_of","a","option",[],"u"], "a": p, "u": L("x"), "b": ["local","d.r"]}, {"x":2})
doc("F21", {"r": ["tuple",["a","c"]], "a": ["prim","compare",["l","m"]], "l": p, "m": L("v1"), "c": ["case","order",2,"t"], "t": ["tuple",[]]}, {"x":2,"v1":1})
doc("F22", {"r": ["length","o"], "o": ["length","a"], "a": ["prim","compare",["l","m"]], "l": p, "m": L("v1")}, {"x":2,"v1":1})
doc("F24", {"r": p}, {"x":["case","a",2,1,"e"]}, decl=[("a",3)])
doc("F27", {"r": ["call","f",["a"]], "a": p}, {"x":2},
    fs={"f": {"parameters":["q"], "rules":[rule([["var","u"]],"m"), rule([["var","u"]],"n")],
              "sites":{"m":L("x"), "n":["length","i"], "i":["case_of","s","option",[],"o"], "s":["local","f.r1.u"], "o":L("x")}}})
doc("F28", {"r": p}, {"x":2})
(out/"F29.json").write_bytes(b"["*65 + b"]"*65)
tree = {"t0": 1}
for n in range(1, 16): tree["t%d" % n] = ["tuple", ["t%d" % (n-1)]*2]
# visits: 65535 for t15; 32767+1023+511+127+31+3+1+1+1 for the literals; together exactly 100,000
names = ["t14","t9","t8","t6","t4","t1","t0","t0","t0"]
doc("F30", {"r": ["tuple", ["s%d" % k for k in range(9)]], **{"s%d" % k: L(t) for k, t in enumerate(names)}}, tree, offered="t15", W=1, C=0)
# J1 returns and shows F04 F10 F11 F13 F15 F17 F18 F21 F22 at once
doc("J1", {"r": ["let","z","t"], "z": ["case_of","zs","option",[],"zo"], "zs": p, "zo": L("v1"),
    "t": ["tuple",["t1","t2","t3","t4","t5","t6"]],
    "t1": ["length","t1a"], "t1a": ["length","t1b"], "t1b": ["prim","compare",["t1c","t1d"]], "t1c": L("v2"), "t1d": L("v1"),
    "t2": ["length","t2a"], "t2a": L("pair"), "t3": ["local","d.r"],
    "t4": ["call","f",["t4a","t4b","t4c"]], "t4a": ["case_of","t4s","a",[],"t4o"], "t4s": p, "t4o": L("v1"), "t4b": L("v1"), "t4c": p,
    "t5": ["case_of","t5s","a",[[0,"t5m"],[1,"t5n"]],None], "t5s": p, "t5m": L("v1"), "t5n": L("v2"),
    "t6": ["case","order",2,"t6p"], "t6p": ["tuple",[]]},
    {"v1":1,"v2":2,"pair":["tuple",["v1","v2"]],"x":["case","b",2,1,"e"]}, decl=two,
    fs={"f": {"parameters":["q","s","t"], "rules":[rule([["var","u"],["var","w"],["con","a",1,[]]],"m"), rule([["var","u"],["var","w"],["con","b",1,[]]],"z")],
              "sites":{"m":L("v1"),"z":["case_of","n","option",[],"o"],"n":["local","f.r1.w"],"o":L("v2")}}})
# J2: stop under the hold of a compare that is two operand positions deep, inside two open subjects (F08 F16 F22)
doc("J2", {"r": ["case_of","i","option",[],"o"], "o": L("x"), "i": ["case_of","l","option",[],"u"], "u": L("x"), "l": ["length","k"], "k": ["length","c"],
    "c": ["prim","compare",["a","b"]], "a": p, "b": L("v1")}, {"x":2,"v1":1}, schedule={"selection":["d","c",1],"after":"hold","cause":"timer"})
