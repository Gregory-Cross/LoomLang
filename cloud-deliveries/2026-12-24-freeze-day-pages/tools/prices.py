"""The price formulas of SHEET.md, copied from the page's text by eye and written again here, against the evaluator, under edition 4 and, for the older rows, edition 3 too.
usage: prices.py EVALUATOR FIRST.json [WRONG]     WRONG plants one wrong digit in the product (5 -> 6)."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
EV, FIRST = sys.argv[1:3]; FIVE = 6 if len(sys.argv) > 3 else 5
bits = lambda n: len(bin(n)) - 2                  # bin(0) = 0b0, so bits(0) = 1
P = [(0,0),(0,5),(6,0),(1,1),(2,2),(255,256),(256,255),(2**40,2**12-1),(2**64-1,1),(12345678901234567890,64)]   # ten pairs
SH = [(0,0),(0,8),(5,0),(1,1),(1,2),(255,7),(256,8),(2**20,16),(2**20-1,15),(2**64,64),(3,300),(2**15,17)]
def new(op, A, B):
    a, b = bits(A), bits(B); m, k = max(a,b), min(a,b); p = bits(2*(a+b+2))
    if op == "mul": return A*B, a*b + FIVE*(a+b) + 8*p, bits(A*B)
    if op == "divmod":
        if B == 0: return (0,A), a+b+4, 3
        if b > a: return (0,A), 3*a+b+8+8*p, a+4
        q, r = A//B, A%B; return (q,r), 3*a+4*b+10+(a-b+1)*(b+3)+8*p, 3+bits(q)+bits(r)
    if op == "shl":
        if A == 0: return 0, b+15, 1
        r = a+2**b-1; return A*2**B, a+2*b+2*r+4*bits(2*(r+2)), a+B
    if op == "shr":
        if b > bits(a): return 0, a+b+2+4*bits(2*(a+2)), 1
        r = a if B < 2 else max(1, a-2**(b-1)); return A//2**B, a+2*b+2*r+4*bits(2*(a+2)), max(1,a-B)
    if op == "and": v = A&B; return v, a+b+2*k+4*p+1, bits(v)
    v = A|B if op == "or" else A^B; return v, a+b+2*m+4*p+1, bits(v)
def old(op, A, B):
    a, b = bits(A), bits(B); m = max(a,b); p = bits(2*(a+b+2))
    if op == "add": return A+B, a+b+3*(m+1)+4*p, bits(A+B)
    if op == "sub": v = max(0,A-B); return v, 2*a+b+2*(m+1)+4*p, bits(v)
    return "order.%d(⟨⟩)" % ((A>B)+(A>=B)), a+b+4+4*p+(2*m if a==b else 0), 2
def ask(op, A, B, profile, node=None, more={}):
    d = json.load(open(FIRST)); d["context"]["descriptors"]["profile"] = profile; d["grant"] = {"W": 10**8, "C": 10**8}
    d["pool"] = {"x": A, **({} if A == B else {"y": B}), **more}; d["admissions"]["input"] = "x"; d["selection"] = ["main","top",1]
    d["program"]["definitions"]["main"].update(root="top", sites=node or {"top": ["prim", op, ["l","r"]], "l": ["local","main.x"], "r": ["literal", "x" if A == B else "y"]})
    t = json.dumps(d).encode(); r = subprocess.run([EV, d["batch"]+"/"+d["start"], "ordinary", "program-stdin", str(len(t))], input=t, capture_output=True)
    if r.returncode or not r.stdout: return r.stderr.decode()
    L = [json.loads(x) for x in r.stdout.splitlines()]; return L[-1]["projection"].get("result"), [x["event_debit"] for x in L if "event_debit" in x][-1]
rows = []
for op in ("mul","divmod","and","or","xor"): rows += [(op,A,B,"a4-pair",new) for A,B in P]
for op in ("shl","shr"): rows += [(op,A,B,"a4-pair",new) for A,B in SH]
for op in ("add","sub","compare"): rows += [(op,A,B,e,old) for A,B in P for e in ("a3b-pair","a4-pair")]
def one(j):
    op,A,B,e,f = j; v,w,c = f(op,A,B); v = "⟨%d,%d⟩" % v if type(v) is tuple else v; got = ask(op,A,B,e); return got == (v,[w,c]), j[:4], got, (v,[w,c])
with ThreadPoolExecutor(4) as q: out = list(q.map(one, rows))
count = {}
for ok, j, g, w in out: n = count.setdefault((j[0], j[3]), [0,0]); n[0] += 1; n[1] += not ok
for (op, e), (n, b) in count.items(): print(f"{op:8} {e}  {n} inputs, {b} differ")
for x in [x for x in out if not x[0]][:3]: print("  ", x)
# kinds that are no numbers, h + h + 1; tuple, case, length, get, call and let under both profiles
T = {"e": ["tuple", []], "t": ["tuple", ["y","y2","e"]], "y2": 256, "i": 1}
L = lambda n: ["literal", n]
free = {
 "none h+h+1 mul": ({"top":["prim","mul",["l","r"]],"l":L("x"),"r":L("t")}, ("option.0(⟨⟩)",[4+1+1,0])), "none divmod by 0 of a tuple": ({"top":["prim","divmod",["l","r"]],"l":L("t"),"r":L("z")}, ("option.0(⟨⟩)",[3,0])),
 "tuple": ({"top":["tuple",["l","r"]],"l":L("x"),"r":L("y2")}, ("⟨8,256⟩",[4+9+2+1,3])), "length": ({"top":["length","l"],"l":L("t")}, (3,[3,2])), "get": ({"top":["get","l","r"],"l":L("t"),"r":L("i")}, (256,[3,0])),
 "case": ({"top":["case","option",1,"l"],"l":L("y2")}, ("option.1(256)",[11,2])), "get outside": ({"top":["get","l","r"],"l":L("t"),"r":L("y2")}, ("option.0(⟨⟩)",[11,0])), "length of 8": ({"top":["length","l"],"l":L("x")}, ("option.0(⟨⟩)",[5,0]))}
for name, (node, want) in free.items():
    node = {**node}; used = sum(1 for _ in node)
    for e in ("a4-pair",) if "none" in name else ("a3b-pair","a4-pair"):
        got = ask("", 8, 5, e, node, {**T, "z": 0}); print("ok    " if got == want else "DIFFER", name, e, "" if got == want else (got, want))
n = {"top":["get","l","r"],"l":["prim","divmod",["p","q"]],"p":L("x"),"q":L("y"),"r":L("i")}; print("divmod in get:", ask("", 17, 5, "a4-pair", n, T))
sys.exit(any(not x[0] for x in out))
