"""Every size 1..1000; model debit and event counts, not host timing."""
from structures import *
import csv,sys,time,json
sys.setrecursionlimit(30000)
wr=csv.writer(sys.stdout);wr.writerow(['n','op','W','C','events']);q=((),());h=();m=();st=()
def runrow(n,name,*args):
 out,p=run(name,*args);wr.writerow([n,name,*p]);return out
for n in range(1,1001):
 q=runrow(n,'queue_push',q,n);runrow(n,'queue_pop',q)
 h=runrow(n,'heap_push',h,n);runrow(n,'heap_min',h);runrow(n,'heap_pop',h)
 m=runrow(n,'map_insert',m,n,n);runrow(n,'map_get',m,n)
 st=runrow(n,'set_add',st,n);runrow(n,'set_has',st,n)
 # worst reversal after removing the singleton front in this family
 runrow(n,'queue_pop',((0,()),linked(range(n))))
 if n in (1,2,4,8,16,32,64,128,256,512,1000):
  for name,value in [('queue_ok',q),('heap_ok',h),('map_ok',m),('set_ok',st)]:
   assert runrow(n,name,value)==1
 sys.stdout.flush()
