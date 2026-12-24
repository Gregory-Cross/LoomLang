"""A stop at every paid event of drawn programs, before the quote, after the hold and after the commit, and every grant of work up to the price.
    python3 -I -B stops.py DRAWN.jsonl IMAGE PROGRAMS > stops.jsonl        then compare.py"""
import json, subprocess, sys
programs = 0
for line in open(sys.argv[1], encoding="utf-8"):
    if programs == int(sys.argv[3]): break
    name, text = json.loads(line)
    try: d = json.loads(text); d["grant"] = dict(W=10**6, C=10**6); d["context"]["schedule"] = "no-external-interruption"; key = d["batch"] + "/" + d["start"]
    except (KeyError, TypeError): continue
    raw = json.dumps(d, ensure_ascii=False).encode()
    p = subprocess.run([sys.argv[2], key, "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True)
    rows = [json.loads(l) for l in p.stdout.splitlines()]; paid = [r for r in rows if r.get("kind") == "private-event"]
    if p.returncode or not 8 <= len(paid) <= 60: continue
    programs += 1; put = lambda n: print(json.dumps([n, json.dumps(d, ensure_ascii=False)], ensure_ascii=False))
    total = paid[-1]["committed_pair"]
    for w in range(min(total[0], 150) + 1): d["grant"] = dict(W=w, C=10**6); put("%s W=%d" % (name, w))
    for c in range(min(total[1], 40) + 1): d["grant"] = dict(W=10**6, C=c); put("%s C=%d" % (name, c))
    d["grant"] = dict(W=10**6, C=10**6)
    for r in paid:
        for after in ("before-quote", "hold", "commit"):
            d["context"]["schedule"] = dict(selection=[r["definition"], r["occurrence"], r["visit"]], after=after, cause="timer"); put("%s %s %s %d" % (name, after, r["site"], r["visit"]))
