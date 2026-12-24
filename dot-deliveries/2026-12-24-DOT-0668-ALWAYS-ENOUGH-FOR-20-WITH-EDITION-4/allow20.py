"""Candidate exact E4 price envelope, with source-count and width premises.
No whole source theorem implied by computation."""
import json,sys
from pathlib import Path
from struct20 import analyse,cap,nodes
def bits(n):return max(1,n.bit_length())
def quotes(n,B):
 d=bits(n);c=bits(4*B+4);R=1<<d
 return {'entry':(1,0),'read':(1,0),'call':(1,0),
 'compare':(4*B+4+4*c,2),
 'add':(5*B+3+4*c,B+1),'sub':(5*B+3+4*c,B+1),
 'and':(4*B+1+4*c,B),'or':(4*B+1+4*c,B),'xor':(4*B+1+4*c,B),
 'shl':(1+2*d+2*R+4*bits(2*(R+2)),n+1),
 'shr':(3*B+2*d+4*bits(2*(B+2)),B),
 'get':(2*B+1,0),'length':(B+1,B),'case':(B+2,2)}
def pair(counts,Q):
 return tuple(sum(counts.get(k,0)*Q[k][i] for k in Q) for i in (0,1))
def allowance(n,s,t,rows):
 if len(rows)!=n or any(type(a)!=int or a<0 for a in rows):raise ValueError('typed natural row tuple only')
 B=max(3,n+1,bits(n+1),bits(s),bits(t),*(bits(a) for a in rows))
 counts=json.loads((Path(__file__).parent/'BODY20.json').read_text())
 return pair(cap(counts,n,s,t),quotes(n,B))
if __name__=='__main__':
 n,s,t=42,5,5;B=43;counts=json.loads((Path(__file__).parent/'BODY20.json').read_text());Q=quotes(n,B)
 print(json.dumps(dict(n=n,s=s,t=t,B=B,d=bits(n),quotes=Q,body={k:pair(v,Q) for k,v in counts.items()},grant=pair(cap(counts,n,s,t),Q)),indent=2))
