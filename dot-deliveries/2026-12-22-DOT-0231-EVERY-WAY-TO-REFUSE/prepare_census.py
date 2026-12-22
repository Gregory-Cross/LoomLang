"""Source-only census, deliberately before case development or implementation review."""
from pathlib import Path
import re,json,hashlib
p=Path(__file__).resolve().parent
sources={"E3":p.parent/"inputs/compiler/m2/editions/E3/EDITION.md",
         "PI":p.parent/"inputs/reference/ocaml/PROGRAM-INPUT.md"}
mark=re.compile(r"\b(?:must|only|exactly|at most|no|none|never|require(?:d|s)?|reject(?:s)?|refus(?:e|es|al)|omit|cannot|may not|must not|limit(?:s)?|bound(?:s)?)\b",re.I)
rows=[]
for name,path in sources.items():
    section=""
    for i,line in enumerate(path.read_text().splitlines(),1):
        if line.startswith("#"): section=line.lstrip("# ")
        if not line.strip(): continue
        tags=sorted(set(x.lower() for x in mark.findall(line)))
        # Every nonblank source line is retained in the census, not just keyword hits.
        if name=="E3":
            cls="admission" if 5<=i<=16 or 73<=i<=113 or i==120 else "downstream/standing"
        else:
            cls="shared-reader" if 10<=i<=34 else "legacy/route-specific" if i<112 or 154<=i<=212 else "E3-specialization" if 112<=i<=129 else "execution/standing"
        rows.append({"source":name,"line":i,"section":section,"standing":cls,
            "keywords":tags,"line_sha256":hashlib.sha256(line.encode()).hexdigest()})
(p/"SOURCE-CENSUS.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
print(len(rows),"nonblank lines;",sum(bool(r["keywords"]) for r in rows),"keyword-bearing lines.",
      sum(len(r["keywords"]) for r in rows),"distinct-keyword-per-line marks")
