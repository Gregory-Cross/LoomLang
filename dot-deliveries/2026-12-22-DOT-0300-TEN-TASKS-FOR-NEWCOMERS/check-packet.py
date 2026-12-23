"""Structural checklist only, not independent content approval."""
import pathlib,re,sys
d=pathlib.Path(sys.argv[1])
s=(d/"TASKS.md").read_text()
parts=re.split(r"^## ([EWK]\d\d) — ",s,flags=re.M)
assert len(parts)==21
ids=parts[1::2]; tasks=parts[2::2]
assert len(set(ids))==10
assert [x[0] for x in ids]==list("EEEEWWWWKK")
for name,t in zip(ids,tasks):
    assert t.count(" ```")==0
    assert t.count("\n```")==2
    assert "7bae139e15a710fc57c1136afbb8a795c8b267cc" in t
    assert "**Deliver / review:**" in t
    assert "**SOURCE:**" in t and "**Purpose (PROPOSED).**" in t
    assert "contributions/first-tasks/" in t
assert sum("no coding" in t.splitlines()[0] for t in tasks)>=2
assert "JavaScript" in tasks[4] and "Rust" in tasks[5]
assert "visualization" in tasks[6] and "pure mathematics" in tasks[2]
n=len((d/"CONTRIBUTING-DRAFT.md").read_text().splitlines())
assert n<=60
print("10/10 packet structures, 4 evenings / 4 weekends / 2 weeks; two toy hosts, visualization and pure math; contributor page",n,"lines.")
