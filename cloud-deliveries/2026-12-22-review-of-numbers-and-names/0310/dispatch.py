"""Command-shape probes of the entry `main` (outside the fraction functions' promises): extra or missing fields, non-command input.
Run: python3 -B dispatch.py PROGRAM.json REF"""
import sys, json
from e3model import *
from calls10 import CTX, P, N, fr, cmd
PROBES = [("add with a third junk field", cmd(3, (fr(1, 2), fr(1, 3), 99))),
          ("add with only one field", cmd(3, (fr(1, 2),))),
          ("add payload not a tuple", cmd(3, fr(1, 2)[1])),
          ("checkadd with a sixth junk field", cmd(12, (fr(1, 2), fr(1, 3), fr(5, 6), N(0), P(1), 7))),
          ("solve with seven fields", cmd(14, (fr(2, 1), fr(3, 1), fr(5, 1), fr(-1, 1), fr(1, 1), fr(2, 1), 0))),
          ("input not a qcmd case (zrow.0(1))", P(1)),
          ("input a natural", 5)]
if __name__ == "__main__":
    t = json.load(open(sys.argv[1])); t["context"] = CTX
    for i, (name, v) in enumerate(PROBES):
        rc, res, pair, n, e = run_ref(sys.argv[2], doc(t, v, "disp%d" % i))
        print("%-36s exit %d result %s W,C %s events %s %s" % (name, rc, res, pair, n, e.strip()[:120]))
