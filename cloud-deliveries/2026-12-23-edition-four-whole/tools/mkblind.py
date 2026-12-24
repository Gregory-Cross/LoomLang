"""The material of the blind reader. usage: mkblind.py TREE EVALUATOR FOLDER KEYFOLDER"""
import json, subprocess, sys
from pathlib import Path
T, ev, B, K = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]); sys.path.insert(0, str(T/"compiler/m2/editions/E4/tests")); sys.dont_write_bytecode = True; import run
def doc(n, pool, sites, W, C, root="n", schedule="no-external-interruption", defs=None, builtin=(), grant=None):
    return {"batch": "H", "start": n, "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": schedule, "scope": "serial-root"},
      "pool": pool, "admissions": {"h": next(iter(pool))}, "offered": ["h"], "builtin_pool": list(builtin), "grant": {"W": W, "C": C} if grant is None else grant, "declarations": [], "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": root, "sites": sites}, **(defs or {})}}, "selection": ["d", root, 1]}
two = lambda op: {"n": ["prim", op, ["a", "b"]], "a": ["local", "d.p"], "b": ["literal", "y"]}
xy = lambda x, y: {"x": x, "y": y}; stop = lambda after, cause: {"selection": ["d", "n", 1], "after": after, "cause": cause}
S = [doc("one", xy(5, 6), two("mul"), 100, 9), doc("two", xy(20, 3), two("divmod"), 300, 6), doc("three", xy(2, 9), two("divmod"), 60, 20), doc("four", xy(1, 40), two("shl"), 14, 2), doc("five", xy(12, 5), two("xor"), 80, 4, schedule=stop("hold", "tea")),
     doc("six", xy(9, 70), two("shr"), 60, 5), doc("seven", {"x": ["tuple", []], "y": 0}, two("divmod"), 40, 0), doc("eight", xy(7, 2), dict(two("divmod"), b=["prim", "sub", ["c", "e"]], c=["literal", "y"], e=["literal", "y"]), 90, 9),
     doc("nine", xy(3, 3), {"n": ["prim", "mul", ["a", "a"]], "a": ["literal", "y"]} , 90, 9, schedule=stop("hold", "tea")), doc("ten", xy(3, 3+1), two("mul"), 0, 0, grant={"C": 4})]
def ask(d, o="ordinary"):
    b = (json.dumps(d, ensure_ascii=False, separators=(",", ":"))+"\n").encode(); p = subprocess.run([ev, d["batch"]+"/"+d["start"], o, "program-stdin", str(len(b))], input=b, capture_output=True); return b, p.returncode, p.stdout, p.stderr
for i, d in enumerate(S):
    b, c, out, err = ask(d); (B/"starts"/(d["start"]+".json")).write_bytes(b); (K/(d["start"]+".jsonl")).write_bytes(out); print(d["start"], c, out.count(b"\n"), len(out), err[:90])
# runs
D = doc("r", xy(20, 3), two("divmod"), 300, 20); _, _, W, _ = ask(D); L = W.splitlines(True); k = next(i for i, l in enumerate(L) if b'"event":"divmod"' in l)
O = doc("r", xy(20, 3), two("divmod"), 300, 20, schedule=stop("hold", "memory guard")); _, _, OW, _ = ask(O)
F = doc("r", {"x": 4}, {"n": ["call", "f", ["a"]], "a": ["local", "d.p"]}, 200, 20, defs={"f": {"parameters": ["q"], "root": "m", "sites": {"m": ["local", "f.q"]}}}); _, _, FW, _ = ask(F); FL = FW.splitlines(True); fk = next(i for i, l in enumerate(FL) if b'"event":"call"' in l)
R = doc("r", xy(20, 3), dict(two("divmod"), a=["case_of", "z", "option", [], "b"], z=["literal", "x"]), 300, 20)
_, rc, RO, re_ = ask(R)
def own(lines, i, cause, balance=None):
    due = json.loads(lines[i]); last = json.loads(lines[i-1])["latest_debit"]; s = run.stopped(due, last, cause)
    if balance: s["settled"] = balance
    return (run.dump(s)+"\n").encode()
def end(lines, cause):
    e = json.loads(lines[-1]); e["projection"] = {**{a: b for a, b in e["projection"].items() if a not in ("result",)}, "stop": {"cause": cause}}; e["private_projection_accesses"] = []; return (run.dump(e)+"\n").encode()
pre = b"".join(L[:k]); st = own(L, k, "memory guard")
RUNS = [(D, W, b"", 2, b"", "no answer"), (D, W, b"", 2, b"this document has a member that Loom doesn't know\n", "difference"), (D, W, L[0]+L[1][:301], 139, b"", "no answer"), (D, W, b"".join(L[:-1]), 0, b"", "difference"),
  (F, FW, b"".join(FL[:fk])+own(FL, fk, "stack guard")+end(FL, "stack guard"), 0, b"", "no answer"), (D, W, pre+st[:400], 134, b"", "no answer"), (D, W, pre+own(L, k, "memory guard", [1, 1])+end(L, "memory guard"), 3, b"memory guard\n", "difference"),
  (D, W, W, 1, b"cannot close the output\n", "no answer"), (R, RO, b"", 2, b"no storage left, or the document is refused\n", "no answer"), (O, OW, OW, 0, b"", "match")]
assert rc == 2 and FW and OW; key = []
for i, (d, want, out, code, err, a) in enumerate(RUNS, 1):
    f = B/"runs"/str(i); f.mkdir(); (f/"start.json").write_bytes(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()+b"\n"); (f/"expected-record.jsonl").write_bytes(want); (f/"standard-output.bin").write_bytes(out); (f/"standard-error.txt").write_bytes(err)
    (f/"about.txt").write_text(f"exit {code}{' (killed by the system)' if code > 128 else ''}\nexpected: {'exit 0 and expected-record.jsonl' if want else 'the document is refused: exit 2, no byte'}\nthe program is a compiled program\n"); key.append(f"{i} {a}")
(K/"runs.txt").write_text("\n".join(key)+"\n")
