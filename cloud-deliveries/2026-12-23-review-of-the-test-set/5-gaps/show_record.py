"""show_record.py PROGRAM DOCUMENT [observer]: a short reading of a record, for the desk check."""
import json, subprocess, sys
raw = open(sys.argv[2], "rb").read()[:-1]; d = json.loads(raw); ob = sys.argv[3] if sys.argv[3:] else "linked-exact"
p = subprocess.run([sys.argv[1], d["batch"] + "/" + d["start"], ob, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=20)
print("exit", p.returncode, p.stderr.decode()[:300])
for l in p.stdout.decode().split("\n"):
    if not l: continue
    r = json.loads(l)
    if r["kind"] == "private-event":
        t = r["terminal"]; c = t.get("commit", t.get("stop"))
        print(r["event"], r["site"], "v", r["visit"], "act", r["activation"], "requested", r.get("request", c.get("debit") if c else None), "|", json.dumps({k: v for k, v in (c or {}).items() if k in ("commit_ordinal", "debit", "available", "effect", "axis", "requested", "deficits")}, ensure_ascii=False)[:420])
    elif r["kind"] == "private-structure":
        print("  --", r["transition"], json.dumps({k: v for k, v in r.items() if k not in ("batch", "start", "observer", "kind", "start_context", "transition", "ready_arguments")}, ensure_ascii=False)[:1500])
    else: print(json.dumps({k: v for k, v in r.items() if k != "private_projection_accesses"}, ensure_ascii=False)[:900], "accesses", len(r.get("private_projection_accesses", [])))
