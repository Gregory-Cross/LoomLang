"""compiled1.py SET TREE FOLDER : compiled programs of TREE by the set's own run.py, one thread. Prints {failed: {name: [[observer, words]]}, answers: {name: ...}, not_run}."""
import json, os, sys, resource, hashlib
os.cpu_count = lambda: 1
sys.path.insert(0, sys.argv[1]); import run
suite = run.load(); keep = {}
resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30)); late = [0]; child = run.Compiled.child
def slow(program, wire):       # after three time-outs of 20 s an answer gets 2 s
    a = child(program, wire)
    if a[0] == "none" and a[2].startswith("no answer in"):
        late[0] += 1
        if late[0] == 3: run.SECONDS = 2
    return a
run.Compiled.child = staticmethod(slow)
real = run.Compiled(sys.argv[2], sys.argv[3]).answers
def answers(name, raw):
    a = real(name, raw)
    g = a[1] if isinstance(a, tuple) else a
    keep[name] = a if isinstance(a, str) else [[str(x[0]), hashlib.sha256(x[1]).hexdigest() if x[1] else "", x[2][:300]] for x in (g[o] for o in run.OBSERVERS if o in g)]
    return a
failed, idle, found, due, ran, _ = run.compare(suite, "compiled", answers, "decided")
json.dump(dict(failed={r["name"]: [[o, w[:200]] for o, w in bad] for r, bad in failed}, answers=keep, not_run=len(idle), ran=ran, timeouts=late[0], ends=found == due), open(sys.argv[4], "w"))
