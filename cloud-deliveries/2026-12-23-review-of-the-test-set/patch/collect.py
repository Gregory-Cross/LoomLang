"""collect.py DELIVERY_OF_PARTS OUT SOURCES : all faults of parts 2, 4, 5, 6 in one form {id, side, title, edits [file, old, new]}."""
import importlib.util,json,sys
from pathlib import Path
P,out=Path(sys.argv[1]),[]; OUT=sys.argv[2]; sys.argv[1]=sys.argv[3]
def rows(f): return [json.loads(l) for l in open(P/f,encoding="utf-8") if l.strip()]
spec=importlib.util.spec_from_file_location("f2",P/"2-endings/faults.py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for i,t,e in m.F: out.append(dict(id="2/"+i,side="evaluator",title=t,edits=[list(x) for x in e]))
src=(P/"2-endings/compiled_faults.py").read_text().split("tree,suite")[0]; ns={}; exec(src,ns)
for i,t,f,a,b in ns["F"]: out.append(dict(id="2/c-"+i,side="compiled",title=t,edits=[[f,a,b]]))
for f in ("4-faults/faults.jsonl","4-faults/mirrors.jsonl"):
    for r in rows(f): out.append(dict(id="4/"+r["id"],side=r["side"],title=r.get("sentence") or r.get("title") or "",edits=r.get("edits") or [[r["file"],r["old"],r["new"]]]))
for f in ("faults-ownership","faults-rules","faults-rules-2"):
    for r in rows("5-gaps/%s.jsonl"%f): out.append(dict(id="5/"+r["id"],side=r["side"],title=r["title"],edits=r["edits"]))
for f in ("faults","more-faults"):
    for r in rows("6-sentences/%s.jsonl"%f): out.append(dict(id="6/"+r["id"],side="evaluator",title=r["breaks"],edits=r["edits"]))
assert len({r["id"] for r in out})==len(out)
Path(OUT).write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in out),encoding="utf-8")
import collections; print(collections.Counter((r["id"][0],r["side"]) for r in out))
