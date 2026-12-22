"""Index individual modal mentions against the already-frozen line census."""
from pathlib import Path
import re,json,hashlib
p=Path(__file__).resolve().parent
sources={"E3":p.parent/"inputs/compiler/m2/editions/E3/EDITION.md",
         "PI":p.parent/"inputs/reference/ocaml/PROGRAM-INPUT.md"}
original=json.loads((p/"SOURCE-CENSUS.json").read_text())
pattern=re.compile(r"\b(?:must|only|exactly|at most|no)\b",re.I)
result=[]
for x in original:
    text=sources[x["source"]].read_text().splitlines()[x["line"]-1]
    assert hashlib.sha256(text.encode()).hexdigest()==x["line_sha256"]
    for match in pattern.finditer(text):
        result.append(dict(source=x["source"],line=x["line"],character=match.start()+1,
                           marker=match.group(),standing=x["standing"],line_sha256=x["line_sha256"]))
(p/"MODAL-INDEX.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(len(result),"exact requested modal mentions indexed on",len({(x["source"],x["line"]) for x in result}),"source lines")
