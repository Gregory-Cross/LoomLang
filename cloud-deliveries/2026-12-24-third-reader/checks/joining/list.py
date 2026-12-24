"""LIST.md from plan.json and the trees that apply.py printed with every yes."""
import json, sys
from pathlib import Path
D, LOG = Path(sys.argv[1]), Path(sys.argv[2]).read_text()
p = json.loads((D/"plan.json").read_text()); t = {}
for l in LOG.splitlines():
    w = l.split()
    if len(w) > 1 and len(w[0]) == 40: t[w[1].rstrip(",")] = w[0]
Q = {"a": "May the pages say that there are two editions? Only on the day of the freeze, not before", "b": "May five more programs go on the shelf (16 to 20)?", "c": "May the shelf be ordered by what a visitor wants to see?", "d": "May there be a page to check one's own shortest walk?",
     "e": "May the page on writing give two comparisons to copy?", "f": "May a page say what edition 4 is good for?", "g": "May visitors be told how to compile on Linux, as a trial?", "h": "May a visitor's run cost a hundred times more?", "i": "May a page explain what \"proved\" means?",
     "j": "May the pages of the programs lead to their theorems?", "k": "May program 21 go on the shelf: how many colours a map needs?", "l": "May program 22 go on the shelf: do two circuits always say the same?", "m": "May visitors be told how to repeat the run on 42 points?",
     "n": "May the page in the browser run edition 4 too?", "o": "May the pages advise to begin with edition 4?"}
was = {"k": "j", "l": "k", "m": "l", "n": "none, INSTALL step 2", "o": "--begin-with-4"}
SER = {1: "–"}; 
def seen(folder, n):
    x = n if folder == "owner" else int(n[:2])
    if folder == "series":
        if x <= 12: return "read before (after-the-freeze, last-reader)"
        if x <= 16: return "last-reader wrote it, read here"
        if x <= 18: return "written by the reader of 13 and 16, read here"
        return "read here; the fitting by a second reader"
    if n in ("b-five-programs", "j-way-to-the-proofs"): return "read before; one mend by a reader, read here"
    if n[:3] == "n-9" or n[:2] == "nf": return "written by the reader of n-6, read here"
    if n[0] in "abcdefghi" and n != "i-2-proved-page" or n[0] == "j": return "read before; last-reader's words read here"
    if n[:3] in ("n-1", "n-2", "n-3", "n-4", "n-5"): return "read before (second-lines)"
    if n[:3] in ("n-6", "n-8") or n[0] == "o": return "read here"
    return "read here; the fitting by a second reader"
out = ["# The one list", "", "Made from `plan.json` by a script; `apply.py` reads the same file. PROPOSED; nothing is installed.", "",
  "It begins on main at `" + p["main"][:8] + "` with the eight patches of last-lines-four, `e3/01` to `e3/05` of proofs-joined and the freeze of edition 4. *Tree*: `git rev-parse HEAD^{tree}` after the patch, on the stand-in for the freeze, with a yes to all. After the real freeze the trees are others; `apply.py` then compares file by file.", "",
  "## The series: no question of the owner's", "", "| | Patch | SHA-256 | Needs | Tree after it | Who has seen it |", "|---:|---|---|---|---|---|"]
need = {13: "12", 14: "07", 15: "12, 14", 16: "08, 10, 11", 17: "13", 18: "16", 19: "15", 20: "12, 19"}
for i, r in enumerate(p["series"], 1):
    out.append(f"| {i} | `series/{r['patch']}` | `{r['sha256']}` | {need.get(i, 'the one before' if i > 1 else 'the base')} | `{t[r['patch']]}` | {seen('series', r['patch'])} |")
out += ["", "## The owner's questions", "", "| Letter | Question | Needs | Letter until now |", "|---|---|---|---|"]
for x, w in p["letters"].items(): out.append(f"| **{x}** | {Q[x]} | {', '.join(p['needs'].get(x, '')) or '–'} | {was.get(x, x)} |")
out += ["", "## The patches that hang on them, in this order", "", "*With* and *without*: the letters that must be there, or must not. The script chooses by itself.", "", "| | Patch | SHA-256 | With | Without | Tree after it | Who has seen it |", "|---:|---|---|---|---|---|---|"]
for i, r in enumerate(p["owner"], 1 + len(p["series"])):
    out.append(f"| {i} | `owner/{r['patch']}` | `{r['sha256']}` | {', '.join(r['with'])} | {', '.join(r['without']) or '–'} | {'`' + t[r['patch']] + '`' if r['patch'] in t else 'not used when all are yes'} | {seen('owner', r['patch'])} |")
out += ["", f"All {len(p['marks'])} choices that the needs allow were applied; `plan.json` holds what the pages must be after each."]
(D/"LIST.md").write_text("\n".join(out) + "\n")
