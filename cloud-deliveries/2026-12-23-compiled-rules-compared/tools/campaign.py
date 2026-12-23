"""python3 campaign.py OUT.jsonl FROM TO [THEME]    one line for each program: seed, theme, what happened, faults.
Both observers, both build modes, whole streams. Existing lines are kept, so a stopped campaign goes on where it was."""
import collections, hashlib, json, os, sys, time
import rig, gen
from facts import facts


def one(job):
    seed, theme = job
    d = gen.start(seed, theme)
    data = rig.raw(d)
    faults, refs = rig.compare(data)
    code, out, err = refs["ordinary"]
    row = dict(seed=seed, theme=d["start"].rsplit("-", 1)[0], exit=code, faults=faults, bytes=len(out), sha=hashlib.sha256(out).hexdigest()[:16],
               linked=hashlib.sha256(refs["linked-exact"][1]).hexdigest()[:16])
    if code == 0:
        c, chosen, wrong = facts(d, out)
        row.update(facts=dict(c), chosen=chosen, matcher=wrong)
        rows = [json.loads(x) for x in refs["linked-exact"][1].splitlines()]
        row["sampled"] = rows[-1].get("projection", {}).get("selected_debit", [0, 0]) != [0, 0]
    else:
        row["said"] = err.decode()[:100]
    return row


if __name__ == "__main__":
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    theme = sys.argv[4] if len(sys.argv) > 4 else None
    done = {json.loads(x)["seed"] for x in open(path)} if os.path.exists(path) else set()
    t0, n, bad = time.time(), 0, 0
    with rig.pool() as p, open(path, "a") as f:
        for row in p.map(one, [(s, theme) for s in range(a, b) if s not in done], chunksize=4):
            f.write(json.dumps(row) + "\n"); f.flush()
            n += 1; bad += bool(row["faults"] or row.get("matcher"))
            if (row["faults"] or row.get("matcher")) and bad <= 25:
                print(row["seed"], row["theme"], row["exit"], row["faults"][:2], row.get("matcher"))
    print(n, "programs,", bad, "with a fault,", round(time.time() - t0), "s")
