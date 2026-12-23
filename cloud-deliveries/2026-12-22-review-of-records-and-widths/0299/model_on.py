"""The author's paper model (object under test) on other starts, as input for judge.py. usage: python3 -B model_on.py MAKER_FOLDER IN.jsonl OUT.jsonl"""
import collections, json, sys
sys.path.insert(0, sys.argv[1]); from model import run
c = collections.Counter()
with open(sys.argv[3], "w", encoding="utf-8") as f:
    for i, l in enumerate(open(sys.argv[2], encoding="utf-8")):
        t = json.loads(l)["text"]
        try: r = run(json.loads(t))
        except Exception as e: c["model error %s" % type(e).__name__] += 1; continue
        c[r["status"]] += 1
        if r["status"] != "cap": f.write(json.dumps({"seed": i, "aim": "", "text": t, "status": r["status"], "result": r["result"], "detail": r["detail"], "paid": r["paid"], "events": [[e["site"], e["visit"], e["row"], e["w"], e["c"], e["status"]] for e in r["events"]]}) + "\n")
print(dict(c))
