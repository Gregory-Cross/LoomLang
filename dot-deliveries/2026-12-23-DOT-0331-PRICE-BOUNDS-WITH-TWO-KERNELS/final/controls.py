"""Frozen correction controls; only bounded benign abstract proofs."""
import copy,json,sys,pathlib,importlib.util
from guard_io import *
from campaign import offer,pairing,invalid_controls
import kernel_a as A,kernel_b as B,checker_a,checker_b
from proposer import build_a,build_b
from model_run import make
def expect(name,raw,c,sa=("REFUSED",),sb=("REFUSED",)):
 a=checker_a.verify(raw,c);b=checker_b.verify(raw,c)
 assert a[0] in sa and b[0] in sb,(name,a,b)
 print(name,a[0],b[0],flush=True)
def controls(peer_path):
 # Raw peer checker has no strict transport. Demonstrate vacuous zip acceptance on a tiny admitted doc.
 spec=importlib.util.spec_from_file_location("original_peer",peer_path);orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
 _,d,raw=offer(0)
 # Build minimal prior peer root: choose literal program input1, no other sites.
 d=copy.deepcopy(d);label=d["admissions"][d["offered"][0]]
 d["program"]["definitions"]={"main":{"parameters":["p"],"root":"x","sites":{"x":["literal",label]}}}
 raw=compact(d)
 T,R=orig.make(d);root=("main",orig.start_domain(d))
 old=copy.deepcopy(T);rank,s=old[root];old[root]=(rank,(s[0],((),()),s[2]))
 assert orig.verify(d,old,*root)
 print("original peer raw verify accepts empty price triples (wrong schema), top unverified")
 a=build_a(raw);b=build_b(raw)
 expect("base-A",raw,a,("CONDITIONAL",),("CONDITIONAL",))
 expect("base-B",raw,b,("CONDITIONAL",),("CONDITIONAL",))
 for name,mut in (
  ("short-row-triple",lambda x:x["table"][-1].update(summary=(x["table"][-1]["summary"][0],((),()),None))),
  ("too-small-upper",lambda x:x["bounds"].update(prefix=((0,0,0),(1,0,1)))),
  ("wrong-lower",lambda x:x["bounds"].update(prefix=((3,0,3),(3,0,3)))),
  ("bad-width",lambda x:x["bounds"].update(result_width=(100,100))),
  ("extra-member",lambda x:x.update(proved="zero")),
  ("wrong-raw-hash",lambda x:x.update(document_sha256="0"*64)),
  ("bool-rank",lambda x:x["table"][-1].update(rank=True)),
  ("float-rank",lambda x:x["table"][-1].update(rank=0.0)),
  ("negative-rank",lambda x:x["table"][-1].update(rank=-1)),
  ("duplicate-row",lambda x:x["table"].append(x["table"][0])),
  ("no-row",lambda x:x["table"].clear())):
   y=copy.deepcopy(a);mut(y)
   expect(name,raw,y,("REFUSED","UNKNOWN"),("REFUSED","UNKNOWN"))
 y=copy.deepcopy(a);z=y["bounds"]["prefix"];y["bounds"]["prefix"]=(z[0],(z[1][0]+1,z[1][1],z[1][2]))
 expect("valid-looser-top",raw,y,("REFUSED",),("CONDITIONAL",))
 # strict duplicate keys/framing controls outside inference.
 for text in (b'{"a":1,"a":2}',b'{"n":1.0}',b'{"n":true}',b'{"n":NaN}',b'bad'):
  try:loads(text)
  except (Refused,Cap):print("malformed-json REFUSED",text.decode())
  else:raise AssertionError(text)
 # nondecreasing call, missing child
 _,doc,r=offer(6);c=build_a(r)
 assert len(c["table"])>=2
 y=copy.deepcopy(c);y["table"][0]["rank"]=y["table"][-1]["rank"];expect("nondecreasing",r,y)
 y=copy.deepcopy(c);y["table"].pop(0);expect("missing-child",r,y)
 # Corrected kernels and checkers both cap repeated pair expansion, no giant object construction.
 for n in (8,14,18,22,26,60):
  doc=pairing(n);r=compact(doc)
  for name,fn in (("A",build_a),("B",build_b)):
   c,e=make(fn,r)
   if c:
    check=(checker_a if name=="A" else checker_b).verify(r,c)
    assert check[0]=="CONDITIONAL"
    print("pair",n,name,"CONDITIONAL",len(compact(c)))
   else:
    assert e.startswith("UNKNOWN"),(n,name,e)
    print("pair",n,name,e)
 # Invalid/unadmitted documents; bound checker is conditional, not reference admission gate.
 for name,doc in invalid_controls():
  r=compact(doc);results=[]
  for nm,fn,chk in (("A",build_a,checker_a),("B",build_b,checker_b)):
   c,e=make(fn,r);results.append((nm,chk.verify(r,c)[0] if c else e))
  print("premise",name,results)
 # Genuinely non-point primitive boxes. Enumerate actual values independently via integer tariff equations.
 def w(op,x,y):
  a,b=max(1,x.bit_length()),max(1,y.bit_length());m=max(a,b);p=4*(2*(a+b+2)).bit_length()
  if op=="add":return (a+b+3*(m+1)+p,max(1,(x+y).bit_length()),1)
  if op=="sub":return (2*a+b+p+2*(m+1),max(1,max(0,x-y).bit_length()),1)
  return (a+b+4+p+(2*m if a==b else 0),2,1)
 boxes=0;loosea=looseb=0;different=0
 for l in range(8):
  for u in range(l,8):
   for s in range(8):
    for t in range(s,8):
     for op in ("add","sub","compare"):
      A.reset();B.reset();x=("n",l,u);y=("n",s,t)
      a=A.prim(op,(x,),(y,))[1];b=B.arith(op,x,y)[1]
      q=[w(op,i,j) for i in range(l,u+1) for j in range(s,t+1)]
      exact=tuple(map(min,zip(*q))),tuple(map(max,zip(*q)))
      assert all(aa<=bb<=cc<=dd for aa,bb,cc,dd in zip(a[0],exact[0],exact[1],a[1]))
      assert all(aa<=bb<=cc<=dd for aa,bb,cc,dd in zip(b[0],exact[0],exact[1],b[1]))
      boxes+=1;loosea+=a!=exact;looseb+=b!=exact;different+=a!=b
 print("interval boxes",boxes,"A loose",loosea,"B loose",looseb,"different",different)
if __name__=="__main__":controls(sys.argv[1])
