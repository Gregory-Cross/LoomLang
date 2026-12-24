"""Check the transcribed published integer-cleared identities, no solver."""
from collections import defaultdict
import json,sys
p=json.load(open(sys.argv[1]))
for z in p:
 n,D,P,W=(z[k] for k in ('n','D','P','W'));assert D>0
 target={tuple(e):c for e,c in P};assert len(target)==len(P)
 S=defaultdict(int);count=0
 for w,q in W:
  assert w>0 and all(len(e)==n for e,c in q)
  for a,b in q:
   for c,d in q:
    S[tuple(i+j for i,j in zip(a,c))]+=w*b*d;count+=1
 assert {e:c for e,c in S.items() if c}==target
 print(z['name'], 'D',D,'target rows',len(P),'square terms',sum(len(q) for w,q in W),'ordered pairs',count,'key count',len(set(S)|set(target)),'exact equality PASS')
