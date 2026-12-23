"""Own predictions against the reference. usage: census.py REF SHARED_DIR FROM_SIZE TO_SIZE [step]   closed one-site forms: 0, 1, 2, empty formation."""
import sys, os, collections
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, sys.argv[2]]
import enum0383 as en, own, ref
from build import document
en.CLOSED[:] = [("lit", "0"), ("lit", "1"), ("lit", "2"), ("unit",)]; en.memo.clear()
REF = sys.argv[1]; kinds = collections.Counter(); bad = 0
def check(d, obs, tag):
    global bad
    code, out, err = ref.run(REF, d, obs)
    try: want = own.predict(d, obs)
    except own.Refused: want = "B14"
    got = own.observe(out) if code == 0 else "B14" if "analysis" in err and not out else (code, err)
    kinds["B14" if want == "B14" else "failure" if '"failure"' in want[-1][1] else "stop" if '"stop"' in want[-1][1] else "result"] += 1
    if got != want:
        bad += 1; kinds["DIFFERS"] += 1
        if bad <= 6:
            print("DIFF", tag, obs, d["program"]["definitions"], d["grant"], d["context"]["schedule"])
            if isinstance(got, list) and isinstance(want, list):
                for g, w in zip(got, want):
                    if g != w: print("  ref ", g); print("  mine", w); break
                else: print("  lengths", len(got), len(want))
            else: print("  ", got if not isinstance(got, list) else "ran", want if want == "B14" else "predicted a run")
if __name__ == "__main__":
    step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    for n in range(int(sys.argv[3]), int(sys.argv[4]) + 1):
        kinds.clear()
        for i, (k, t) in enumerate(en.core(n)):
            if i % step: continue
            d = document(k, t); check(d, "linked-exact" if i % 2 else "ordinary", (n, i, k, t))
            try: rows = own.predict(d, "ordinary")
            except own.Refused: continue
            ev = [r for r in rows if r[0] == "event"]; last = ev[-1]; w, c = last[11]
            # one short on each axis, and one drawn stop on every program
            for g in ((w - 1, c), (w, c - 1)) if c else ((w - 1, c),): check(document(k, t, grant=g, selection=(last[1], last[2], last[3])), "linked-exact", (n, i, k, t))
            e = ev[i % len(ev)]; check(document(k, t, grant=(w, c), schedule=dict(selection=list(e[1:4]), after=("before-quote", "hold", "commit")[i % 3], cause="why"), selection=e[1:4]), "linked-exact", (n, i, k, t))
        print("size", n, "every", step, dict(kinds), flush=True)
    print("differences", bad)
