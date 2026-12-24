"""The bound on open calls, at one frame less, at it and one more, on a stack of 2 MB: the stop must be, byte for byte, the ordered stop at `hold` with the cause `stack guard`. Also E3."""
import json, re, resource, sys, rc
from last import program, less
if __name__ == "__main__": resource.setrlimit(resource.RLIMIT_STACK, (2 << 20, 2 << 20))
own = lambda e: ["let", e, lambda t: t]
P = dict(direct=dict(d=(["p"], own(["call", "f", "p"])), f=(["n"], ["if0", "n", 0, own(["call", "f", less("n")])])),
         through=dict(d=(["p"], own(["call", "f", "p"])), f=(["n"], ["if0", "n", 0, own(["call", "g", less("n")])]), g=(["n"], ["call", "h", "n", "n"]), h=(["n", "m"], ["call", "f", "m"])),
         wide=dict(d=(["p"], own(["call", "f", "p", *range(1, 13)])), f=(["n"] + [f"q{i}" for i in range(12)], ["if0", "n", "q11", own(["call", "g", *[f"q{i}" for i in range(12)], less("n")])]), g=([f"q{i}" for i in range(12)] + ["n"], ["call", "f", "n", *[f"q{i}" for i in range(12)]])),
         last_at_bound=dict(d=(["p"], own(["call", "f", "p"])), f=(["n"], ["if0", "n", ["call", "z", 9], own(["call", "f", less("n")])]), z=(["k"], ["if0", "k", 5, ["call", "y", less("k")]]), y=(["k"], ["call", "z", "k"])))
def expected(raw, out, want, observer):
    k = next(i for i, (a, b) in enumerate(zip(out.splitlines(), want.splitlines())) if a != b); e = json.loads(want.splitlines()[k]); d = json.loads(raw)
    d["context"]["schedule"] = dict(selection=[e["definition"], e["occurrence"], e["visit"]], after="hold", cause="stack guard")
    c, o, err = rc.evaluator(json.dumps(d, separators=(",", ":")).encode(), observer); assert not c, err
    return re.sub(rb'"schedule":\{[^{}]*\}', b'"schedule":"no-external-interruption"', o)
for profile in sys.argv[1:2] if __name__ == "__main__" else []:
    for mode in sys.argv[2:3]:
        for name, defs in list(P.items())[int(sys.argv[3])::2]:
            make = lambda n: program(defs, n=n).replace(b'"a4-pair"', f'"{profile}"'.encode())
            image, meta = rc.build(make(10**6), mode); D = meta["stack"]["D"]; seen = []
            for n in (D - 3, D - 2, D - 1, D + 5):
                raw = make(n); obs = "ordinary" if n % 2 else "linked-exact"; img = image
                code, out, err, live, _ = rc.run(img, rc.offer(raw, obs)); ec, want, ee = rc.evaluator(raw, obs)
                if out == want and code == 0: said = "match"
                elif b"stack guard" in out: said = "stack guard" if out == expected(raw, out, want, obs) else "WRONG STOP"
                else: said = f"WRONG {code} {err[:80]}"
                seen.append((n - D, said, *rc.clean(live)))
            print(profile, mode, name, "D", D, "B", meta["B"], "hands", len(meta.get("hands", [])), seen, flush=True)
