"""Independent tiny ordinary value/frame model for reconstructed PRICE forms."""
from itertools import product
import json,copy
from pathlib import Path
from certificate import *
from cases import P
import e3_graph
CAP=12000
checks=0
def tick():
 global checks
 checks+=1
 assert checks<CAP,"CAPPED"
class Model:
 def __init__(self):self.stack=[];self.peak=0
 def enter(self,f,*args):
  self.stack.append(f);self.peak=max(self.peak,len(self.stack))
  try:return getattr(self,f)(*args)
  finally:assert self.stack.pop()==f
 def rev(self,s,acc):
  while s:acc=[s[0]]+acc;s=s[1:]
  return acc
 def insR(self,x,s):
  if not s or x<=s[0]:return [x]+s
  return [s[0]]+self.enter("insR",x,s[1:])
 def insT(self,x,s,p=None):
  p=[] if p is None else p
  while s and s[0]<=x:p=[s[0]]+p;s=s[1:]
  return self.enter("rev",p,[x]+s)
 def split(self,s):
  slow=s;fast=s;p=[]
  while len(fast)>=2:p=[slow[0]]+p;slow=slow[1:];fast=fast[2:]
  return self.enter("rev",p,[]),slow
 def mergeR(self,a,b):
  if not a:return b
  if not b:return a
  if a[0]<=b[0]:return [a[0]]+self.enter("mergeR",a[1:],b)
  return [b[0]]+self.enter("mergeR",a,b[1:])
 def mergeT(self,a,b):
  p=[]
  while a and b:
   if a[0]<=b[0]:p=[a[0]]+p;a=a[1:]
   else:p=[b[0]]+p;b=b[1:]
  return self.enter("rev",p,a or b)
 def sortR(self,s):
  if not s:return []
  t=self.enter("sortR",s[1:]);return self.enter("insR",s[0],t)
 def sortT(self,s):
  acc=[]
  while s:acc=self.enter("insT",s[0],acc);s=s[1:]
  return acc
 def sortMR(self,s):
  if len(s)<2:return s
  a,b=self.enter("split",s)
  return self.enter("mergeR",self.enter("sortMR",a),self.enter("sortMR",b))
 def sortMT(self,s):
  if len(s)<2:return s
  a,b=self.enter("split",s)
  return self.enter("mergeT",self.enter("sortMT",a),self.enter("sortMT",b))
 def IR(self,s):return self.enter("sortR",s)
 def IT(self,s):return self.enter("sortT",s)
 def MR(self,s):return self.enter("sortMR",s)
 def MT(self,s):return self.enter("sortMT",s)
# Completely separate PRICE depth recurrence: MR comparison count before one side empties.
def mr(s):
 n=len(s)
 if n<2:return sorted(s),1
 a,da=mr(s[:n//2]);b,db=mr(s[n//2:])
 i=j=L=0
 while i<len(a) and j<len(b):
  L+=1
  if a[i]<=b[j]:i+=1
  else:j+=1
 return sorted(s),max(3,1+da,1+db,2+L)
def exact_price(f,s):
 n=len(s)
 if f=="IR":return n+2
 if f=="IT":return 2 if n==0 else 4
 if f=="MR":return 1+mr(s)[1]
 if f=="MT":return 2 if n<2 else (n-1).bit_length()+3
cert=infer(P);assert cert is not None and check(P,cert)
(Path("FLOW.json")).write_text(json.dumps(P,indent=2)+"\n")
(Path("CERTIFICATE.json")).write_text(json.dumps(cert,indent=2)+"\n")
pot=cert["pot"]
panel=[]
def evaluate(f,args,n,expected,exact=None):
 tick();m=Model();v=m.enter(f,*args);b=bound(pot[f],n)
 assert v==expected and m.peak<=b,(f,args,v,m.peak,b)
 if exact is not None:assert m.peak==exact,(f,m.peak,exact)
 return {"form":f,"args":args,"rank":n,"upper":b,"actual":m.peak,"answer":v}
s=[3,1,4,2]
for f in ("IR","IT","MR","MT"):panel.append(evaluate(f,[s],len(s),sorted(s),exact_price(f,s)))
panel += [
 evaluate("rev",[s,[]],4,list(reversed(s)),1),
 evaluate("insR",[5,[1,2,3,4]],4,[1,2,3,4,5],5),
 evaluate("insT",[5,[1,2,3,4]],4,[1,2,3,4,5],2),
 evaluate("split",[s],4,([3,1],[4,2]),2),
 evaluate("mergeR",[[1,3],[2,4]],4,[1,2,3,4],4),
 evaluate("mergeT",[[1,3],[2,4]],4,[1,2,3,4],2)]
arms=0
for n in range(7):
 for xs in product((0,1),repeat=n):
  s=list(xs)
  for f in ("IR","IT","MR","MT"):
   evaluate(f,[s],n,sorted(s),exact_price(f,s));arms+=1
# Three distinct rank meanings: natural decrement, proper list tail, proper subtree.
for trans,meaning in [("dec","natural"),("tail","list"),("child","tree")]:
 p=prog("f",{"f":guard(1,form(call("f",trans)))})
 c=infer(p);assert c is not None and check(p,c)
 for n in range(7):
  tick();assert bound(c["pot"]["f"],n)>=n+1
# Conservative controls: negative examples checked statically only.
controls={}
def test(name,p,c,expected):
 tick();v=check(p,c);assert v==expected,(name,v);controls[name]=v
test("valid",P,cert,True)
bad=copy.deepcopy(cert);bad["pot"]["sortR"]=["A",0,1];test("underbound",P,bad,False)
bad=copy.deepcopy(cert);bad["pot"]["rev"]=["A",0,0];test("zero-frame",P,bad,False)
bad=copy.deepcopy(cert);bad["digest"]="0"*64;test("wrong text",P,bad,False)
bad=copy.deepcopy(cert);bad["pot"].pop("rev");test("missing callee",P,bad,False)
bad=copy.deepcopy(P);bad["defs"]["sortMR"]=form(call("sortMR","any"));test("changed source",bad,cert,False)
for name,p in [
 ("unguarded-sub",prog("f",{"f":form(call("f","dec"))})),
 ("cross-tail",prog("f",{"f":call("g"),"g":call("f")})),
 ("tail-increase",prog("f",{"f":choice(call("f","any"),guard(1,form(call("f","dec"))))})),
 ("unsupported",prog("f",{"f":["opaque"]})),
]:
 tick();assert infer(p) is None;controls[name]="UNKNOWN"
# Pure graph extraction direct plain E3 shape: one direct ordinary f->g at
# f root, even though syntactically last; another f->self at root is 0.
def raw(defs,entry="f"):return {"entry":entry,"definitions":defs}
def d(root,sites):return {"parameters":["p"],"root":root,"sites":sites}
leafd=d("r",{"r":["local","g.p"]})
p1=raw({"f":d("r",{"r":["call","g",["x"]],"x":["local","f.p"]}),"g":leafd})
h=e3_graph.bound(p1);assert h=={"g":1,"f":2} and e3_graph.check(p1,h);tick()
p2=raw({"f":d("r",{"r":["let","a","b"],"a":["call","f",["x"]],"x":["local","f.p"],"b":["local","f.a"]})})
assert e3_graph.bound(p2) is None;tick()
p3=raw({"f":d("r",{"r":["call","f",["x"]],"x":["local","f.p"]})})
assert e3_graph.bound(p3)=={"f":1};tick()
# Branch overapproximation: two mutually exclusive independent paths add no
# simultaneous frames. A source graph counts potentially unselected paths.
p4=raw({"f":d("r",{"r":["case_of","s","c",[[0,"a"],[1,"b"]],None],"s":["local","f.p"],"a":["local","f.r.b0"],"b":["call","g",["x"]],"x":["local","f.r.b1"]}),"g":leafd})
assert e3_graph.bound(p4)=={"g":1,"f":2};tick()
result={"ten_reconstructed":panel,"arm_checks":arms,"checks":checks,"cap":CAP,"controls":controls,"potentials":pot,"actual_native":"NOT RUN"}
Path("RESULTS.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
