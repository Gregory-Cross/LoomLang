"""Ten (+2) chosen calls: meter prices. Run: python3 -B calls10.py PROGRAM.json [REF [FAULT]]  (with REF also runs the reference evaluator; FAULT plants a meter price fault: compare-no-scan or tuple-no-plus1).
PROGRAM.json is the author's program file (program, declarations, pool); context is fixed below."""
import sys, json
from e3model import *
CTX = {"admission": "dot0310", "admission_map": "dot0310-map", "build": "dot-linux-reference", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "fractions", "schedule": "no-external-interruption", "scope": "serial-root"}
def P(u): return Case("zrow", 0, u)
def N(u): return Case("zrow", 1, u)
def fr(n, d): return (P(n) if n >= 0 else N(-n - 1), d)
def cmd(k, v): return Case("qcmd", k, v)
CALLS = [
 ("fromint 0", cmd(0, P(0))),
 ("read legacy <zsign.1(0),1>", cmd(1, (Case("zsign", 1, 0), 1))),
 ("read -12/18 unreduced", cmd(1, fr(-12, 18))),
 ("gcd(6,4)", cmd(9, (6, 4))),
 ("gcd(144,89)", cmd(9, (144, 89))),
 ("add 0+0", cmd(3, (fr(0, 1), fr(0, 1)))),
 ("div -1/2 / 1/3", cmd(8, (fr(-1, 2), fr(1, 3)))),
 ("div 1/2 / 0", cmd(8, (fr(1, 2), fr(0, 1)))),
 ("add unreduced 2/4 + 1/3", cmd(3, (fr(2, 4), fr(1, 3)))),
 ("checkadd 0,0,0,u=0,v=1", cmd(12, (fr(0, 1), fr(0, 1), fr(0, 1), P(0), P(1)))),
 ("harmeach 2", cmd(10, 2)),
 ("harmfinal 2", cmd(11, 2)),
]
if __name__ == "__main__":
    t = json.load(open(sys.argv[1])); t["context"] = CTX
    ok = []
    for i, (name, v) in enumerate(CALLS):
        m = Meter(t["program"], fault=sys.argv[3] if len(sys.argv) > 3 else None); r = m.run(t["program"]["entry"], v, literal_pool(t))
        line = "%-30s meter W=%d C=%d events=%d result=%s" % (name, m.W, m.C, m.E, show(r))
        if len(sys.argv) > 2:
            rc, res, pair, n, err = run_ref(sys.argv[2], doc(t, v, "c%02d" % i))
            line += " | ref exit=%d W,C=%s events=%s result=%s %s" % (rc, pair, n, res, "AGREE" if (pair == [m.W, m.C] and n == m.E and str(res) == show(r)) else "DIFFER")
        print(line); ok.append("AGREE" in line)
    if len(sys.argv) > 2: print("agree %d of %d" % (sum(ok), len(ok)))
