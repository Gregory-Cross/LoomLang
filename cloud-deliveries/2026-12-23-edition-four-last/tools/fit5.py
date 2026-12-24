"""fit5.py TREE : the example of patch 5 beside the one that the packages bring: number 15 in place of 14. Run in a tree on which patch 5
without examples/README.md, catalogue.json and run.py is applied."""
import hashlib, json, sys
from pathlib import Path
E = Path(sys.argv[1]) / "examples"
def put(name, pairs):
    p = E / name; t = p.read_bytes().decode()
    for a, b, n in pairs: assert t.count(a) == n, (name, a, t.count(a)); t = t.replace(a, b)
    p.write_bytes(t.encode())
if (E / "14-divisible-by-three").exists(): (E / "14-divisible-by-three").rename(E / "15-divisible-by-three")
put("15-divisible-by-three/README.md", [("14-divisible-by-three", "15-divisible-by-three", 1)])
a = '"aa6cdbed8dde58670b601453730414d00f522482dab17a642eae127fec37989c"\n  }\n]'
put("catalogue.json", [(a, a[:-2] + ''',
  {
    "name": "15-divisible-by-three",
    "kind": "value",
    "program_sha256": "548d88d1e5240f223cdc0b11fe3f65e1b45dfb5d2cf3b67a1db623f727f74e99",
    "answers_sha256": "86a6cac8ea741e421241070be8f9b5d0fed67a1bbdd26660755f066b707bef94",
    "profile": "a4-pair"
  }
]''', 1)])
cat = hashlib.sha256((E / "catalogue.json").read_bytes()).hexdigest()
for r in json.loads((E / "catalogue.json").read_bytes()):
    for k, f in (("program_sha256", "program.json"), ("answers_sha256", "answers.json")): assert hashlib.sha256((E / r["name"] / f).read_bytes()).hexdigest() == r[k], r["name"]
put("run.py", [("5120a34ed759a4d80b2ee9fbf2c93b2fe481eafdebe836e23c563625ba2367ae", cat, 1), ("def make_start(t, kind, x):", "def make_start(t, kind, x, profile='a3b-pair'):", 1), ("'profile':'a3b-pair'}", "'profile':profile}", 1),
    ("make_start(t,row['kind'],x)", "make_start(t,row['kind'],x,row.get('profile','a3b-pair'))", 2)])
row = "| [14-changing-table](14-changing-table/README.md) | a table with changes and reads at any place, kept as a tree with four branches at each fork |\n"
put("README.md", [("It runs 14 programs with two inputs each and prints 28 lines", "It runs 15 programs with two inputs each and prints 30 lines", 1), (row, row + "| [15-divisible-by-three](15-divisible-by-three/README.md) | a machine with three states that call each other, in edition 4 |\n", 1), ("except 07 and 14.", "except 07, 14 and 15.", 1)])
