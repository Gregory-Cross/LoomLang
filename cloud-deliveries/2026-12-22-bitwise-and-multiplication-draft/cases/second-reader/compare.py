"""The second reader's answers against checks.json. Run: python3 -B compare.py

reader2.py was written by another agent from the pages and the bare starts alone, after checks.json was committed and without sight of it.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
two = json.loads((HERE / "answers.json").read_text(encoding="utf-8"))
one = json.loads((HERE.parent / "checks.json").read_text(encoding="utf-8"))["examples"]
assert set(one) == set(two)


def pieces(s):
    if s["kind"] == "set":
        return [[m, m] for m in s["members"]]
    return ([[s["point"]] * 2] if s["kind"] == "point-interval" else []) + [[s["lower"], s["upper"]]]


labels = sets = quotes = 0
for name, a in one.items():
    b, last = two[name], a["last"]
    assert all(a[k] == b[k] for k in ("outcome", "paid", "linked", "result")), name
    if "request" in last:                              # none before a quote. There the second reader shows the event before
        assert [last["request"], last["deficits"]] == [b["request"], b["deficits"]], name
        quotes += 1
    if "D" in last:
        assert [pieces(last["S"]), last["D"]] == [b["S"], b["D"]], name
        sets += 1
    if last["phase"] != b["phase"]:                    # stopped after its Commit: the second reader says HostStop, E3-e keeps Commit
        assert name.endswith("stop-commit"), name
        labels += 1
print(len(one), "outcomes, payments, samples and results,", quotes, "requests and deficits and", sets, "pairs S and D agree.", labels, "labels differ, as explained above.")
