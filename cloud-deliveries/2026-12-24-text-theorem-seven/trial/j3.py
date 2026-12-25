"""programs with names that nobody gives, values that print alike, deep calls with a plan, one block in several places"""
import joint,lab,copy,sys,json
from joint import go
from two import two,jump,DR,R,V,Con
doc,D,L,K,plan,grant=lab.doc,lab.D,lab.L,lab.K,lab.plan,lab.grant
def cases():
    P=dict(one=1,zero=0)
    def m(**s): return dict(main=D("x","r",**s))
    # a site called as the entry's place, or as the rules'
    e=doc(dict(main=D("x","entry",entry=["tuple",["a","b"]],a=L("main.x"),b=K("one"))),P,5)
    yield "a site named entry in main",e,64
    f=doc(dict(main=D("x","r",r=["call","g",["a"]],a=L("main.x")),g=D("y","entry",entry=["tuple",["a","b"]],a=L("g.y"),b=K("one"))),P,5)
    yield "a site named entry in g",f,64
    for o in ("entry","a"):
        for v in (1,2): yield "plan g.%s %d"%(o,v),plan(f,["g",o,v],"commit"),64; yield "plan main.%s %d"%(o,v),plan(e,["main",o,v],"commit"),64
    u=doc(dict(main=D("x","r",r=["call","g",["a"]],a=L("main.x")),g=DR("y",R("rules.",V("q")),**{"rules.":["tuple",["a","b"]],"a":L("g.r0.q"),"b":K("one")})),P,5)
    yield "a site named rules.",u,64; yield "plan at it",plan(u,["g","rules.",1],"commit"),64
    s=copy.deepcopy(u); s["selection"]=["g","rules.",1]; yield "selected",s,64; yield "selected ",s,64
    # two places that read alike: a.b + c and a + b.c
    t=doc({"main":D("x","r",r=["tuple",["p","q"]],p=["call","a.b",["i"]],q=["call","a",["j"]],i=L("main.x"),j=L("main.x")),"a.b":D("y","c",c=["tuple",["d"]],d=L("a.b.y")),"a":D("y","b.c",**{"b.c":["tuple",["d"]],"d":L("a.y")})},P,5)
    yield "places that read alike",t,64
    for w in (["a","b.c",1],["a.b","c",1],["a","d",1]): yield "plan %s"%w,plan(t,w,"hold"),64
    for bad in ("","?""?/","a\u0085b","%s%n","body","root","/*","*/","//","\u007f","L","u8","0","1","é","𝔸",'""?','name with space',"definition_1"):
        n=bad or "z"
        d=doc({"main":D("x","r"+bad,**{"r"+bad:["call","g"+bad,["a"+bad]],"a"+bad:L("main.x")}),"g"+bad:D("y"+bad,"c",c=["tuple",["d"+bad,"l"]],l=K("k"+bad),**{"d"+bad:L("g"+bad+".y"+bad)})},{"k"+bad:3},5); yield "names with %r"%bad,d,64
    # two values that print alike
    c1=m(r=L("main.x")); A={"P":3,"P.0(1),P":3}
    one=doc(c1,dict(one=1,two=2,a=["case","P",3,0,"one"],b=["case","P",3,0,"two"]),["tuple",["a","b"]]); one["declarations"]=A
    other=doc(c1,dict(two=2,a=["case","P.0(1),P",3,0,"two"]),["tuple",["a"]]); other["declarations"]=A
    yield "prints alike, one",one,64; yield "prints alike, other",other,64
    for nm,inp in (("no",0),("yes",1)):
        yield "two arms, "+nm,doc(dict(main=D("x","r",r=["case_of","s","truth",[[1,"a"],[0,"b"]],None],s=["case","truth",inp,"t"],t=L("main.x"),a=L("main.r.b0"),b=["tuple",["c"]],c=L("main.r.b1"))),dict(one=1),5),64
    # one block for all: the input as several arguments, as subject and payload; a payload that is the rule's other argument
    x=doc(dict(main=D("x","r",r=["call","f",["a","b","c"]],a=L("main.x"),b=L("main.x"),c=L("main.x")),
        f=DR("p q s",R("k",Con("option",1,V("u")),V("v"),Con("option",1,Con("option",1,V("w")))),R("e",V("a"),V("b"),V("c")),k=["call","f",["k1","k2","k3"]],k1=L("f.r0.u"),k2=L("f.r0.w"),k3=L("f.r0.u"),e=["tuple",["e1","e2","e3"]],e1=L("f.r1.a"),e2=L("f.r1.b"),e3=L("f.r1.c"))),
        dict(z=0,s1=["case","option",2,1,"z"],s2=["case","option",2,1,"s1"],s3=["case","option",2,1,"s2"]),["case","option",2,1,"s3"])
    yield "one block in every place",x,64
    for i in ("k","k1","k2","k3"):
        for v in (1,2,3):
            for a in ("before-quote","hold","commit"): yield "one block, plan %s %d %s"%(i,v,a),plan(x,["f",i,v],a),64
    # the build's limit of calls, with a plan just there
    for q in (2,3,4):
        for nm in ("nested","mutual"):
            d=lab.four(lab.own(nm,6)); yield "%s depth %d"%(nm,q),d,q
            for (g,o) in lab.call_sites(d):
                for v in (1,2,3):
                    for a in ("before-quote","hold","commit"): yield "%s depth %d plan %s.%s %d %s"%(nm,q,g,o,v,a),plan(d,[g,o,v],a),q
if __name__=="__main__":
    C=list(cases()); go(C)
