"""The joined image on edition 3's operations, and `mul`: are the checks still those of the patch alone? Author: the reviewer."""
import threading, os, collections
from run_replay import run, IMG, guarded
from examples import start, defs, B
J = os.path.dirname(os.path.abspath(__file__)) + "/merge/bld/evaluator"
chk = lambda r: ([(l["site"], f["values"], f["rooms"], f["growth"], f["affordable"]) for l in r[1] for f in l.get("fragments", []) if f["phase"] == "LiveCheck"], r[1][-1]["largest_alive"], r[1][-1]["projection"])
def main():
    n = collections.Counter()
    for seed in range(200, 240):
        for doc, r, name in guarded(seed):
            if name in (None, "large"): continue
            n[chk(run(J, doc)) == chk(r)] += 1
    print("checks, largest and projection equal:", dict(n))
    from joined_example import B as _
    old = B.at
    def at(s, f, env):
        if isinstance(f, tuple) and f[0] == "mul": f2 = ("add",) + f[1:]; me = old(s, f2, env); s.sites[me][1] = "mul"; return me
        return old(s, f, env)
    B.at = at
    for L in (1000, 9):
        r = run(J, start(defs(("main", ["x"], ("mul", "x", "x"))), inp="seven", seven=["natural", 3, "111"], L=L)); print("7 * 7 with L =", L, chk(r))
if __name__ == "__main__":
    threading.stack_size(512 * 1024 * 1024); t = threading.Thread(target=main); t.start(); t.join()
