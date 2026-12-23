"""Own check of pages/CHANGED-SENTENCES.md. Reads the text of the list itself, not changes.py.
usage: check_pages.py [--pages FOLDER]      a copy of the pages with a planted fault must be noticed
1 each old sentence stands exactly once on the page named; its line. 2 which stand in lines that a descriptor of E1-E3 cites.
3 do the literal new texts keep the page a page of one rule: two applied changes don't overlap. 4 the proposed missing sentences stand once."""
import json,re,sys
from pathlib import Path
R=Path("/home/user/LoomLang"); HERE=Path(__file__).resolve().parent
F=HERE.parent/"F/pages/CHANGED-SENTENCES.md"
P=Path(sys.argv[sys.argv.index("--pages")+1]) if "--pages" in sys.argv else R/"docs/spec/evaluator"
cited={}
def walk(x,row,e):
    if isinstance(x,dict):
        if "file" in x and "line" in x: cited.setdefault(Path(x["file"]).name,[]).append((x["line"],x["through"],e+" "+row))
        for v in x.values(): walk(v,row,e)
    elif isinstance(x,list):
        for v in x: walk(v,row,e)
for e in ("E1","E2","E3"):
    d=json.loads((R/"compiler/m2/editions"/e/"descriptor.json").read_text(encoding="utf8"))
    for row,v in d.get("row_sources",{}).items(): walk(v,row,e)
page=None; rows=[]; bad=0
for l in F.read_text(encoding="utf8").split("\n"):
    if m:=re.match(r"## (\S+\.md)$",l): page=m[1]
    elif m:=re.match(r"\*\*(\d+)\.\*\* ",l): rows.append([int(m[1]),page,None,None,None])
    elif l.startswith("- Old: "): rows[-1][2]=l[7:]
    elif l.startswith("- New: "): rows[-1][3:]=["replace",l[7:]]
    elif l.startswith("- Stays, and is followed by: "): rows[-1][3:]=["after",l[29:]]
print("changes",len(rows),"pages",len({r[1] for r in rows}))
assert [r[0] for r in rows]==list(range(1,27)) and all(all(r) for r in rows)
def look(n,p,old):
    global bad
    t=(P/p).read_text(encoding="utf8"); k=t.count(old); i=t.find(old); line=t[:i].count("\n")+1 if k else None
    c=sorted({w for a,b,w in cited.get(p,[]) if line and a<=line<=b})
    if k!=1: bad+=1
    print(n,p,"line",line,"found",k,"" if k==1 else "WRONG","cited by: "+", ".join(c) if c else "")
    return i,i+len(old)
spans={}
for n,p,old,how,new in rows: spans.setdefault(p,[]).append((*look(n,p,old),n))
for p,s in spans.items():
    s.sort()
    if any(a[1]>b[0] for a,b in zip(s,s[1:])): bad+=1; print("overlap on",p)
print("cited lines of these pages:",{p:sorted({(a,b) for a,b,_ in cited[p]}) for p in spans if p in cited})
print("-- missing and proposed")
for n,p,old,how,new in json.loads((HERE/"missing.json").read_text(encoding="utf8")): look(n,p,old)
print("FAULTS",bad); sys.exit(bool(bad))
