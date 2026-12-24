"""Puts into TREE's a4_set.json what compiled programs say of the documents of docs/.   python3 compiled.py TREE REPORT.json
REPORT.json is what development/a4_set.py wrote into its new folder, run on TREE after add.py (it ends with exit 1 then, since the list lacks the documents). Rows of older documents stay as they are;
if the report differs there, or says DIFFERENT, no image or incomplete of a document, or that the writer of the text broke off, nothing is written and it is said."""
import json, sys
from pathlib import Path
P = Path(sys.argv[1]) / "compiler/m2/development/a4_set.json"; T = Path(sys.argv[1]) / "compiler/m2/editions/E4/tests"; report = json.load(open(sys.argv[2], encoding="utf-8"))
new = [l.split("\t")[0] for l in (T / "SET.tsv").read_text(encoding="utf-8").splitlines()[1:] if l.split("\t")[3].startswith("M.")]
lines = P.read_bytes().decode().split("\n"); assert lines[0] == "{" and lines[-2:] == ["}", ""]
old = {n: l.rstrip(",") for l in lines[1:-2] for n in json.loads("{" + l.rstrip(",") + "}") if n not in new}; known = json.loads("{" + ",".join(old.values()) + "}")
bad = [(n, report.get(n, "four matches")) for n in known if report.get(n) != known[n]] + [(n, v) for n, v in report.items() if n not in known and (n not in new or any(k not in ("refused", "only reported", "match") or "broke off" in w for k, w in v))]
if bad: print(*bad, sep="\n"); sys.exit("nothing written")
rows = [*old.values(), *(f"{json.dumps(n, ensure_ascii=False)}:{json.dumps(report[n], ensure_ascii=False)}" for n in new if n in report)]
P.write_bytes(("{\n" + ",\n".join(rows) + "\n}\n").encode()); print(len(old), "older rows,", len(rows) - len(old), "of the new documents,", len(new) - (len(rows) - len(old)), "new documents are four matches")
