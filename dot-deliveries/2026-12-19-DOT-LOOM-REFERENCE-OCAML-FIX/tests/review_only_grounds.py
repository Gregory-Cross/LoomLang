"""Source-bound controls for the separately unbound F2 and documentation-only F3.
No OCaml target runs. This is a desk test and a replay prerequisite check.
"""
import hashlib
import json
from pathlib import Path
import sys

repo = Path(sys.argv[1]).resolve()
d = Path(__file__).resolve().parents[1]
ocaml = repo / "reference/ocaml"
source = (ocaml / "src/program.ml").read_bytes()
proposal = (d / "review-only/F2/postimage/reference/ocaml/src/program.ml").read_bytes()
old = b'    prerr_endline ("program: " ^ m);'
new = b'''    (try prerr_endline ("program: " ^ m)
     with Sys_error _ when !strict_output -> raise Delivery);'''
assert source.count(old) == 1 and proposal == source.replace(old, new, 1)
assert source.index(b"strict_output := e3 written.profile;") < source.index(b'then fail "argv[1]"')
assert b'  with Malformed m ->\n' + old + b'\n    exit 2' in source
assert b'  with Malformed m ->\n' + new + b'\n    exit 2' in proposal
driver = (ocaml / "src/driver.ml").read_bytes()
assert b"| Program.Delivery -> failed_exit 3" in driver
assert b"| _ when Program.sending_strictly () -> failed_exit 5" in driver
readsites = json.loads((ocaml / "src/program-sites.json").read_bytes())
assert hashlib.sha256(source).hexdigest() == readsites["source_sha256"]
assert hashlib.sha256(proposal).hexdigest() != readsites["source_sha256"]
begin = source.index(old)
end = begin + len(old)
rows = [row["id"] for row in readsites["sites"] if row["end"] > begin]
assert rows == [1659, 1660]
print(f"F2 candidate alters only malformed send exception classification; affected read-site IDs: {rows}")
print("Legacy strict send Sys_error -> exit 5; candidate -> exit 3. Healthy diagnostic and legacy non-E3 route unchanged by source.")
print("Source identities intentionally not renewed: candidate is NOT apply-ready; no native result")
assert b"analysis as a live primitive operand" in source
assert b'| occurrence, Case_of _ -> Some (missing "analysis"' in source
assert b'| [], { first = None; _ } -> Enter' in source
assert b'| [], { first = Some diagnostic; _ } -> Unsettled diagnostic' in source
notes = (ocaml / "PROGRAM-INPUT.md").read_text(encoding="utf-8")
assert "It cannot be reached with an analysis on this profile" in notes
assert "not a second report or priority rule" in notes
print("F3 documentation describes existing dominance; no OCaml change is in the primary diff")
