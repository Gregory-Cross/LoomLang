"""shared_child.py REF SHARED: add(x,x) with x = add(y,y) and so on, in a branch no run takes. Written sites against unfolded occurrences."""
import sys, time; sys.dont_write_bytecode = True
sys.path[:0] = [sys.argv[2], __file__.rsplit("/", 1)[0]]; import ref; from turns import *
for n in (4, 12, 20, 40):
    S = {"r": ["case_of", "q", "truth", [[0, "a0"]], "e"], "q": ["literal", "z"], "e": ["local", "main.p"], "a%d" % n: ["local", "main.p"]}
    for i in range(n): S["a%d" % i] = ["prim", "add", ["a%d" % (i + 1)] * 2]
    d = dict(batch="T", start="u", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"), pool={"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "z": 0},
        admissions={"h": "z"}, offered=["h"], grant=dict(W=100, C=100), declarations=[], program=dict(entry="main", definitions={"main": dict(parameters=["p"], root="r", sites=S)}), selection=["main", "entry", 1], builtin_pool=["e", "none"])
    count = 1
    for i in range(n): count = 1 + 2 * count
    t = time.time(); room = static(d["program"]["definitions"])[0]["main"]; t1 = time.time() - t
    try: x = ref.run(sys.argv[1], d, timeout=20); e = "exit %d" % x[0]
    except Exception as z: e = type(z).__name__
    print("nested %d: sites %d, occurrences of the branch %d, room %d found once per site; evaluator %s" % (n, len(S), count, room, e))
