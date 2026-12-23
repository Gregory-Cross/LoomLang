from structures import *
# Specialised Dijkstra for a unit bidirectional chain: v is also distance.
# Popping min and updating the settled map are real calls to the library.
n=V('n')
D('chain_walk','n h m',IF(ISE(h),V('m'),
 B('p',C('heap_pop',h),B('k',G(V('p'),0),B('t',G(V('p'),1),
 IF(ISE(C('map_get',V('m'),k)),
 B('m2',C('map_insert',V('m'),k,k),B('z',A(k,O),
 C('chain_walk',n,IF(LT(z,n),IF(ISE(C('map_get',V('m2'),z)),C('heap_push',t,z),t),t),V('m2')))),
 C('chain_walk',n,t,V('m'))))))))
D('chain_shortest','n',C('chain_walk',n,IF(EQ(n,Z),E,C('heap_push',E,Z)),E))
if __name__=='__main__':
 import csv, sys
 sys.setrecursionlimit(30000)
 w=csv.writer(sys.stdout);w.writerow(['n','example','W','C','E','plain_inspections'])
 for n in (1,2,4,8,16,32,64,128,256,512,1000):
  o,c=run('chain_shortest',n);assert entries(o)==[(i,i) for i in range(n)];w.writerow([n,'chain',*c,n*n])
  for nm,xs in [('distinct',list(range(n))),('mod8',[i%8 for i in range(n)])]:
   o,c=run('count_list',linked(xs),());from collections import Counter
   assert entries(o)==sorted(Counter(xs).items())
   a=[];ins=0
   for k in xs:
    for i,(x,val) in enumerate(a):
     ins+=1
     if k==x:a[i]=x,val+1;break
    else:a.append((k,1))
   w.writerow([n,nm,*c,ins])
  sys.stdout.flush()
