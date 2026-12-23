from examples import *
m=V('m'); c=V('c'); p=V('p')
# list of (key,count) pairs, first match; new keys appended by recursion.
D('assoc_step','x k',IF(ISE(x),T(T(k,O),E),
 B('p',G(x,0),IF(EQ(k,G(p,0)),T(T(k,A(G(p,1),O)),G(x,1)),T(p,C('assoc_step',G(x,1),k)))) ))
D('assoc_count','x m',IF(ISE(x),m,C('assoc_count',G(x,1),C('assoc_step',m,G(x,0)))))
# Direct recurrence, using same map; no graph inspection or priority queue.
D('direct_chain_walk','n k m',IF(LT(k,n),C('direct_chain_walk',n,A(k,O),C('map_insert',m,k,k)),m))
D('direct_chain','n',C('direct_chain_walk',n,Z,E))
def unlist(x):
 out=[]
 while x:out.append(x[0]);x=x[1]
 return out
if __name__=='__main__':
 import sys,csv
 sys.setrecursionlimit(30000)
 w=csv.writer(sys.stdout);w.writerow(['n','family','baselineW','baselineC','baselineE','proposedW','proposedC','proposedE'])
 for n in list(range(1,33))+[64,128,256,512,1000]:
  o,c=run('direct_chain',n);p,pc=run('chain_shortest',n);assert entries(o)==entries(p);w.writerow([n,'chain',*c,*pc])
  if n<=256:
   for nm,xs in [('distinct',list(range(n))),('mod8',[i%8 for i in range(n)])]:
    o,c=run('assoc_count',linked(xs),());p,pc=run('count_list',linked(xs),());assert sorted(unlist(o))==entries(p);w.writerow([n,nm,*c,*pc])
  sys.stdout.flush()
