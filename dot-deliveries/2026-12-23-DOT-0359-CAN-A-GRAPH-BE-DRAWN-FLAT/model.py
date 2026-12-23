"""Exact fully-funded E3 tariff model and independently calculated site ceilings."""
from checker import *
from fixtures import unpack,pack,make_rot,independent
import time,signal,sys,json,hashlib
P=Path(__file__).resolve().parent
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def rawdoc(d):return (compact(d)+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
LOOPS={'edgesValid','forestRows','forestLinks','edgeDarts','rotationPositions','rotations','facePositions','faces','countV','countE','countF','euler','ownerRows','branchLoop','pathSteps','paths','ownerInverses'}
def block(name,active=()):
 assert name not in active,name
 sites=PROGRAM['definitions'][name]['sites']
 return len(sites)+sum(block(s[1],active+(name,)) for s in sites.values() if s[0]=='call' and s[1] not in LOOPS)
BLOCKS={k:block(k) for k in sorted(LOOPS|{'check'})}
def digits(x):
 if type(x)==int:return bits(x)
 if isinstance(x,Case):return digits(x.payload)
 if type(x)==tuple:return max((digits(v) for v in x),default=1)
 return 1
def bounds(root):
 n,G,mode,c=root;m=len(G);b=digits(root);B=max(b,bits(2*n+2*m+12))+2;q=bits(4*B+4)
 W=5*B+4+4*q
 E=1+BLOCKS['check']+(m+1)*BLOCKS['edgesValid'];K=BLOCKS
 if mode==0:
  R,D,H,A=c;F=len(H);r=len({x[0] for x in A})
  E+=(n+1)*(K['forestRows']+K['forestLinks']+K['rotations']+K['euler'])+(m+1)*K['edgeDarts']+(2*m+n)*K['rotationPositions']+(F+1)*K['faces']+(2*m+F)*K['facePositions']+r*((n+1)*K['countV']+(m+1)*K['countE']+(F+1)*K['countF'])
 else:
  Bn=5 if mode==1 else 6;Pn=10 if mode==1 else 9
  E+=(n+1)*(K['ownerRows']+K['ownerInverses'])+(Bn+1)*K['branchLoop']+(Pn+1)*K['paths']+(n+20)*K['pathSteps']
 return dict(b=b,B=B,event_upper=E,max_event_work=W,W_upper=E*W,C_upper=E*(B+1))
def model_one(r,limit=10**9):
 x=unpack(r['input']);base=dict(r);base['root_sha256']=sha(compact(value_json(x)).encode())
 d=document(x,r['key'],{'W':limit,'C':10**9});m=PaperModel(d)
 try:
  result=m.run();claim=conclusion(result)
  base.update(status='MODEL_RETURN',out=value_json(result),claim=claim,W=m.w,C=m.c,E=m.count,match=claim==r['expected'],rows=dict(sorted(m.rows.items())))
  if claim!='refused':
   b=bounds(x);assert m.w<=b['W_upper'] and m.c<=b['C_upper'] and m.count<=b['event_upper'],(r['key'],b,base)
   base['bound']=b
  d['grant']={'W':m.w,'C':m.c};raw=rawdoc(d);base.update(sha256=sha(raw),bytes=len(raw))
 except AssertionError as ex:
  q=ex.args[0] if ex.args else None
  if limit==10**7 and isinstance(q,tuple) and q[0]=='unfunded-model-outside-scope':
   row,w,c=q[4:7];assert m.w+w>limit
   base.update(status='MODEL_WORK_CAP',paid_prefix_W=m.w,paid_prefix_C=m.c,E=m.count,next_row=row,next_quote=[w,c],W_lower=m.w+w)
  else:raise
 return base
def main():
 p=json.loads((P/'PANEL.json').read_text());assert len(p)==310
 print('site block ceilings',BLOCKS,flush=True)
 (P/'BLOCKS.json').write_bytes(rawdoc(BLOCKS))
 with (P/'PREDICTIONS.jsonl').open('x') as out:
  for i,r in enumerate(p):
   x=model_one(r);assert x['match'],x
   out.write(compact(x)+'\n');out.flush()
   if (i+1)%50==0:print('model',i+1,'/',len(p),flush=True)
 print('primary model complete',len(p),flush=True)
if __name__=='__main__':main()
