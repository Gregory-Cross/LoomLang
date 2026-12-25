#!/usr/bin/env python3
"""Plant each misreading of mis.py in ev.py and hold it against the set: python3 trials.py FOLDER-OF-THE-SET [--extra STARTS.jsonl] [--only 85a,..]
Writes trials.tsv: number, what is planted, how many starts notice (10: ten or more), the first of them, how many of the notices are crashes of the changed program."""
import json, os, resource, signal, sys, time
from multiprocessing import get_context
from multiprocessing.connection import wait
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mis, hold
SRC = open(os.path.join(HERE, "ev.py"), encoding="utf-8").read()
FOLDER = sys.argv[1]
MANY = 10                                                                # a count of 10 means ten or more
def late(*_): raise TimeoutError
def load():
    docs, _, exits, rec = hold.load(FOLDER)
    out = [(json.loads(r)["start"], r, [(o, exits[json.loads(r)["start"], o], rec[json.loads(r)["start"], o]) for o in ("linked-exact", "ordinary")]) for r in docs]
    if "--extra" in sys.argv:
        import ev
        out = []
        for r in open(sys.argv[sys.argv.index("--extra") + 1], "rb").read().split(b"\n")[:-1]:
            out.append((json.loads(r)["start"], r + b"\n", [(o, *(lambda c, t: (c, t if c == 0 else ""))(*ev.record(r + b"\n", o))) for o in ("linked-exact", "ordinary")]))
    return out
def changed(m):
    no, what, old, new = m[:4]
    if SRC.count(old) != 1: raise SystemExit(f"{no}: the old text stands {SRC.count(old)} times")
    s = SRC.replace(old, new)
    for a, b in mis.WITH.get(no, ()):
        if s.count(a) != 1: raise SystemExit(f"{no}: the second text stands {s.count(a)} times")
        s = s.replace(a, b)
    return s.replace("class Refused(", mis.HELP + "\nclass Refused(", 1)
def trial(m):
    space = {"__name__": "planted"}
    try: exec(compile(changed(m), "ev" + m[0], "exec"), space)
    except SyntaxError as e: return m[0], m[1], -1, [str(e)], 0
    seen, crash = [], 0; signal.signal(signal.SIGALRM, late)
    for n, raw, both in DOCS:
        for o, code, text in both:
            if o == "ordinary" and "observer" not in m[2] + m[3] and '"kind":"private-event"' in text: continue   # the same steps as linked-exact, which came first
            signal.alarm(5)
            try: c, t = space["record"](raw, o)
            except (Exception, SystemExit): c, t = None, None
            signal.alarm(0)
            if c != code or c == 0 and t != text: seen.append(n); crash += c is None; break
        if len(seen) == MANY: break
    return m[0], m[1], len(seen), seen, crash
def child(m, pipe):
    resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30)); pipe.send(trial(m)); pipe.close()
def run(ms):
    """each in a process of its own, with 2 GB and 30 seconds. One that is ended so counts as noticed: the changed program hangs"""
    c = get_context("fork"); todo = list(enumerate(ms))[::-1]; live = {}; rows = {}
    while todo or live:
        while todo and len(live) < 4:
            i, m = todo.pop(); a, b = c.Pipe(False); p = c.Process(target=child, args=(m, b)); p.start(); b.close(); live[a] = (i, m, p, time.time())
        for a in wait(list(live), 1):
            i, m, p, _ = live.pop(a)
            try: rows[i] = a.recv()
            except EOFError: rows[i] = (m[0], m[1], 1000, ["(ended)"], 1000)
            p.join()
        for a, (i, m, p, t) in list(live.items()):
            if time.time() - t > 30: p.kill(); p.join(); del live[a]; rows[i] = (m[0], m[1], 1000, ["(hangs)"], 1000)
    return [rows[i] for i in sorted(rows)]
if __name__ == "__main__":
    DOCS = load(); only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    t0 = time.time()
    ms = [m for m in mis.M if only is None or m[0] in only]
    assert len({m[0] for m in mis.M}) == len(mis.M), "a number twice: " + str([x for x in {m[0] for m in mis.M} if sum(m[0] == x for m in mis.M) > 1])
    for m in ms: changed(m)
    rows = run(ms)
    if only is None and "--extra" not in sys.argv:
        with open(os.path.join(HERE, "trials.tsv"), "w", encoding="utf-8", newline="\n") as f:
            f.write("no\tplanted\tnotice\tfirst\tcrashes\n")
            for r in rows: f.write(f"{r[0]}\t{r[1]}\t{r[2]}\t{' '.join(r[3][:3])}\t{r[4]}\n")
    from collections import Counter
    print(f"{time.time() - t0:.0f} s,", len(rows), "planted;", Counter("nothing" if r[2] == 0 else "one" if r[2] == 1 else "broken" if r[2] < 0 else "two or more" for r in rows))
    for r in rows:
        if r[2] < 2 or r[4] == r[2]: print(r[0], "|", r[1], "|", r[2], r[3][:2], "crashes", r[4])
else: DOCS = None
