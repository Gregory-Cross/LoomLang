"""Generate complete resolved E3 start from explicit certificate JSON, no solver."""
import sys,json,pathlib
import graph
kind=sys.argv[2]; p=pathlib.Path(sys.argv[3]);c=json.loads(p.read_text())
if kind not in ('snf','ob'):raise SystemExit('kind is snf or ob')
doc=graph.graph(kind);payload=graph.inp(c) if kind=='snf' else graph.obinp(c)
w=int(sys.argv[5]) if len(sys.argv)>5 else 10_000_000
cc=int(sys.argv[6]) if len(sys.argv)>6 else 10_000_000
raw=graph.lib.encode(graph.lib.make_start(doc,payload,w,cc,'check',kind))
with open(sys.argv[4],'xb') as f:f.write(raw)
