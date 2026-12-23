"""Writes one more row for a1_deep.json: the entry waits too, in a tuple and in a sum, and it calls two definitions, one after the other.
python3 deep_row.py FILE     FILE is changed in place; the streams are the evaluator's."""
import hashlib, json, sys
import limit, made, rig
defs = dict(main=(["x"], ("tuple", ("leaf", "x", 0, 1), ("add", ("go", "x"), 1))), leaf=(["x", "y", "z"], ("let", "a", "x", ("let", "b", "a", "b"))),
            go=(["x"], ("if0", "x", 0, ("add", ("go", ("sub", "x", 1)), 1))))
start, tails = made.start(defs, 68, "entrywaits")
start.update(batch="HD", start="entrywaits68")
text = {o: rig.reference(rig.raw(start), o)[1] for o in rig.OBSERVERS}
row = dict(frames=limit.levels(text["ordinary"], tails)[0], limit=1000, name="the entry waits too", start=start, streams={o: hashlib.sha256(t).hexdigest() for o, t in sorted(text.items())})
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
assert s.endswith("}\n]\n")
open(p, "w", encoding="utf-8").write(s[:-3] + ",\n" + json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n]\n")
print(row["frames"], len(text["ordinary"]))
