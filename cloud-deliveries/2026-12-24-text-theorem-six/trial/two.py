"""two.py : writes rules-two and rules-jump (.json, .c.txt): the emitter's own text for two small programs with rules"""
import os; os.environ.setdefault("TREE","e4")
from lab import *
V=lambda x:["var",x]; Con=lambda c,j,*p:["con",c,j,list(p)]
def R(body,*ps): return dict(patterns=list(ps),body=body)
def DR(params,*rules,**sites): return dict(parameters=params.split(),rules=list(rules),sites=sites)
two=doc(dict(main=D("x","r",r=["call","pick",["a","b"]],a=L("main.x"),b=K("one")),
  pick=DR("o d",R("s",Con("option",1,V("v")),V("w")),R("e",V("a"),V("b")),s=["prim","add",["s1","s2"]],s1=L("pick.r0.v"),s2=L("pick.r0.w"),e=L("pick.r1.b"))),
  dict(one=1,seven=7),["case","option",2,1,"seven"],1000,1000)
# rules reached by a jump and by a hand-over, a let and a choice inside a body, patterns two deep, a head without a variable, one place without a tag beside it
jump=doc(dict(main=D("x","r",r=["call","down",["a","b"]],a=L("main.x"),b=K("zero")),
  down=DR("l n",R("j",Con("option",1,Con("option",1,V("t"))),V("k")),R("h",Con("option",1,V("t")),V("k")),R("z",Con("option",0),V("k")),R("w",V("t"),V("k")),
     j=["call","down",["j1","j2"]],j1=L("down.r0.t"),j2=["prim","add",["j3","j4"]],j3=L("down.r0.k"),j4=K("two"),
     h=["let","h0","h1"],h0=["prim","add",["h2","h3"]],h2=L("down.r1.k"),h3=K("one"),h1=["call","last",["h4","h5"]],h4=L("down.r1.t"),h5=L("down.h"),
     z=L("down.r2.k"),w=["tuple",["w1","w2"]],w1=L("down.r3.t"),w2=L("down.r3.k")),
  last=DR("a b",R("p",Con("option",0),V("m")),R("q",V("u"),V("m")),p=L("last.r0.m"),q=["call","down",["q1","q2"]],q1=L("last.r1.u"),q2=L("last.r1.m"))),
  dict(zero=0,one=1,two=2,e=["tuple",[]],n=["case","option",2,0,"e"],s1=["case","option",2,1,"n"],s2=["case","option",2,1,"s1"]),["case","option",2,1,"s2"],1000,1000)
if __name__=="__main__":
    for n,d in (("rules-two",two),("rules-jump",jump)):
        (HERE/(n+".json")).write_bytes(raw(d)); (HERE/(n+".c.txt")).write_bytes(a1_emit.emit(raw(d),"production")[0])
        z=run(image(d,harness=False),d); print(n,z.exit,z.err,z.last)
