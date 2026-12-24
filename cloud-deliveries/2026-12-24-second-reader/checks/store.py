"""store.py TREE OUT: what a run of a program without rules, or with a head of variables in every definition by rules, asks of the store, and what it prints. Compare two trees."""
import hashlib, json, os, sys
sys.path[:0] = [os.environ["LOOM_SHIM"], os.path.dirname(os.path.abspath(__file__))]
import both, gen, run as mine
from both import subprocess, a1_emit
rows = {}
for cover, ks in (("covered", range(1000, 1040)), ("no rules", range(2000, 2300)), ("a call can fail", range(0, 12))):
    for k in ks:
        d, why = mine.settled(k, cover == "covered")
        ruled = d and any("rules" in v for v in d["program"]["definitions"].values())
        if d is None: continue
        if cover == "no rules":   # each definition by rules becomes its first body: the same sites, a root in place of the heads
            if len([x for x in rows if x.startswith("no rules")]) >= 20: break
            for name, v in d["program"]["definitions"].items():
                if "rules" in v:
                    first = v.pop("rules")[0]["body"]; keep = gen.under(v["sites"], first)
                    v["sites"] = {s: x if x[0] != "local" or ".r" not in x[1] else ["local", f"{name}.p0"] for s, x in v["sites"].items() if s in keep}; v["root"] = first
            d["selection"] = ["d", "entry", 1]; d["context"]["schedule"] = "no-external-interruption"
            if both.evaluated(d, "ordinary")[0]: continue
        try: image = both.image(d, "production")
        except ValueError as x: rows[f"{cover} {k}"] = str(x); continue
        raw = a1_emit.prepare(a1_emit.written(d), "linked-exact")[1]
        rr, rw = os.pipe(); lr, lw = os.pipe(); f = os.environ["LOOM_WORK"] + "/trace"
        p = subprocess.run([str(image)], input=raw, capture_output=True, pass_fds=(rw, lw), env=dict(PATH="/usr/bin", LD_PRELOAD=os.path.dirname(os.path.abspath(__file__)) + "/trace.so", TRACE=f, LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32))
        os.close(rw); os.close(lw); live = os.read(lr, 8192); os.close(rr); os.close(lr)
        rows[f"{cover} {k}"] = [p.returncode, hashlib.sha256(p.stdout).hexdigest()[:12], p.stderr.decode()[:80], hashlib.sha256(live).hexdigest()[:12], open(f).read()]
json.dump(rows, open(sys.argv[1], "w"), indent=0)
