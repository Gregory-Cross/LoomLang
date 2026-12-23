from h import *
from e import add,tup
import json
def last(d,**k):
    rc,ls,err,_=go(d,**k); l=ls[-2]
    print({x:l[x] for x in l if x not in("start_context","batch","observer","start")}); print(ls[-1])
print("ADD L"); last(doc(add,L=6)); print("TUP L"); last(doc(tup,L=6),observer="linked-exact")
print("ADD C"); last(doc(add,C=2)); print("ADD W"); last(doc(add,W=31))
