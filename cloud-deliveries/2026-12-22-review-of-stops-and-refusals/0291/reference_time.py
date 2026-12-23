"""The time of the evaluator on two families where its own tables or readers could be slow. python3 -B reference_time.py REF SHARED_FOLDER"""
import sys, time
import evaluator
REF, shared = sys.argv[1:3]; sys.path.insert(0, shared); import ref
def took(pool):
    d = evaluator.document((pool, [("h", "v0")], "h", [], [])); t = time.time(); code, _, err = ref.run(REF, d); return "%8d bytes, exit %d, %.2f s %s" % (len(d), code, time.time()-t, err[:80])
for n in (1000, 2000, 4000, 8000):
    base = [("v%d" % i, i) for i in range(n)]
    print("tuples that differ in the first slot", n, took(base + [("t%d" % i, ["tuple", ["v%d" % i] + ["v0"]*11]) for i in range(n)]))
    print("tuples that differ in the last slot ", n, took(base + [("t%d" % i, ["tuple", ["v0"]*11 + ["v%d" % i]]) for i in range(n)]), flush=True)
sys.set_int_max_str_digits(0)
for n in (12500, 25000, 50000): print("one numeral of", n, "digits", took([("v0", int("123456789"*(n//9+1)) // 10**(9*(n//9+1)-n))]), flush=True)
