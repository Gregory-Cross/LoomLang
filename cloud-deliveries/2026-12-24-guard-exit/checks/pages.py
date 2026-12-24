"""pages.py LAST OUT ROWS : INSTALL.md, DAY.md and FREEZE.md of last-lines-four for the second form, each change as an old and a new text. ROWS: what fold.py printed"""
import sys
from pathlib import Path
L, O, rows = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]).read_text()
def page(name, *pairs):
    t = (L / name).read_bytes().decode()
    for a, b in pairs: assert t.count(a) == 1, (name, t.count(a), a); t = t.replace(a, b)
    (O / name).write_bytes(t.encode())
old = (L / "INSTALL.md").read_text(encoding="utf-8"); at = old.index("| `1-evaluator` | `8be"); table = old[at:old.index("\n\n", at) + 1]
page("INSTALL.md",
 ("PROPOSED. Nothing here is installed. This page takes the place of the INSTALL.md of `edition-four-final`.", "PROPOSED. Nothing here is installed. **Only if the owner says yes to exit 3 at the limit on open calls.** Else the page of `last-lines-four` holds. The two differ in what [CHANGE-OVER.md](CHANGE-OVER.md) lists."),
 ("claude/cloud-2026-12-24-last-lines-four'\n", "claude/cloud-2026-12-24-guard-exit'\n"), ("cloud-deliveries/2026-12-24-last-lines-four'\n", "cloud-deliveries/2026-12-24-guard-exit'\n"),
 (table, rows),
 ("20 times each, both observers | the launcher | exit 0 each time, a stop only above.", "20 times each, both observers | the launcher | a stop only above. Exit 0 each time for the start of edition 3. An a4-pair image has exit 3 above, with `m1 child: stack guard`."))
page("DAY.md", ("a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d", sys.argv[4]),
 ("**The row on `L`**, for", "**The row on the exit**, in the same commit, after \"How a run is judged, third rule\", with its record's name in the last cell (block 8 then shows 2 insertions): `| **SOURCE · The exit at the limit on open calls.** In edition 4 a compiled program that meets its limit on open calls ends as at any other limit: neither with 0 nor with 2. `[decided]` See E4-e of edition 4. | ... |`\n\n**The row on `L`**, for"))
page("FREEZE.md", ("so has every run with an exit other than 0 and 2, also where a refusal is due (E4-f);", "so has every run with an exit other than 0 and 2, also where a refusal is due (E4-f); a compiled program at its limit on open calls takes neither exit 0 nor exit 2 (E4-e);"))
