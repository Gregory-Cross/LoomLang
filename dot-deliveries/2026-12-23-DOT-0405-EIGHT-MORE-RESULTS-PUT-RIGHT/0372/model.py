"""Exact E3 site-meter model using bound 0359 tail interpreter; independent finite game checks."""
from checker import *
import time
LOOPS={'movesValid','graphScan','certScan','allWin','allDraw','proofScan'}
def block(name,active=()):
 assert name not in active,name
 sites=PROGRAM['definitions'][name]['sites'];return len(sites)+sum(block(s[1],active+(name,)) for s in sites.values() if s[0]=='call' and s[1] not in LOOPS)
K={k:block(k) for k in sorted(LOOPS|{'check'})}
def bound(x):
 R,C,start,claim=x;n=len(R);m=sum(len(r[2]) for r in R);B=bits(n+1)+2;E=1+K['check']+(n+1)*(K['graphScan']+K['certScan']+K['proofScan'])+(m+n)*(K['movesValid']+K['allWin']+K['allDraw']);U=5*B+4+4*bits(4*B+4);return dict(B=B,E_bound=E,W_bound=E*U,C_bound=E*(B+1))
def visits(d):
 cache={}
 def count(k):
  if k not in cache:
   a=d['pool'][k];cache[k]=1 if nat(a) else 1+sum(count(i) for i in a[1]) if a[0]=='tuple' else 1+count(a[4])
  return cache[k]
 return count(d['admissions'][d['offered'][0]])+sum(count(s[1]) for de in d['program']['definitions'].values() for s in de['sites'].values() if s[0]=='literal')
def one(r,cap=10**7):
 x=unpack(r['input']);base=dict(r);base['root_sha256']=sha(compact(pack(x)).encode());d=document(x,r['key'],{'W':cap,'C':10**9});base['walk_count']=visits(d);t=time.monotonic()
 if base['walk_count']>100000:return dict(base,status='ADMISSION_BOUND',seconds=round(time.monotonic()-t,6))
 m=PaperModel(d)
 try:
  a=m.run();claim=conclusion(a);assert claim==r['expected'],(r['key'],claim,r['expected'],value_json(a));base.update(status='MODEL_RETURN',out=value_json(a),claim=claim,W=m.w,C=m.c,E=m.count,rows=dict(m.rows),match=True)
  if claim is not None:
   b=bound(x);assert m.w<=b['W_bound'] and m.c<=b['C_bound'] and m.count<=b['E_bound'];base['bound']=b
  d['grant']={'W':m.w,'C':m.c};raw=encode(d);base.update(sha256=sha(raw),bytes=len(raw))
 except AssertionError as ex:
  q=ex.args[0] if ex.args else None
  if isinstance(q,tuple) and q[0]=='unfunded-model-outside-scope':
   row,w,c=q[4:7];assert m.w+w>cap;return dict(base,status='MODEL_WORK_CAP',paid_prefix_W=m.w,paid_prefix_C=m.c,E=m.count,next_row=row,next_quote=[w,c],W_lower=m.w+w,seconds=round(time.monotonic()-t,6))
  raise
 base['seconds']=round(time.monotonic()-t,6);return base

def main():
 rows=json.loads((P/'PANEL.json').read_text());assert len(rows)==250;(P/'BLOCKS.json').write_bytes(encode(K))
 with (P/'PREDICTIONS.jsonl').open('x') as f:
  for i,r in enumerate(rows):
   q=one(r);f.write(compact(q)+'\n');f.flush()
   if i<10 or (i+1)%20==0 or q['status']!='MODEL_RETURN':print(r['key'],q['status'],q.get('W',q.get('W_lower')),q.get('C'),q.get('E'),q['walk_count'],flush=True)
 print('complete',len(rows),flush=True)
if __name__=='__main__':main()
