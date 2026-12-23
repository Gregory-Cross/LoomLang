"""python3 fifty.py FIRST.json SECOND.json PLANTED.json PLANTED2.json PLANTED3.json OUT.json STARTS.json
The fifty starts that see most: first until four of them see each planted fault, then those with the rarest happenings. OUT has the form of
compiler/m2/development/a1_rules.json: name, start, frames, jumps and the SHA-256 of both streams, all from the evaluator."""
import collections, hashlib, json, sys
import rig
from facts import facts

first, second, p1, p2, p3 = [json.load(open(x)) for x in sys.argv[1:6]]
starts = first + second
sees = collections.defaultdict(set)
for table, shift in ((p1, 0), (p2, len(first)), (p3, 0)):
    for name, r in table.items():
        if r["number"] and r["number"] not in (15, 16, 17, 19):  # no image, or no stream
            for i in r["by"]:
                sees[i + shift].add(f"plant {r['number']}")
rows = []
for i, d in enumerate(starts):
    if "\u2028" in json.dumps(d, ensure_ascii=False):
        continue  # a1_case.lines splits text there, inside a record (finding T1 of REPORT.md)
    refs = {o: rig.reference(rig.raw(d), o) for o in rig.OBSERVERS}
    if any(r[0] for r in refs.values()) or b'"pre-entry"' in refs["linked-exact"][1][:3000] or rig.compare(rig.raw(d), modes=rig.MODES[:1])[0]:
        continue
    c, chosen, wrong = facts(d, refs["ordinary"][1])
    assert not wrong
    marks = set(c) | {f"{k} x{2**n}" for k, v in c.items() for n in range(1, 7) if v >= 2**n and k != "events"} | {f"rule {k}" for _, k, _ in chosen}
    rows.append(dict(i=i, d=d, marks=marks, c=c, refs=refs, theme=d["start"].rsplit("-", 1)[0], long=len(rig.raw(d))))
met, out = collections.Counter(), []
often = collections.Counter(m for r in rows for m in r["marks"])
while len(out) < 50:
    want = {f"plant {n}" for n in range(1, 25)}
    # small programs count more, and each theme comes once before any comes a third time
    score = lambda r: ((sum(met[m] < 4 for m in sees[r["i"]] if m in want) + 3 * (not met[r["theme"]])) / r["long"], sum(1 / often[m] for m in r["marks"] if met[m] < 2) / r["long"])
    r = max(rows, key=score)
    rows.remove(r); out.append(r); met.update(r["marks"]); met.update(sees[r["i"]]); met[r["theme"]] += 1
print("each planted fault is seen by", {k: v for k, v in sorted(met.items()) if k.startswith("plant")})
made = []
for r in out:
    streams = {o: dict(lines=t[1].count(b"\n"), sha256=hashlib.sha256(t[1]).hexdigest()) for o, t in r["refs"].items()}
    made.append(dict(name=r["d"]["start"], frames=r["c"]["frames"], jumps=r["c"].get("jump, any body", 0), start=r["d"], streams=streams))
made.sort(key=lambda r: r["name"])
assert len({r["name"] for r in made}) == 50
open(sys.argv[6], "w").write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in made) + "\n]\n")
json.dump([r["start"] for r in made], open(sys.argv[7], "w"), ensure_ascii=False)
print(len(made), "starts,", sum(len(x["marks"]) for x in out), "marks,", collections.Counter(r["name"].rsplit("-", 1)[0] for r in made))
