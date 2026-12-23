import json, hashlib, datetime, os
import starts, model
H = os.path.dirname(os.path.abspath(__file__))
json.dump({d["start"]: model.predict(d) for d in starts.five()}, open(H + "/predictions.json", "w"), ensure_ascii=False, indent=0)
with open(H + "/FROZEN.txt", "x") as f:
    f.write(datetime.datetime.now(datetime.timezone.utc).isoformat() + "\n")
    for n in ("EXPECTED.md", "starts.py", "model.py", "predictions.json"): f.write(hashlib.sha256(open(H + "/" + n, "rb").read()).hexdigest() + "  " + n + "\n")
