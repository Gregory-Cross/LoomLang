"""Full exact resolved-site tariff model with finite WorkCap; no host SNF use."""
from checker import *
import time
sys.setrecursionlimit(150000)
def one(r,cap=10**7):
 x=unpack(r['input']);d=document(x,r['key'],{'W':cap,'C':10**9});m=Meter(d,cap);t=time.monotonic()
 try:
  got=m.run();cl=pack(got.p) if isinstance(got,Case) and got.ch=='homology' and got.j==0 else None
  assert cl==r['expected'],(r['key'],cl,r['expected'],show(got));d['grant']={'W':m.W,'C':m.C};raw=encode(d)
  return dict(r,status='MODEL_RETURN',result=show(got),W=m.W,C=m.C,E=m.E,rows=m.rows,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),seconds=round(time.monotonic()-t,6))
 except WorkCap as e:
  W,C,E,row,w,c=e.args[0];return dict(r,status='WORK_CAP',prefix_W=W,prefix_C=C,E=E,next_row=row,next_quote=[w,c],W_lower=W+w,seconds=round(time.monotonic()-t,6))
def main():
 assert not (P/'PREDICTIONS.jsonl').exists();rows=json.loads((P/'PANEL.json').read_text());assert len(rows)==250
 with (P/'PREDICTIONS.jsonl').open('x') as f:
  for i,r in enumerate(rows):
   q=one(r);f.write(json.dumps(q,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
   if i<10 or (i+1)%20==0 or q['status']!='MODEL_RETURN':print(r['key'],q['status'],q.get('W',q.get('W_lower')),q.get('C'),q.get('E'),flush=True)
 print('model complete',len(rows),flush=True)
if __name__=='__main__':main()
