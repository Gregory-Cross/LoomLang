"""frames.py TREE [--write] : what the stored table compiler/m2/development/a1_jumps.json must say once a call in last place needs no frame.
The depth of every activation is counted here from the evaluator's record and the document alone: a call opens a frame above its caller's, but
a call in last place stays in it. The entry as the run's root keeps its own frame. First the same count with the old rule (only a call
of the definition itself stays) must give the stored numbers of every row. LOOM_EVALUATOR as for lab.py. --write changes the table in TREE."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
import text
LIMIT = 64


def record(start, observer):
    raw = json.dumps(start, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()
    p = subprocess.run([os.environ["LOOM_EVALUATOR"], start["batch"] + "/" + start["start"], observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, check=True)
    return p.stdout


def depths(start, lines, old):
    """(deepest frame, jumps) of the whole run."""
    program = start["program"]
    ends = {}
    for f, d in program["definitions"].items():
        for r in [d["root"]] if "root" in d else [x["body"] for x in d["rules"]]:
            ends.setdefault(f, []).extend(text.last(d, r))
    depth, ordinary, jumps, number = {1: 1}, set(), 0, 1
    for line in lines.splitlines():
        e = json.loads(line)
        if e.get("kind") != "private-event" or e.get("event") != "call" or "commit" not in e["terminal"]:
            continue
        number += 1
        site, caller = program["definitions"][e["definition"]]["sites"][e["occurrence"]], e["activation"]
        last = any(site is x for x in ends[e["definition"]])
        itself = last and site[1] == e["definition"]
        stays = itself or last and not old and caller in ordinary
        depth[number] = depth[caller] + (not stays)
        jumps += itself
        if caller in ordinary or not stays:
            ordinary.add(number)
    return max(depth.values()), jumps


def main(tree, write):
    path = Path(tree) / "compiler/m2/development/a1_jumps.json"
    raw = path.read_bytes().decode()
    rows, starts, changed = json.loads(raw), {}, []
    assert written(rows) == raw, "another way of writing the table"
    for r in rows:
        starts[r["name"]] = r["start"] if "start" in r else dict(starts[r["of"]], grant=r["grant"], start=r["name"])
    for r in rows:
        lines = {o: record(starts[r["name"]], o) for o in ("ordinary", "linked-exact")}
        stored = r.get("whole", r["streams"])
        assert all(hashlib.sha256(lines[o]).hexdigest() == stored[o]["sha256"] for o in lines), r["name"]
        frames, jumps = depths(starts[r["name"]], lines["ordinary"], True)
        assert (min(frames, LIMIT + 1), jumps) == (r["frames"], r["jumps"]), (r["name"], frames, jumps, r["frames"], r["jumps"])
        now, _ = depths(starts[r["name"]], lines["ordinary"], False)
        if now != frames:
            changed.append([r["name"], r["frames"], min(now, LIMIT + 1)])
            r["frames"] = min(now, LIMIT + 1)
            if "whole" in r and now <= LIMIT:
                r["streams"] = r.pop("whole")
    print(json.dumps(dict(rows=len(rows), old_rule="as stored", changed=changed)))
    if write:
        path.write_bytes(written(rows).encode())


def written(rows):
    return "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":"), sort_keys=True) for r in rows) + "\n]\n"


if __name__ == "__main__":
    main(sys.argv[1], "--write" in sys.argv)
