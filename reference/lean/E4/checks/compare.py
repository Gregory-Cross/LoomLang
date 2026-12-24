#!/usr/bin/env python3
"""Check 4: `e4run` gives the answers of edition 3 to the documents of edition 3.

It is check 4 of ../../E3 with that folder's 132 documents and stored answers, asked of this folder's program; its arguments are the same.
`later.py` uses it too. So it learns here what a record of the later operations looks like: a division has four rows and forms two
numbers beside its tuple, a left shift of two numbers has two rows, and an interval may have an end that is not written out."""
import importlib.util, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
E3 = HERE.parents[1] / "E3/checks"
RUN = str(HERE.parent / ".lake/build/bin/e4run")
spec = importlib.util.spec_from_file_location("compare3", E3 / "compare.py")
old = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(old)
old_row, old_act = old.row, old.act


def row(e):
    r = old_row(e)
    if r in (["divmod.natural"], ["shl.natural"]):
        return [next(f["e4_price"]["route"] for f in e["fragments"] if f["phase"] == "Quote")]
    return r


def act(e):
    """For a division also its two numbers, each with its name, in the order of the record."""
    a, stage = old_act(e), next((f for f in e["fragments"] if f["phase"] == "Stage"), {})
    if "natural_stages" not in stage:
        return a
    two = stage["natural_stages"]
    assert [p["role"] for p in two] == ["quotient", "remainder"] and stage["slots"] == [p["reference"] for p in two]
    return {"parts": [[p["natural"], p["reference"]] for p in two], **a}


def number(end):
    """An end of an interval: a number, or 2^power + plus - minus, which a left shift refused without a price leaves unwritten."""
    if isinstance(end, dict):
        assert end["power"] <= 100_000, "too large to write out"
        return max(0, 2 ** end["power"] + end["plus"] - end["minus"])
    return end


def ends_of(shape):
    """The least and the greatest member. The page has two kinds; any other is shown by its name, and so as a difference."""
    if shape["kind"] == "set":
        return [shape["members"][0], shape["members"][-1]]
    if shape["kind"] != "interval":
        return [shape["kind"]]
    return [number(shape["lower"]), number(shape["upper"])]


for f in (row, act, ends_of):
    assert hasattr(old, f.__name__)
    setattr(old, f.__name__, f)
globals().update({n: v for n, v in vars(old).items() if not n.startswith("__") and n not in ("HERE", "row", "act", "ends_of")})

if __name__ == "__main__":
    if "--lean" not in sys.argv:
        sys.argv += ["--lean", RUN]
    sys.exit(old.main())
