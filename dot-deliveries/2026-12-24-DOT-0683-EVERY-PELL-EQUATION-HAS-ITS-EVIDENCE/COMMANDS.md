# Commands (own Linux computer, author evidence)

Use the exact public card inputs (individually SHA-256 checked; 719
including the authorized manifest closure). The named input base is
e2c7b8b8788e181c22b5c64bac4867cfd2c03094. The joined draft patch
inputs are at f1b422fe19b5f85da175ba1bb243521b67b140eb.
Use Lean 4.34.0 core only, Python 3.12.16; no third-party math library.
No scripts of the other author were executed: a small author build
walker compiles only exact public modules. No command writes to a
repository.

Let WORK be a new scratch directory outside INPUT and let LOCK name
the shared exclusive slot. Copy the packet's lean/ sources into WORK/lean,
and the two GraphE*.json files into WORK/delivery. Freeze and check
source hashes. Extract the added new files from the card-bound patches:

    python -B extract.py INPUT WORK > PATCH-EXTRACT.replay.json

Compare this ledger against PATCH-EXTRACT.json. Only the dependencies
of the named modules are built; the extract has unrelated patch
additions too, unused. The E3 theorem uses Shelf.Pell.Least directly
from the hash-bound base, with no E3 patch required.

    python -B build.py WORK INPUT LEAN LOCK Shelf.Pell.Least
    python -B build.py WORK INPUT LEAN LOCK Evidence683 AcceptedE3683
    python -B build.py WORK INPUT LEAN LOCK Size683

If REPORT confirms E4, the draft acceptance closure and final join:

    python -B build.py WORK INPUT LEAN LOCK Shelf4.Pell.Acceptance AcceptedE4683

Every heavy compiler run is serialized with flock -w 600, one Lean
thread (-j1), -s65536, 8 GiB virtual memory cap, CPU180 sec, wall240 sec
per base module. Subsequent smaller author modules used CPU120 sec,
wall150 sec. The output log lists every exact source/object hash.
A failed invocation is not success; failed drafts/logs are retained.
The object files are build evidence, not canonical public artifacts,
so only source and hashes are delivered.

For the graph identity check, build the existing targeted reader
Shelf.Pell.ShelfAudit, then from WORK/delivery under the same lock:

    LEAN_PATH=WORK/olean LEAN -j1 -s65536 WORK/lean/GraphE3683.lean

E4 draft analogous: first build LoomE4.Decode, run GraphE4683.lean
from WORK/delivery. These use the bound public reader with its full
program representation comparison, so are runtime representation
checks, not new kernel theorems about the JSON loader.

Independent finite integer enumeration, under lock, 1 GiB virtual
memory and CPU/wall 30s:

    python -B enumerate.py > ENUMERATION.replay.json

Expect 969 nonsquares, independently agreeing row/inverse cycle and
convergent checks; longest L=60 at 919 and 991. Compare the full
ENUMERATION.json output (deterministic exact integers). Initial
independent coefficient reconstruction failure is recorded, not a
false pass; the corrected R1 script is the final one.
No installed evaluator, native run, Windows, malformed evidence or
fault/limit probe was requested or executed.
