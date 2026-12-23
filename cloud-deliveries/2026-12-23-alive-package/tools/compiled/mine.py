"""proto.py again, with alive.py for count.py and draw.py of this package for the reader's draw."""
import os, sys, types, threading
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import alive, draw as mydraw
class M: pass
def count(d):
    r = alive.Run(d).run(); m = M(); m.largest = r.largest
    m.checks = [[e["site"], e["values"], e["calls"], e["growth"], e["check"]["affordable"]] for e in r.events if e["check"]]
    m.end = r.end.get("stop", {}).get("axis") or ("failure" if "failure" in r.end else "result"); return m
c = types.ModuleType("count"); c.count = count
D = types.ModuleType("draw"); D.draw = lambda seed: (mydraw.Draw(seed).program(), None)
N = types.ModuleType("note"); N.document = lambda defs, x, grant, profile, sched: mydraw.with_grant(defs, grant["W"], grant["C"], grant["L"])
alive_run = alive.Run
sys.modules.update(count=c, draw=D, note=N)
import proto
threading.stack_size(512 << 20); sys.setrecursionlimit(10**6); t = threading.Thread(target=proto.main); t.start(); t.join()
