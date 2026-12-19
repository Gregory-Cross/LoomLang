"""Pinned source/fixture desk checks. This does not run an OCaml subject."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

repo = Path(sys.argv[1]).resolve()
pin = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
assert pin == "59ef6266349dd11985c4d234f4d8b16f2762df45"
sys.path.insert(0, str(repo / "compiler"))
import frames_oracle as frame
import meter_oracle as meter
import natural_oracle as decimal

src = repo / "compiler/src"
table_source = src / "meter.ml"
table = meter.price_table(table_source)
# A separate transcription of the historical reviewed METER.md rows.
assert table["sub"] == ("Sum_parts", "Left_part", "Zero", "Max_part")
found = list(json.loads(line) for line in
             (repo / "compiler/fixtures/meter/cases.jsonl").read_text().splitlines())
case = next(row for row in found if row["id"] == "arithmetic.sub-floor.exact")
assert case["steps"] == [["sub", "2", "5"]]
with TemporaryDirectory() as tmp:
    before = table_source.read_bytes()
    needle = b"Sub_row,        (Sum_parts, Left_part,      Zero, Max_part);"
    assert before.count(needle) == 1
    changed = Path(tmp) / "meter-row-only.txt"
    changed.write_bytes(before.replace(needle, needle.replace(b"Left_part", b"Max_part")))
    alternate = meter.price_table(changed)
    assert {k for k in table if table[k] != alternate[k]} == {"sub"}

base_row, _, base_trace = meter.model(table, case)
wrong_row, _, wrong_trace = meter.model(alternate, case)
assert base_row[2] == "10" and wrong_row[2] == "11"
assert base_trace["steps"][0]["status"] == wrong_trace["steps"][0]["status"] == "paid"
# The mutated table is not supported by the independent fixed-budget anchor.
_, _, wrong_fixed = meter.model(alternate, dict(case, funding="one-less"))
assert wrong_fixed["budget"] == 10
assert wrong_fixed["steps"][0]["status"] == "fuel.insufficient"
assert meter.prepare(table, ["sub", "0", "2"])[0].components == (3, 1, 0, 2)
assert meter.prepare(alternate, ["sub", "0", "2"])[0].components == (3, 2, 0, 2)

paper = {r["id"]: r for r in map(json.loads,
        (repo / "compiler/fixtures/driver/cases.jsonl").read_text().splitlines())}
paid = paper["paper.R-sub-floor"]
short = paper["paper.F-sub-one-less"]
assert paid["expected"]["balance"] == ["13", "13", "0"]
assert short["expected"]["balance"] == ["12", "3", "9"]
assert short["expected"]["invoice"] == dict(A="5", R="2", T="0", W="3", total="10")
print("C01: same-source exact budget moved 10 to 11 and both oracle cases paid;"
      " held-fixed 10 refuses the hypothetical row; fixed driver anchors present")

# Read the exact Value probe criterion before testing its observational shape.
value_probe = (src / "value_probe.ml").read_text()
intern_case = value_probe.split('| "intern" ->', 1)[1].split('| "snapshot" ->', 1)[0]
assert "relation a b" in intern_case and "interned_count" in intern_case
assert not re.search(r"==|!=", intern_case)
assert "| Some existing -> existing" in (src / "value.ml").read_text()
values_expected = {k: v for k, v in (line.split("\t", 1) for line in
                   (repo / "compiler/fixtures/values/expected.tsv").read_text().splitlines())}
assert values_expected["intern.padded"] == "true 2 2"

@dataclass(frozen=True)
class Node:
    natural: int

node = Node(7)
detached_equal = Node(7)
def receipt(left, right):
    return f"{str(left == right).lower()} 2 2"

assert receipt(node, node) == receipt(node, detached_equal) == "true 2 2"
assert node is not detached_equal
print("C02: same extensional result and inventory cannot distinguish same vs distinct object;"
      " source returns existing physical node")

# Common unary call, structural prices only. The normative hand proof is separate.
source = "def main[x]=f[x] def f[y]=y"
for fuel in range(5):
    cmd, result = frame.reference({"input": "7", "fuel": str(fuel)}, table, source)
    assert cmd[2] == str(fuel)
    fields = result.split("|")
    if fuel == 4:
        assert fields[:2] == ["returned", "N7"] and fields[5] == "4,0"
    else:
        assert fields[:2] == ["fuel.insufficient", ("entry", "variable", "call", "variable")[fuel]]
        assert fields[5] == f"{fuel},0"
        if fuel == 3:
            assert fields[2] == "1:[]@26"
print("Common-domain structural prefix: W=0,1,2,3 stops at entry, caller read, call, callee read;"
      " W=4 returns 7 in the desk model")

# Ordinary independent decimal expectations. OCaml source is not executed here.
base = 1 << 30
natural = [
    ("bits", "0000", "-", "0"),
    ("add", str(base - 1), "1", "1073741824"),
    ("sub", str(base), "1", "1073741823"),
    ("sub", "2", "5", "0"),
    ("mul", str(base - 1), str(base - 1), "1152921502459363329"),
    ("mul", "0", str(base - 1), "0"),
]
for op, x, y, expected in natural:
    assert decimal.answer(op, x, y) == expected
print("Six decimal desk vectors passed; native natural probe NOT RUN")

fixtures = repo / "compiler/fixtures"
greeting = (fixtures / "greeting.input").read_bytes()
want = b"Hello, " + greeting.strip() + b"!\n"
assert want == (fixtures / "greeting.expected").read_bytes()
assert want != (fixtures / "wrong.expected").read_bytes()
assert all(not line.strip() or line.strip().startswith(b"#")
           for line in (fixtures / "empty.tests").read_bytes().splitlines())
print("Bootstrap smoke fixture predicts PASS, intentional mismatch, zero selection; native NOT RUN")

# Published SHA-256 known-answer vectors only, checked against the host library.
for raw, expected in [
    (b"abc", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"),
    (b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq",
     "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"),
]:
    assert sha256(raw).hexdigest() == expected
print("Two RFC 6234 known answers checked via hashlib; Loom SHA-256 NOT RUN")

# Float check over the reviewed core, not a whole-repository assertion.
names = ("eval", "natural", "meter", "value", "primitives", "sha256", "run_record", "test_runner")
for name in names:
    text = (src / (name + ".ml")).read_text()
    assert not re.search(r"\b(?:Float|float_of_(?:int|string)|int_of_float)\b", text)
print("Eight scoped source units have no scanned float ops; source reading, not whole-program proof")
