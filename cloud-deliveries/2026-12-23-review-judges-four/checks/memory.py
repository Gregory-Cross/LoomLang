"""memory.py EVALUATOR : what stays in memory. A loop by jumps whose round makes a division, a division by zero, a shift of zero, a product and an `and`, and drops them
all but one number. The greatest memory of the process must not grow with the number of rounds. The control keeps every round's pair in a chain, and must grow."""
import sys, json, subprocess, os
from concurrent.futures import ThreadPoolExecutor
EXE = sys.argv[1]
def doc(k, keep):
    S = dict(t=["case_of", "c", "order", [[1, "e"]], "m"], c=["prim", "compare", ["k1", "z"]], k1=["local", "go.r0.k"], z=["literal", "zero"], e=["local", "go.r0.s"])
    def lit(n, l): S[n] = ["literal", l]
    def loc(n, v): S[n] = ["local", v]
    S.update(m=["let", "q", "m2"], q=["prim", "divmod", ["qa", "qb"]], m2=["let", "o", "m3"], o=["prim", "divmod", ["oa", "ob"]], m3=["let", "h", "m4"], h=["prim", "shl", ["ha", "hb"]], m4=["let", "u", "j"], u=["prim", "mul", ["ua", "ub"]],
             j=["call", "go", ["kd", "x2", "s2"]], kd=["prim", "sub", ["k2", "one"]], x2=["prim", "and", ["xa", "xb"]])
    loc("qa", "go.r0.x"); lit("qb", "mod"); loc("oa", "go.r0.x"); lit("ob", "zero"); lit("ha", "zero"); lit("hb", "big"); loc("ua", "go.r0.x"); lit("ub", "big"); loc("k2", "go.r0.k"); lit("one", "one"); loc("xa", "go.m4"); lit("xb", "mask")
    if keep: S.update(s2=["tuple", ["s3", "s4"]]); loc("s3", "go.r0.s"); loc("s4", "go.m")
    else: loc("s2", "go.m2")
    return dict(batch="R", start="m", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
        pool=dict(k=k, zero=0, one=1, mod=977, big=2**61 + 5, mask=2**60 - 1, seed=2**59 + 12345), admissions=dict(h="k"), offered=["h"], builtin_pool=[], grant=dict(W=10**12, C=10**12), declarations=[], selection=["d", "r", 1],
        program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=dict(r=["length", "rt"] if False else ["call", "go", ["a", "b", "c"]], a=["local", "d.p"], b=["literal", "seed"], c=["literal", "seed"])),
             go=dict(parameters=["k", "x", "s"], rules=[dict(patterns=[["var", "k"], ["var", "x"], ["var", "s"]], body="t")], sites=S))))
def one(a):
    k, keep = a; b = json.dumps(doc(k, keep)).encode(); r, w = os.pipe()
    code = "import sys,subprocess,resource;p=subprocess.run(sys.argv[1:],stdin=sys.stdin,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE);print(p.returncode,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,p.stderr[:200])"
    return k, keep, subprocess.run([sys.executable, "-c", code, EXE, "R/m", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=100).stdout.decode().strip()
with ThreadPoolExecutor(3) as ex:
    for k, keep, s in ex.map(one, [(500, 0), (2000, 0), (8000, 0), (500, 1), (2000, 1)]): print("%5d rounds, %s: exit, greatest memory in KB: %s" % (k, "every pair kept" if keep else "nothing kept    ", s))
