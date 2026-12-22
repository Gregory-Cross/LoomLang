"""Compact inspection tables for the frozen campaign, no new runs."""
import csv,json
from pathlib import Path
p=Path("campaign")
rows=[json.loads(s) for s in (p/"DETAIL.jsonl").read_text().splitlines()]
def cell(ch,w):
    if not ch:return "-"
    val=w["path"]
    path=".".join(str(x) for x in val[0]) if type(val[0]) is list else str(val[0])
    return f'{ch} {w["id"]} W{w["W"]}/C{w["C"]} {w["observer"]} [{path}]'+(" "+w["witness"] if "witness" in w else "")
def first(h,allowed):
    q=next(((ch,w) for ch,w in h.items() if ch in allowed),("",None))
    return cell(*q)
with (p/"EARLIEST.tsv").open("w",newline="") as f:
    w=csv.writer(f,delimiter="\t",lineterminator="\n")
    w.writerow(["variant","mode","fixed first any","fixed first ordinary","fixed first purchases incl linked","paper first any","paper first ordinary","paper first purchased-or-document"])
    for r in rows:
        fs,ps=(r["first"][key] for key in ("fixed","paper"))
        w.writerow([r["id"],r["intent"],first(fs,"OXDMP"),first(fs,"O"),first(fs,"OX"),first(ps,"OXDMP"),first(ps,"O"),first(ps,"OXD")])
