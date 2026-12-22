"""Independent small-width test fixture generation, no imports of the authored code.
Reconstruct a stated full-group-recursion shape for the already specified H_t
elimination fixture; this is not a new algorithm or a general-purpose solver.
"""
from pathlib import Path
import json
import sys
from replay_cards import Machine, parse, print_json, table_audit

C = lambda tag, i, p: ("case", tag, i, p)
V = lambda name: ("var", name)
L = lambda n: ("literal", "v"+str(n))
T = lambda *fields: ("tuple", fields)
N = lambda: C("seq",0,T())
S = lambda x, no, y, yes: ("case_of", x, "seq", ((0, "_", no), (1, y, yes)), None)
U = lambda e, z, o: ("case_of", e, "bit", ((0, "_", z), (1, "_", o)), None)
G = lambda e, i: ("get", e, L(i))
B = lambda w: G(V(w),1)
H = lambda w: G(V(w),0)
Z = lambda a,b: U(H(a), H(b), U(H(b),V("one"),V("zero")))
P = lambda a,b: C("seq",1,T(a,b))
A = lambda defn,*args: ("call", defn, args)
E = lambda x, e, cont: ("let", x, e, cont)


def pack(f, params, root):
    ast = {}
    def put(tree, env):
        s = f"r{len(ast):x}"
        ast[s] = None
        k,*x = tree
        if k == "var":
            array = ["local", env[x[0]]]
        elif k == "literal":
            array = ["literal", x[0]]
        elif k == "tuple":
            array = [k,[put(u,env) for u in x[0]]]
        elif k == "case":
            array = [k,x[0],x[1],put(x[2],env)]
        elif k == "case_of":
            source = put(x[0],env)
            choices = [[j,put(z,env|{a:f"{f}.{s}.b{i}"})] for i,(j,a,z) in enumerate(x[2])]
            array = [k,source,x[1],choices,None]
        elif k == "get":
            array = [k,put(x[0],env),put(x[1],env)]
        elif k == "call":
            array = [k,x[0],[put(a,env) for a in x[1]]]
        else:
            assert k == "let"
            array = [k,put(x[1],env),put(x[2],env|{x[0]:f"{f}.{s}"})]
        ast[s] = array
        return s
    return {"parameters":params,"root":put(root,{x:f"{f}.{x}" for x in params}),"sites":ast}


def group(k):
    assert k in {1,2,4,8,16,32}
    p = ["a","b","out","zero","one"]
    def emit(built,tail):
        for name in reversed(built):
            tail = P(V(name),tail)
        return tail
    def extend(j, left, right, done):
        ap,bp,n = f"u{j}",f"v{j}",f"bit{j}"
        next_left,next_right = B(ap),B(bp)
        if j + 1 == k:
            emitted = emit(done, P(Z(ap,bp), A("xorrows",next_left,next_right,V("out"),V("zero"),V("one"))))
        else:
            emitted = E(n, Z(ap,bp), extend(j+1,next_left,next_right,(*done,n)))
        # The first fallback builds the short final group and returns locally.
        # An impossible right-early input preserves the trial rejection shape.
        return S(left, emit(done,N()), ap, S(right,N(),bp,emitted))
    return pack("xorrows",p,extend(0,V("a"),V("b"),()))


def read_for_width(p,t):
    return parse(p/f"H{t}.json")[1]


def test(p,t,k):
    d = read_for_width(p,t)
    d["program"]["definitions"]["xorrows"] = group(k)
    d["grant"] = {"W":15_000_000,"C":3_000_000}
    m = Machine(d,"branch")
    r = m.run()
    r["t"],r["k"] = t,k
    r["sites"] = len(d["program"]["definitions"]["xorrows"]["sites"])
    r["minified_bytes_before_renaming"] = len(json.dumps(d,ensure_ascii=False,separators=(",",":")).encode("utf-8"))
    if r["status"]=="returned":
        r["table"]=table_audit(m,t)
        assert r["table"]["status"]=="matched"
        assert r["value"]==r["table"]["rank"]
        live = max(5, 3 + (r["table"]["pairings"]-1)//k)
        assert live == r["max_open_frames"], (t,k,live,r["max_open_frames"])
    else:
        assert (t,k)==(8,1) and r["status"]=="CAPPED" and r["max_open_frames"]==64, (t,k,r)
    return {a:r[a] for a in ("t","k","sites","status","paid","debit","available","value","max_open_frames","records_of_defined_model",
                             "table","capped","main_callee_boundaries","minified_bytes_before_renaming") if a in r}


def main():
    p=Path(sys.argv[1])
    ls=[4,6,8] if len(sys.argv)==2 else list(map(int,sys.argv[2:]))
    for t in ls:
        for k in [1,2,4,8,16,32]:
            print(print_json(test(p,t,k)),flush=True)


if __name__=='__main__':
    main()
