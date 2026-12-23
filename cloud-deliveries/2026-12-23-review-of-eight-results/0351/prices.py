"""prices.py EVALUATOR [plant] : every price line of SHEET.md (20-34) as a formula, against the evaluator, linked-exact.
'plant' changes one coefficient (get inside 2 -> 3) and must report mismatches."""
import json,subprocess,sys
from collections import Counter
EV=sys.argv[1]; PL=len(sys.argv)>2
bits=lambda x: max(1,x.bit_length())
NAT=[0,1,2,3,4,5,7,8,15,16,31,33,1000,2**40,2**64-1,2**64]
E=["tuple",[]]; 
OTHER={"tE":("t",[]),"t2":("t",[7,8]),"t5":("t",[0,1,2,3,4]),"cN":("c",0),"cS":("c",1)}
pool={"e":E,"none":["case","option",2,0,"e"],"t2":["tuple",["n7","n8"]],"t5":["tuple",["n0","n1","n2","n3","n4"]],"cS":["case","option",2,1,"n1000"]}
pool.update({"n%d"%x:x for x in NAT}); LAB={"tE":"e","cN":"none"}
lab=lambda v: "n%d"%v if isinstance(v,int) else LAB.get(v,v)
h=lambda v: bits(v) if isinstance(v,int) else 1
def run(site,kids,sel="r",grant=(10**6,10**6)):
    S={"r":site}; S.update(kids)
    doc={"admissions":{"h0":"n0"},"batch":"E3","builtin_pool":["e","none"],"context":{"admission":"A0","admission_map":"M","build":"B0",
     "descriptors":{"canonical":"K0","hash":"H0","profile":"a3a-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},
     "declarations":[],"grant":{"W":grant[0],"C":grant[1]},"offered":["h0"],"pool":pool,"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":S}},"entry":"d"},
     "selection":["d",sel,1],"start":"x"}
    r=subprocess.run([EV,"E3/x","linked-exact","program",json.dumps(doc,separators=(",",":")).encode().hex()],capture_output=True,timeout=20)
    if r.returncode: return ("exit",r.returncode,r.stderr.decode())
    p=json.loads(r.stdout.splitlines()[-1])["projection"]; 
    return p.get("result","STOP"),tuple(p["selected_debit"]),tuple(10**6-a for a in p["available"])
ok=Counter(); bad=[]
def chk(row,args,site,vals,exp,res=None):
    kids={"k%d"%i:["literal",lab(v)] for i,v in enumerate(vals)}
    g=run(site,kids)
    tot=(1+len(vals)+exp[0],exp[1])
    if g[1:]==(exp,tot) and (res is None or g[0]==res): ok[row]+=1
    else: bad.append((row,args,exp,res,g))
ORD=["order.%d(⟨⟩)"%i for i in range(3)]; NONE="option.0(⟨⟩)"
V=NAT+list(OTHER)
for x in V:
  for y in V:
    a,b=h(x),h(y); m=max(a,b); p=bits(2*(a+b+2)); nat=isinstance(x,int) and isinstance(y,int)
    for op in("add","sub","compare"):
        s=["prim",op,["k0","k1"]]
        if not nat: chk(op+" wrong kind",(x,y),s,(x,y),(a+b+1,0),NONE); continue
        if op=="add": e=(a+b+(m+1)+4*p+2*(m+1),bits(x+y)); r=x+y
        elif op=="sub": e=(a+b+a+4*p+2*(m+1),bits(max(x-y,0))); r=max(x-y,0)
        else: e=(a+b+3+4*p+1+(2*m if a==b else 0),2); r=ORD[(x>y)*2+(x==y)]
        chk(op+(" equal width" if a==b else " other width") if op=="compare" else op,(x,y),s,(x,y),e,r)
    s=["get","k0","k1"]
    if x in OTHER and OTHER[x][0]=="t" and isinstance(y,int):
        T=OTHER[x][1]
        if y<len(T): chk("get inside",(x,y),s,(x,y),((3 if PL else 2)+bits(y),0),T[y])
        else: chk("get outside",(x,y),s,(x,y),(a+b+1,0),NONE)
    else: chk("get wrong kind",(x,y),s,(x,y),(a+b+1,0),NONE)
for x in V:
    if x in OTHER and OTHER[x][0]=="t": j=len(OTHER[x][1]); chk("length",x,["length","k0"],(x,),(1+bits(j),bits(j)),j)
    else: chk("length wrong kind",x,["length","k0"],(x,),(h(x)+1,0),NONE)
    chk("case",x,["case","option",1,"k0"],(x,),(h(x)+2,2))
import itertools
for j in range(4):
    for t in itertools.product([0,3,16,"t2","cS"],repeat=j): chk("tuple",t,["tuple",["k%d"%i for i in range(j)]],t,(sum(map(h,t))+j+1,j+1))
for k,v in sorted(ok.items()): print("%-22s %d ok"%(k,v))
print("rows",len(ok),"runs ok",sum(ok.values()),"mismatch",len(bad))
for b in bad[:4]: print("  ",b)
