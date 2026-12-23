"""Check the independently frozen G28 predictions against a supplied record."""
import json, sys
from pathlib import Path
raw=Path(sys.argv[1]).read_bytes()
assert raw.endswith(b"\n")
rows=[json.loads(r) for r in raw.splitlines()]
assert len(rows)==5 and [r["kind"] for r in rows]==["private-event"]*4+["public-projection"]
events=rows[:4]
assert [r["site"] for r in events]==["d.entry","d.n2","d.n1","d.n0"]
assert [r["event_debit"] for r in events]==[[1,0],[1,0],[4,2],[3,2]]
assert [r["committed_prefix_after"] for r in events]==[1,2,3,4]
assert all(r["phase"]=="Commit" for r in events)
assert events[-1]["committed_pair"]==[9,4] and events[-1]["settled"]==[11,6]
assert rows[-1]["projection"]["result"]=="a.0(a.1(2))"
print("PASS: four paid events, debit (9,4), settled (11,6), result a.0(a.1(2))")
