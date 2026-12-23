import pathlib,json,sys,hashlib
from api import lib,model
from oracle import generate
q=pathlib.Path(sys.argv[1]);d=q/'delivery';sys.setrecursionlimit(30000)
for x in generate():
 op=x['op'];a=x['args'];exp=x['expected']
 row=dict(key=x['key'],op=op,args=lib.pack(tuple(a)),expected=lib.pack(exp))
 try:
  out,m=model(op,a);row.update(exact=out==exp,W=m.W,C=m.C,E=m.E,shown=lib.display(out))
 except RuntimeError as e:row.update(cap=str(e))
 print(json.dumps(row,ensure_ascii=False),flush=True)
