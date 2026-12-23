"""python3 -B compare.py SET ANSWERS [NAMES] : my frozen answers against expected.jsonl (rule decided) by ending, count, exit and digest"""
import sys, json, collections
SET, ANS = sys.argv[1:3]
only = {l.strip() for l in open(sys.argv[3])} if len(sys.argv) > 3 else None
exp = {j["name"]: j["decided"] for j in map(json.loads, open(SET + "/expected.jsonl"))}
tally, bad = collections.Counter(), []


def mine(a):
    e, w = a["ending"], a["words"]
    if e == "several-grounds":
        return "%d grounds" % w
    return {"document-error": "document error", "screen": "analysis as operand", "cut-work": "cut work", "cut-construction": "cut construction"}.get(e, e)


for a in map(json.loads, open(ANS)):
    if only and a["name"] not in only:
        continue
    x = exp[a["name"]][a["observer"]]
    m = mine(a)
    same_end = x["ending"] == m or (m == "stop" and x["ending"].startswith("stop "))
    ok = same_end and x["exit"] == a["exit"] and x.get("sha256") == a["sha256"]
    tally[x["ending"], "same" if ok else ("DIGEST" if same_end and x["exit"] == a["exit"] else "ENDING")] += 1
    if not ok:
        bad.append((a["name"], a["observer"], m, x["ending"], a["guessed"]))
for k in sorted(tally):
    print(*k, tally[k])
for b in bad:
    print(*b)
