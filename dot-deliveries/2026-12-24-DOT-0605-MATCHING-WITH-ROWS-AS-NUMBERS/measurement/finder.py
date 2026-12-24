"""Untrusted packed-certificate proposer, reusing the exact 0591 finder."""
import json,sys
from finder0591 import find
def nat(x):return type(x) is int and x>=0
def certificate(graph):
 if type(graph)is not list or len(graph)!=3:raise ValueError('graph [l,r,G]')
 l,r,G=graph
 if not(nat(l) and nat(r) and l+r<=10000 and type(G)is list and len(G)==l):raise ValueError('graph dimensions / finder limit')
 if any(not nat(row) or (row>>r)!=0 for row in G):raise ValueError('row not an r-bit natural')
 edges=[]
 for i,row in enumerate(G):
  while row:
   bit=row&(-row);edges.append([i,bit.bit_length()-1]);row-=bit
   if len(edges)>100000:raise ValueError('finder edge cap')
 d=find({'left':l,'right':r,'edges':edges})
 M=[r]*l
 for i,j in d['matching']:M[i]=j
 A=sum(1<<i for i in d['left_cover']);B=sum(1<<j for j in d['right_cover'])
 return [l,r,G,M,A,B]
if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit('usage: python -B finder.py graph.json certificate.json')
 with open(sys.argv[1]) as f:d=json.load(f)
 with open(sys.argv[2],'w') as f:json.dump(certificate(d),f,separators=(',',':'));f.write('\n')
