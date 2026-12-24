"""Storage that fails at the n-th request, for every n of a program, once and for good. starve.py MODE NAME ... : what is written, what is given back, the exit."""
import collections, json, random, re, sys, rc, grid, progs
from progs import Draw
X, Y = 2**64 + 5, 2**33 + 1
def add(op, x, y): return grid.start("mul", x, y, 10**6, 10**6).replace(b'["prim","mul"', b'["prim","' + op.encode() + b'"')
CASES = dict(mul=grid.start("mul", X, Y, 10**6, 10**6), funded=grid.start("divmod", X, Y, 10**6, 10**6), short=grid.start("divmod", Y, X, 10**6, 10**6), zero=grid.start("divmod", X, 0, 10**6, 10**6),
    shl=grid.start("shl", X, 40, 10**6, 10**6), shlzero=grid.start("shl", 0, 40, 10**6, 10**6), shr=grid.start("shr", X, 33, 10**6, 10**6), xor=grid.start("xor", X, Y, 10**6, 10**6),
    add=add("add", X, Y), sub=add("sub", X, Y), compare=add("compare", X, X), refused=grid.start("shl", 1, 2**40, 100, 10), construction=grid.start("divmod", X, Y, 10**6, 5),
    hold=grid.start("divmod", X, Y, 10**6, 10**6, dict(selection=["d", "n", 1], after="hold", cause="t")), commit=grid.start("divmod", X, Y, 10**6, 10**6, dict(selection=["d", "n", 1], after="commit", cause="t")),
    **{f"drawn{s}": Draw(s).start(1500, 800) for s in (1004, 1013, 1021, 1022, 1037, 1041, 1055, 1060)})
def as_hold(raw, event, observer):
    """The record that the evaluator writes if the start itself orders a stop at `hold` of this event with this cause, with the schedule's own words taken out."""
    d = json.loads(raw); s = dict(selection=[event["definition"], event["occurrence"], event["visit"]], after="hold", cause="memory guard"); d["context"]["schedule"] = s
    code, out, err = rc.evaluator(json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode(), observer)
    assert not code, err
    own = json.loads(raw)["context"]["schedule"]; own = json.dumps(own, separators=(",", ":"), sort_keys=True).encode()
    return re.sub(rb'"schedule":\{[^{}]*\}', lambda m: b'"schedule":' + own, out)
def main():
    mode = sys.argv[1]; total = collections.Counter()
    for name in sys.argv[2:]:
        raw, observer, count = CASES[name], "linked-exact" if len(name) % 2 else "ordinary", collections.Counter()
        image, _ = rc.build(raw, mode); frame = rc.offer(raw, observer); ec, want, _ = rc.evaluator(raw, observer)
        code, out, err, live, log = rc.run(image, frame, log=True); assert (code, out) == (0, want), (name, code, err)
        n, held, _ = map(int, log[-1].split()[1:]); assert not held; holds = {}
        for on in (0, 1):
            for at in range(1, n + 1):
                code, out, err, live, log = rc.run(image, frame, log=True, FAIL_AT=at, FAIL_ON=on); left = int(log[-1].split()[2]); bad = rc.clean(live) if live else []
                if left: bad.append(f"{left} not given back")
                if not live: bad.append("no live record")
                if code == 0: said = "whole answer" if out == want else "exit 0, WRONG"
                elif code == 3 and want.startswith(out): said = "incomplete, a beginning" + (", whole record" if out == want else "")
                elif code == 3:
                    got, due = out.splitlines(True), want.splitlines(True); k = next(i for i, (a, b) in enumerate(zip(got, due)) if a != b); event = json.loads(due[k]); key = event["site"], event["visit"]
                    if key not in holds: holds[key] = as_hold(raw, event, observer)
                    if holds[key].startswith(out): said = "incomplete, memory guard"
                    elif re.sub(rb'"route":"natural-(add|sub)"(\},"request_prefix":\[\],"requested":[^"]*"settled":[^"]*"site":"[^"]*","source":.{0,4000}?"terminal":\{"stop")', rb'"route":"unreached"\2', holds[key]).startswith(out): said = "incomplete, memory guard with another route (finding 2)"
                    else: said = "incomplete, WRONG " + event["event"]; f = rc.first_difference(out, holds[key]); bad.append(f) if count[said] < 2 else 0
                else: said = f"exit {code}, WRONG"; bad.append(err[:200])
                count[said] += 1
                if bad: print("BAD", name, "on" if on else "once", at, said, bad, flush=True)
        print(name, "requests", n, dict(count)); total.update(count)
    print("TOTAL", dict(total))
if __name__ == "__main__": main()
