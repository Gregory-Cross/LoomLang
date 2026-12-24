"""Both chain programs for powers on random small numbers. usage: mont_try.py EVALUATOR"""
import sys, random; from loomkit import start, run; import mont
r = random.Random(2); T = [(lambda m: (r.randrange(m), r.randrange(300), m))(r.randrange(3, 400, 2)) for _ in range(40)]
for B, p in ((2, mont.P2), (4, mont.P4)):
    bad = [t for t in T if str(run(sys.argv[1], start(p, t, "a3b-pair"), 30)["answer"]) != str(pow(*t))]; print("base", B, "inputs", len(T), "wrong", len(bad), bad[:3])
