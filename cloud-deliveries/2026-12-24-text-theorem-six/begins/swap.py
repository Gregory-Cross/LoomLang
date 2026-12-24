"""swap.py CHECKER OUT: each accepted text against the document of the next accepted text with the same program: `accepts` alone would say yes to some."""
import sys,json,subprocess,glob,collections
from pathlib import Path
O=Path(sys.argv[2]); by=collections.defaultdict(list); ok=sorted({r.split("\t")[2] for f in O.glob("rows*.tsv") for r in f.read_text().splitlines() if r.split("\t")[4]=="accepted"})
for h in ok: by[json.dumps([json.loads((O/(h+".json")).read_text())[k] for k in ("program","declarations")],sort_keys=True)].append(h)
ask=[(a,b) for l in by.values() if len(l)>1 for a,b in zip(l,l[1:]+l[:1])]
(O/"swap").write_text("".join(f"{O}/{a}.json {O}/{b}.c\n" for a,b in ask))
a=subprocess.run([sys.argv[1],str(O/"swap")],capture_output=True,text=True).stdout.splitlines()[:-1]; print(len(ask),collections.Counter(x.rsplit(" ",1)[0] for x in a))
