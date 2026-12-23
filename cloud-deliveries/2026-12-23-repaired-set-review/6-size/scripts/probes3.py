"""probes.py S OUTFOLDER : faults of this reader, each aimed at one document that loses nothing when it is taken away. Written before the run."""
import json, sys
from pathlib import Path
S, O = Path(sys.argv[1]), Path(sys.argv[2]); O.mkdir(exist_ok=True)
sch = '      let stopped = Option.map (fun cause ->\n        let stop = host_stop definition occurrence visit true cause in'
bd = 'else (let _loom_ord5_180649_0 = ((if (((left) < (right))) then 0 else 2)) in'
P = [
 ("cut-of-work-in-sub-much-wider", "the possible widths of a sub that is wider by three or more begin at one", [("    else Either (a - 1, a)", "    else if a > b + 2 then Range (1, a) else Either (a - 1, a)")]),
 ("cut-of-work-in-sub-one-wider", "the possible widths of a sub that is wider by one are the two highest", [("    else if (((a) = (b + 1))) then Range (1, a)", "    else if (((a) = (b + 1))) then Either (max 1 (a - 1), a)")]),
 ("cut-of-work-in-sub-smaller", "the possible widths of a sub that is narrower go up to the width of the first number", [("    if (((a) < (b))) then Range (1, 1)", "    if (((a) < (b))) then Range (1, a)")]),
 ("a-rejected-head-leaves-no-binding", "the variables of a head that failed at its second argument stay", None),
]
for n, (doc, title, edits, *f) in enumerate(P, 1):
    if not edits: continue
    f = f[0] if f else "program.ml"; t = (S/"ref-decided-src"/f).read_bytes().decode()
    for a, b in edits:
        if a == b: continue
        assert t.count(a) == 1, (doc, t.count(a), a[:70]); t = t.replace(a, b)
    json.dump(dict(key="T%02d" % n, side="evaluator", names="decided", title=title, given=["probe/"+doc], texts={f: t}), open(O/("evaluator-T%02d.json" % n), "w"))
