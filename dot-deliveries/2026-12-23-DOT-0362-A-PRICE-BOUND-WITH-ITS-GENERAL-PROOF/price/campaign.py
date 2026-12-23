"""Pre-frozen deterministic 10 x 1000 educational E3 programs.
Uses bound 0312 Build notation, not either abstract rule.
"""
from hand_source import Build,T,C,EMPTY,chain
from guard_io import compact,sha
import random
SHAPES=("add-repeat","sub","compare-width","get","tuple","analysis","ruled","kind","list","cut")
def build(index):
 shape=SHAPES[index%10];i=index//10;r=random.Random(331000+index)
 B=Build();d="main";p=r.randrange(0,1<<r.randrange(1,13));k=r.randrange(0,1<<r.randrange(1,12));v=p
 def l(x):return B.lit(d,x)
 def x():return B.loc(d,"main.p")
 def s(op):return B.s(d,op)
 def prim(op,a,b):return s(["prim",op,[a,b]])
 if shape=="add-repeat":
  a=x()
  root=prim("add",a,a if i%3 else l(k))
 elif shape=="sub":
  a=x();root=prim("sub",a,a if i%2 else l(k))
 elif shape=="compare-width":
  # A derived subtraction interval can span widths and cross equal-width tariff diagonal.
  init=prim("sub",x(),l(k%max(1,p+1)))
  B.n+=1;root="s"+str(B.n)
  u=B.loc(d,"main."+root);tail=prim("compare",u,l(r.randrange(0,64)))
  B.defs[d]["sites"][root]=["let",init,tail]
 elif shape=="get":
  v=i%10;row=T(*(r.randrange(0,1<<r.randrange(1,12)) for _ in range(1+i%9)))
  root=s(["get",l(row),x()])
 elif shape=="tuple":
  root=s(["tuple",[x(),l(k),x()] if i%2 else [x(),l(T(k,p)),l(C(i%2,k))]])
 elif shape=="analysis":
  v=i%2 if i%4<2 else p
  a=prim("compare",x(),l(1 if i%4<2 else k))
  # Bodies vary both costs and result widths, branch binding not used.
  b0=l(0);b1=prim("add",x(),l(k));b2=l(k+1)
  root=s(["case_of",a,"order",[[0,b0],[1,b1],[2,b2]],None])
 elif shape=="ruled":
  B.add("f",["q"]);a=prim("compare",x(),l(k if i%2 else 1))
  bodies=[([["con","order",0,[]]],B.lit("f",k)),([["con","order",1,[]]],B.lit("f",0))]
  if i%3:bodies.append(([["con","order",2,[]]],B.lit("f",p)))
  B.rules("f",bodies);root=s(["call","f",[a]])
 elif shape=="kind":
  v=[p,T(p,k),C(0,p),C(1,k),C(0,EMPTY)][i%5]
  a=x();b0=l(k);other=l(p+1)
  root=s(["case_of",a,"c",[[0,b0]],other])
 elif shape=="list":
  v=chain(i%4,False);B.add("f",["q"])
  b0=B.lit("f",0);u=B.loc("f","f.r1.x");tail=B.s("f",["call","f",[u]])
  b1=B.s("f",["prim","add",[tail,B.lit("f",1)]])
  B.rules("f",[([["con","c",0,[]]],b0),([["con","c",1,[["var","x"]]]],b1)])
  root=s(["call","f",[x()]])
 else:
  root=prim("add",x(),l(k))
 # Distinct literal-bearing program for all indices, not merely a start rename.
 # It is a paid let initializer; shapes vary other literals/inputs too.
 seed=l(100000+index);root=s(["let",seed,root]);B.root(d,root)
 doc=B.doc(f"p{index:05d}",v)
 doc["batch"]="DOT-0331"
 if shape=="cut":
  doc["grant"]={"W":1+i%35,"C":i%3} if i%2 else {"W":1000,"C":i%3}
 return shape,doc
def offer(i):
 shape,d=build(i);return shape,d,compact(d)
def pairing(depth):
 B=Build();d="main"
 # Build backwards through explicit reserved IDs: each init pair aliases prior let binder via independent reads.
 init=[];previous="main.p"
 for i in range(depth):
  a=B.loc(d,previous);b=B.loc(d,previous);pair=B.s(d,["tuple",[a,b]])
  B.n+=1;site="s"+str(B.n);init.append((site,pair));previous="main."+site
 root=B.lit(d,0)
 for site,pair in reversed(init):
  B.defs[d]["sites"][site]=["let",pair,root];root=site
 B.root(d,root);x=B.doc("pair-"+str(depth),1);x["batch"]="DOT-0331-caps";return x
def invalid_controls():
 _,d=build(0)
 import copy
 def cp():return copy.deepcopy(d)
 # Admission assumptions intentionally not checked by bound algorithm.
 x=cp();x["program"]["definitions"]["main"]["sites"]["disconnected"]=["literal",next(iter(x["pool"]))];yield "disconnected",x
 x=cp();x["program"]["definitions"]["main"]["parameters"]=["entry"];yield "reserved-param",x
 x=cp();x["context"]["descriptors"]["profile"]="a3a-pair";yield "different-profile",x
 x=cp();x["grant"].pop("C");yield "missing-grant",x
 x=cp();x["offered"]=["missing"];yield "unadmitted",x
 x=cp();x["selection"]=["main","not-site",1];yield "unknown-selection",x
