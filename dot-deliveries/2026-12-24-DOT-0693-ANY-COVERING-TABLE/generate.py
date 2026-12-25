"""Static E4 source graph for ordinary mathematical covering-table inputs."""
import sys,json,pathlib,hashlib
T=json.loads(pathlib.Path(sys.argv[1]).read_text())
W=json.loads(pathlib.Path(sys.argv[2]).read_text())
out=pathlib.Path(sys.argv[3]);out.mkdir(exist_ok=True)
def N(s,n):return (s,"nat",n)
def V(s,i):return (s,"local",i)
def Y(s):return (s,"literal","yes")
def Z(s):return (s,"literal","no")
def P(s,o,l,r):return (s,"prim",o,l,r)
def C(s,i,*es):return (s,"call",i,es)
def G(s,t,i):return (s,"get",t,i)
def L(s,t):return (s,"length",t)
def Rem(s,x,y):return G(s+"get",P(s+"div","divmod",x,y),N(s+"one",1))
def Dec(s,x):return P(s+"sub","sub",x,N(s+"one",1))
def Gate(s,ch,j,test,g,b):return (s,"case_of",ch,j,test,g,b)
mod=Gate("base","order",1,P("cmp","compare",V("k",1),N("zero",0)),
 Rem("end",V("x0",3),V("p0",1)),
 C("again",0,V("p1",0),Dec("dec",V("k1",1)),V("y1",3),Rem("next",P("sum","add",V("x1",2),V("y2",3)),V("p2",0))))
checks=["gt1","ltA","ltB","stepPos","firstLt","divides","atFirst","atStep"]
tag=[2,0,0,2,0,1,1,1]
def rowSub(c,i,s):
 v=lambda j,k:V(s+k,i+j)
 z=lambda n,k:N(s+k,n)
 if c=="gt1":l,r=v(3,"p"),z(1,"one")
 elif c=="ltA":l,r=v(3,"p"),v(0,"a")
 elif c=="ltB":l,r=v(3,"p"),v(1,"b")
 elif c=="stepPos":l,r=v(5,"s"),z(0,"zero")
 elif c=="firstLt":l,r=v(4,"r"),v(5,"s")
 elif c=="divides":l,r=Rem(s+"r0",v(2,"M"),v(5,"s")),z(0,"zero")
 elif c=="atFirst":l,r=C(s+"rec",0,v(3,"p"),v(4,"r"),v(0,"a"),v(1,"b")),z(0,"zero")
 elif c=="atStep":l,r=C(s+"rec",0,v(3,"p"),v(5,"s"),z(0,"zero0"),z(1,"one")),z(0,"zero")
 else:raise ValueError(c)
 return P(s+"cmp","compare",l,r)
def row(n):
 if n==len(checks):return Y("yes"+str(n))
 s="c"+str(n)+"_"
 return Gate(s+"gate","order",tag[n],rowSub(checks[n],n,s),row(n+1),Z(s+"no"))
def F(s,rows,k,idx):return G(s+"field",G(s+"row",V(s+"rows",rows),Dec(s+"k",V(s+"index",k))),N(s+"fieldIndex",idx))
all_=Gate("base","order",1,P("cmp","compare",V("k",4),N("zero",0)),Y("yes"),
 Gate("test","truth",1,C("rowCall",1,V("a",0),V("b",1),V("M",2),F("p",3,4,0),F("r",3,4,1),F("s",3,4,2)),
 C("again",2,V("a1",1),V("b1",2),V("M1",3),V("rs",4),Dec("dec",V("k1",5))),Z("no")))
has=Gate("base","order",1,P("cmp","compare",V("k",2),N("zero",0)),Z("no"),
 Gate("test","order",1,P("cmpR","compare",Rem("rem",V("i",1),F("s",0,2,2)),F("r",0,2,1)),Y("yes"),
 C("again",3,V("rs",0),V("i1",1),Dec("dec",V("k1",2)))))
cover=Gate("base","order",1,P("cmp","compare",V("k",2),N("zero",0)),Y("yes"),
 Gate("test","truth",1,C("hasCall",3,V("rs",0),Dec("dec0",V("k1",2)),V("L",1)),
 C("again",4,V("rs1",1),V("L1",2),Dec("dec1",V("k2",3))),Z("no")))
def I(s,i,j):return G(s+"get",V(s+"input",i),N(s+"index",j))
main=Gate("Mpos","order",2,P("cmpM","compare",I("M0",0,2),N("zero",0)),
 Gate("all","truth",1,C("allCall",2,I("a",1,0),I("b",1,1),I("M1",1,2),I("rows",1,3),L("len",I("rows2",1,3))),
 C("coverCall",4,I("rows3",2,3),L("len1",I("rows4",2,3)),I("M2",2,2)),Z("noAll")),Z("noM"))
entries=[("modRec",["p","k0","x","y"],mod),("row",["a0","b0","M0","p0","r0","s0"],row(0)),("all",["a0","b0","M0","rows0","k0"],all_),("has",["rows0","i0","k0"],has),("cover",["rows0","L0","k0"],cover),("main",["p"],main)]
# Avoid parameter/site collisions: the source numeric index is fixed; these parameter names are wire-only.
entries=[(f,[f"arg{i}" for i in range(len(ps))],e) for f,ps,e in entries]
names=[e[0] for e in entries]
pool={"empty":["tuple",[]],"yes":["case","truth",2,1,"empty"],"no":["case","truth",2,0,"empty"]}
def installNat(n):
 label="c"+str(n);pool[label]=n;return label
def compileDef(f,ps,expr):
 sites={}
 def go(v,scope):
  s,o,*a=v;assert s not in sites
  if o=="nat":node=["literal",installNat(a[0])]
  elif o=="literal":node=["literal",a[0]]
  elif o=="local":node=["local",scope[a[0]]]
  elif o=="prim":node=["prim",a[0],[go(a[1],scope),go(a[2],scope)]]
  elif o=="call":node=["call",names[a[0]],[go(e,scope) for e in a[1]]]
  elif o=="get":node=["get",go(a[0],scope),go(a[1],scope)]
  elif o=="length":node=["length",go(a[0],scope)]
  elif o=="case_of":
   ch,j,sub,g,b=a
   node=["case_of",go(sub,scope),ch,[[j,go(g,[f+"."+s+".b0"]+scope)]],go(b,scope)]
  else:raise ValueError(o)
  sites[s]=node;return s
 root=go(expr,[f+"."+p for p in ps])
 return {"parameters":ps,"root":root,"sites":sites}
prog={"program":{"entry":"main","definitions":{f:compileDef(f,ps,e) for f,ps,e in entries}},"declarations":[],"builtin_pool":[],"pool":pool}
def raw(j):return (json.dumps(j,separators=(",",":"),ensure_ascii=False)+"\n").encode()
(out/"program.json").write_bytes(raw(prog))
def bits(n):return max(1,n.bit_length())
def grant(a,b,M,rs):
 B=max(map(bits,[a,b,M,len(rs),1]+[v for r in rs for v in r]));H=B+2
 E=1024*(len(rs)+1)*(M+1)+1
 Q=H*H+20*H+8*bits(4*H+4)+32
 return {"W":E*Q,"C":E*(2*H+4)}
def start(name,a,b,M,rs,expected):
 vals=pool.copy(); by={json.dumps(v,separators=(",",":")):k for k,v in vals.items()}
 def install(v):
  if type(v)==int:node=v
  else:node=["tuple",[install(x) for x in v]]
  k=json.dumps(node,separators=(",",":"))
  if k in by:return by[k]
  name="input_"+str(len(vals));vals[name]=node;by[k]=name;return name
 root=install([a,b,M,rs]);g=grant(a,b,M,rs)
 doc={"batch":"cover693","start":name,"context":{"admission":"cover693","admission_map":"cover693-map","build":"cover693","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"cover693","schedule":"no-external-interruption","scope":"serial-root"},"pool":vals,"admissions":{"input":root},"offered":["input"],"grant":g,"declarations":[],"program":prog["program"],"selection":["main","entry",1],"builtin_pool":[]}
 (out/("start-"+name+".json")).write_bytes(raw(doc))
 return {"name":name,"expected":expected,"grant":g,"rows":len(rs),"M":M}
records=[start("pair-yes",T["a"],T["b"],T["M"],[r[:3] for r in T["rows"]],"yes"),
 start("pair-no",W["a"],W["b"],W["M"],W["rows"],"no"),
 start("small-yes",4,6,3,[[2,0,3],[2,1,3],[2,2,3]],"yes"),
 start("small-no",4,6,3,[[2,0,3],[2,1,3],[2,1,3]],"no")]
(out/"PREDICTIONS.json").write_text(json.dumps(records,indent=2)+"\n")
print("source sites",[(f,len(d["sites"])) for f,d in prog["program"]["definitions"].items()])
