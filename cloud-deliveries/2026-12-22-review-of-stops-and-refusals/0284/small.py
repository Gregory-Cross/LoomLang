"""Two small starts: the form ["width",..] in edition 3, and the smallest mask that a table walks cheaper than a list. usage: small.py REF"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import ref; from shapes import *
d = document("width-form", {"d": (["p"], ("len", l("p")))}, "d", 5, (9, 9), ["d", "entry", 1], "a3b-pair")
for form in ("length", "width"):
    d["program"]["definitions"]["d"]["sites"]["s0"][0] = form; ex, o, e = ref.run(sys.argv[1], d); print(form, "of 5: exit", ex, "records", len(o.splitlines()), e.strip()[:160] or json.loads(o.splitlines()[-1])["projection"])
for nm, defs, a in (("table walk of mask 1", table_walk(1), 1), ("list walk of [0]", walk_list, lst([0]))):
    m = Machine(defs); m.start("d", a); d = document("s", defs, "d", a, (m.w, m.c), ["d", "entry", 1], "a3b-pair"); ex, o, e = ref.run(sys.argv[1], d); print(nm, "paid with entry", [m.w, m.c], "exit", ex, json.loads(o.splitlines()[-1])["projection"]["result"])
