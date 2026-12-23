"""LIST.md out of KEEP-ALL.   python3 -B list.py FOLDER"""
import json, sys
from pathlib import Path
F = Path(sys.argv[1]); cut = lambda s, n=70: s if len(s) <= n else s[:n] + "..."
esc = lambda s: s.replace("|", "\\|").replace("\n", " ")
out = ["# Documents worth keeping as tests of edition 3", "",
 "Made by `list.py` from KEEP-ALL-*.jsonl, which has each whole document, the full answer and the SHA-256 of both observers' output. Every line was measured on the reference evaluator here.",
 "W and C are what is paid, paid is the number of paid events. A place is definition.site, visit.", "", "| Card | Name | Ending | Result, message or cause | W | C | Paid | Place and point |", "|---|---|---|---|---:|---:|---:|---|"]
for f in sorted(F.glob("KEEP-ALL-*.jsonl")):
    for l in open(f, encoding="utf-8"):
        a = json.loads(l); r = a.get("message") or (a.get("report") and (a["report"].get("cause") or json.dumps(a["report"]))) or ("" if a.get("result") is None else a["result"] if isinstance(a["result"], str) else json.dumps(a["result"], ensure_ascii=False))
        p = a.get("place"); p = "%s.%s, %d%s" % (*p, " " + a["point"] if "point" in a else "") if p else ""
        out.append("| " + " | ".join(esc(str(x)) for x in (a["card"], a["name"], a["ending"], cut(r, 110), a.get("W", ""), a.get("C", ""), a.get("paid", ""), p)) + " |")
(F / "LIST.md").write_text("\n".join(out) + "\n", encoding="utf-8")
