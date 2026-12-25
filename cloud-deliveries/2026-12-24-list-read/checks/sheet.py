"""The seven price rows of docs/start/SHEET.md for edition 4, typed off the page, against the evaluator. python3 sheet.py CLONE EVALUATOR"""
import json, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
clone, ev = sys.argv[1:3]
base = json.load(open(clone + "/docs/start/first.json")); base["context"]["descriptors"]["profile"] = "a4-pair"; base["grant"] = {"W": 10**12, "C": 10**9}
bits = lambda n: max(1, n.bit_length())
def page(op, A, B):
    a, b = bits(A), bits(B); m, p = max(a, b), bits(2 * (a + b + 2))
    if op == "mul": return a*b + 5*(a+b) + 8*p, bits(A*B)
    if op == "divmod":
        if B == 0: return a + b + 4, 3
        if b > a: return 3*a + b + 8 + 8*p, a + 4
        return 3*a + 4*b + 10 + (a-b+1)*(b+3) + 8*p, 3 + bits(A//B) + bits(A % B)
    if op == "shl":
        if A == 0: return b + 15, 1
        r = a + 2**b - 1; return a + 2*b + 2*r + 4*bits(2*(r+2)), a + B
    if op == "shr":
        if b > bits(a): return a + b + 2 + 4*bits(2*(a+2)), 1
        r = a if B < 2 else max(1, a - 2**(b-1)); return a + 2*b + 2*r + 4*bits(2*(a+2)), max(1, a - B)
    if op == "and": return a + b + 2*min(a, b) + 4*p + 1, bits(A & B)
    return a + b + 2*m + 4*p + 1, bits(A | B if op == "or" else A ^ B)
def paid(q):
    op, A, B = q; d = json.loads(json.dumps(base)); d["pool"] = {"five": A, "two": B} if A != B else {"five": A}
    d["program"]["definitions"]["main"]["sites"].update(sum=["prim", op, ["left", "right"]], right=["literal", "two" if A != B else "five"])
    raw = json.dumps(d).encode(); r = subprocess.run([ev, "mine/first", "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True)
    x = [y for y in map(json.loads, r.stdout.splitlines()) if y.get("event") == op][0]; return tuple(x["event_debit"])
random.seed(7); size = lambda: random.choice([0, 1, 2, 3, 7, 8, random.getrandbits(random.randint(1, 90)), random.getrandbits(5)])
Q = [(op, size(), size() if op not in ("shl",) else random.randint(0, 12)) for op in ("mul", "divmod", "shl", "shr", "and", "or", "xor") for _ in range(120)]
with ThreadPoolExecutor(4) as e: got = list(e.map(paid, Q))
bad = [(q, g, page(*q)) for q, g in zip(Q, got) if g != page(*q)]
print(len(Q), "questions,", len(bad), "not as the page says", bad[:5]); sys.exit(bool(bad))
