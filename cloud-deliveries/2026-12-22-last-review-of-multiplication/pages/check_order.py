"""BUILD-ORDER.md: does each path exist, and does each name stand in the file named? usage: check_order.py [--plant]"""
import sys
from pathlib import Path
M=Path("/home/user/LoomLang/compiler/m2"); R=M.parents[1]; F=Path(__file__).resolve().parent.parent/"F"
rows=[(R/"reference/ocaml/src/program.ml",["a3b-pair"]),(R/"reference/ocaml/run.py",["REFERENCE_RECORDS"]),(R/"reference/ocaml/PROGRAM-INPUT.md",[]),
(M/"machine/a2_subject.py",["EDITIONS","PRIMS"]),(M/"machine/a1_emit.py",[]),(M/"machine/calls.py",["REFERENCE_ROWS","A1_ROWS"]),(M/"machine/a2_export.py",["VERSIONS"]),
(M/"machine/arms.py",["PRIMITIVES"]),(M/"machine/choices.py",[]),(M/"machine/a1_bundle.py",["LATER","UNITS","HEADERS"]),(M/"machine/record_units.py",["PRODUCTION_UNITS"]),
(M/"machine/production_profile.py",['"m1_nat"']),(M/"development/twins.py",["UNITS"]),(M/"development/a1_release.py",["no storage","reserve_content"]),
(M/"runtime/a1.h",["op<TUPLE"]),(M/"runtime/a1_runtime.c",["arith(","e->hit","install_content","op>=ADD"]),(M/"runtime/a1_records.c",["labels","evidence","op>=ADD"]),(M/"runtime/a1_order.h",[]),(M/"runtime/m1_nat.c",["m1_nat_decimal","m1_nat_zero"]),
(F/"cases/make_cases.py",["--check"]),(F/"members/render.py",["--check"]),(F/"pages/changes.py",["--check"]),(F/"check-c/compare.py",[]),(F/"check-c/plants.py",[]),(F/"cases/plant_faults.py",[]),(F/"division/DIVISION-PRICE.md",[]),(F/"members/members.json",[]),
(F/"runtime/a4_nat.c",["nat_divmod","nat_size_divmod","a4_price"])]
if "--plant" in sys.argv: rows.append((M/"machine/calls.py",["A4_ROWS"]))
bad=0
for p,names in rows:
    t=p.read_text(encoding="utf8") if p.is_file() else None
    for n in names or [""]:
        ok=t is not None and n in t; bad+=not ok
        print("ok   " if ok else "ABSENT",p.relative_to(R) if R in p.parents else p.relative_to(F),n)
print("absent",bad)
