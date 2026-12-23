import extension
from checker import *
from model import bound,K
from fixtures import info
from pathlib import Path
P=Path(__file__).resolve().parent
rows=json.loads((P/'EXTENSION-PANEL.json').read_text())
with (P/'EXTENSION-PREDICTIONS.jsonl').open('x') as f:
 for r in rows:
  x=unpack(r['input']);doc=extension.document(x,r['key'],{'W':10**7,'C':10**9});m=Meter(doc,10**7)
  try:
   a=m.run();claim=a.j if isinstance(a,Case) and a.ch=='code' and a.p==() else None
   assert claim==r['expected'],(r['key'],a)
   out=dict(r,status='MODEL_RETURN',out=show(a),claim=claim,match=True,W=m.W,C=m.C,E=m.E,rows=dict(m.rows))
   if claim==4:
    n,G,d,mode,w,(X,ev)=x;k,d2,h,W,w2,H=info(X,n+1);b=bound((n+1,X,d+1,2,w2,ev))
    # Original strong root upper bound overcounts all original fixed blocks. Extension-specific
    # overhead <= exact conservative block ceiling 1000 per row/coordinate activation.
    extra=1000*(1+(len(G)+1)+(len(G)+1)*(n+2)+(n+1)*(len(G)+1)+len(G)*(n+2))
    E=b['E_bound']+extra;B=max(b['B'],bits(n+len(G)+10)+2);U=5*B+4+4*bits(4*B+4)
    assert m.E<=E and m.W<=E*U and m.C<=E*(B+1)
    out['bound']=dict(E_bound=E,W_bound=E*U,C_bound=E*(B+1))
   doc['grant']={'W':m.W,'C':m.C};raw=encode(doc);out.update(sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
  except WorkCap as ex:
   w,c,e,row,rw,rc=ex.args[0];out=dict(r,status='MODEL_WORK_CAP',paid_prefix_W=w,paid_prefix_C=c,E=e,next_row=row,next_quote=[rw,rc],W_lower=w+rw)
  f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush();print(r['key'],out['status'],out.get('W',out.get('W_lower')),flush=True)
