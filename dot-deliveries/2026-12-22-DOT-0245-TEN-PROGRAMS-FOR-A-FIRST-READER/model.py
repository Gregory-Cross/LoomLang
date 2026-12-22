"""Fresh bounded desk model of the ten tutorial starts only.

Sources: E3-a,b,c,e; PI Document. No actual evaluator or descriptor reader.
Use normalized values ("tuple", fields...) and ("case", choice, number, payload).
"""
import itertools
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_EVENTS = 2000
MAX_DEPTH = 80
DIGEST = "e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e"

def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")

# The notation below is just an authoring aid, not Loom source syntax.
def local(b): return ("local", b)
def lit(r): return ("literal", r)
def prim(op,a,b): return ("prim", op,a,b)
def tup(*args): return ("tuple", *args)
def get(t,i): return ("get",t,i)
def call(name,*args): return ("call",name,*args)
def let(x,init,body): return ("let",x,init,body)
def analysis(subject,*arms): return ("case_of",subject,*arms)

def definition(params, tree):
    sites = {}
    def walk(node, scope):
        op,*rest = node
        i="s"+str(len(sites)+1)
        sites[i]=None
        if op=="local":
            assert rest[0] in scope
            out=[op,scope[rest[0]]]
        elif op=="literal":
            out=[op,rest[0]]
        elif op=="prim":
            out=[op,rest[0],[walk(a,scope) for a in rest[1:]]]
        elif op=="tuple":
            out=[op,[walk(a,scope) for a in rest]]
        elif op=="get":
            out=[op,*[walk(a,scope) for a in rest]]
        elif op=="call":
            out=[op,rest[0],[walk(a,scope) for a in rest[1:]]]
        elif op=="let":
            name,init,body=rest
            out=[op,walk(init,scope),walk(body,{**scope,name:"DEF."+i})]
        elif op=="case_of":
            subject,*arms=rest
            assert len(arms)==3
            out=[op,walk(subject,scope),"order",[[k,walk(a,scope)] for k,a in enumerate(arms)],None]
        else: raise AssertionError(op)
        sites[i]=out
        return i
    root=walk(tree,{p:"DEF."+p for p in params})
    return {"parameters":params,"sites":sites,"root":root}

def make(n,pool,offered,main,*,defs=None,profile="a3a-pair",selection=None,grant=(1000,100)):
    definitions={"main":definition(["input"],main),**(defs or {})}
    for name,d in definitions.items():
        for node in d["sites"].values():
            if node[0]=="local":
                node[1]=node[1].replace("DEF.",name+".")
    d=definitions["main"]
    selection=selection or ["main",d["root"],1]
    return {"batch":"dot0245-tutorial-draft","start":f"{n:02d}",
            "context":{"admission":"tutorial-draft","admission_map":"tutorial-map",
                       "build":"UNBOUND-reviewed-image","descriptors":{"canonical":"UNBOUND-canonical-identity",
                       "hash":DIGEST,"profile":profile},"export":"b",
                       "program":f"tutorial-{n:02d}","schedule":"no-external-interruption","scope":"serial-root"},
            "pool":pool,"admissions":{"arg":offered},"offered":["arg"],
            "grant":{"W":grant[0],"C":grant[1]},"declarations":[],
            "program":{"entry":"main","definitions":definitions},"selection":selection,"builtin_pool":[]}

def starts():
    I=local("input")
    A=lambda a,b:prim("add",a,b)
    S=lambda a,b:prim("sub",a,b)
    C=lambda a,b:prim("compare",a,b)
    m=lambda a,b:call("mul",a,b)
    yield make(1,{"seven":7},"seven",I)
    yield make(2,{"two":2,"three":3},"two",A(I,lit("three")))
    yield make(3,{"one":1,"two":2,"three":3},"one",
               let("s",A(I,lit("two")),A(local("s"),lit("three"))),
               selection=["main","s5",1])
    yield make(4,{"one":1,"four":4,"nine":9},"one",tup(I,lit("four"),lit("nine")))
    yield make(5,{"one":1,"four":4,"nine":9,"two":2,"squares":["tuple",["one","four","nine"]]},
               "two",get(lit("squares"),I))
    yield make(6,{"two":2,"five":5},"two",C(I,lit("five")))
    yield make(7,{"two":2,"five":5},"two",
               analysis(C(I,lit("five")),lit("five"),I,I),
               profile="a3b-pair",selection=["main","s2",1])
    # Every triple over the carrier {0,1}, lexicographically.
    parts=[]
    for a,b,c in itertools.product(("zero","one"),repeat=3):
        parts.append(C(m(m(lit(a),lit(b)),lit(c)),m(lit(a),m(lit(b),lit(c)))))
    yield make(8,{"zero":0,"one":1,"row0":["tuple",["zero","one"]],
                  "row1":["tuple",["one","zero"]],"table":["tuple",["row0","row1"]]},
               "zero",tup(*parts),defs={"mul":definition(["x","y"],get(get(lit("table"),local("x")),local("y")))})
    g=definition(["a","b"],analysis(C(local("a"),local("b")),
                  call("g",local("a"),S(local("b"),local("a"))),
                  local("a"),
                  call("g",S(local("a"),local("b")),local("b"))))
    yield make(9,{"six":6,"four":4},"six",call("g",I,lit("four")),defs={"g":g},
               profile="a3b-pair",selection=["g","s2",3])
    yield make(10,{"two":2,"three":3},"two",A(I,lit("three")),grant=(32,2))

class Stop(Exception): pass

def width(x):
    assert type(x)==int and x>=0
    return max(1,x.bit_length())

class Model:
    def __init__(self,doc):
        self.doc=doc
        self.grant=list(doc["grant"].values())
        self.remaining=self.grant[:]
        self.trace=[]
        self.visits=defaultdict(int)
        self.defs=doc["program"]["definitions"]
        self.pool=doc["pool"]
        self.count=0
        self.activation=0
        assert doc["context"]["descriptors"]["profile"] in ("a3a-pair","a3b-pair")
        values=[self.decode(k) for k in self.pool]
        assert len(values)==len(set(values)), "duplicate pooled value"
        for name,d in self.defs.items():
            seen=set()
            def walk(s,scope):
                assert s not in seen # this panel deliberately has no shared sites
                seen.add(s)
                op,*a=d["sites"][s]
                if op=="local": assert a[0] in scope
                elif op=="literal": assert a[0] in self.pool
                elif op=="let": walk(a[0],scope); walk(a[1],scope|{name+"."+s})
                elif op=="case_of":
                    assert doc["context"]["descriptors"]["profile"]=="a3b-pair"
                    assert a[1]=="order" and [x[0] for x in a[2]]==[0,1,2] and a[3] is None
                    walk(a[0],scope)
                    for _,b in a[2]: walk(b,scope)
                elif op=="prim":
                    assert a[0] in ("add","sub","compare")
                    for x in a[1]: walk(x,scope)
                elif op=="get":
                    for x in a: walk(x,scope)
                elif op=="tuple":
                    for x in a[0]: walk(x,scope)
                elif op=="call":
                    assert a[0] in self.defs and len(a[1])==len(self.defs[a[0]]["parameters"])>0
                    for x in a[1]: walk(x,scope)
                else: raise AssertionError(op)
            walk(d["root"],{name+"."+p for p in d["parameters"]})
            assert seen==set(d["sites"])
        d,s,v=doc["selection"]
        assert v>0 and (s=="entry" and d=="main" or self.defs[d]["sites"][s][0] not in ("let","case_of"))
    def decode(self,k,trail=()):
        assert k not in trail
        v=self.pool[k]
        if isinstance(v,int): return v
        assert v[0]=="tuple"
        return ("tuple",*(self.decode(r,trail+(k,)) for r in v[1]))
    def charge(self,d,s,row,w,c,act,*,value=None,detail=None):
        self.count+=1
        assert self.count<MAX_EVENTS
        self.visits[d,s]+=1
        before=self.remaining[:]
        if before[0]<w:
            # E3 arithmetic may lack exact c here; the designated stop is funded.
            assert row not in ("add.natural","sub.natural"), "outside arithmetic work-short scope"
            axis="work"
        elif before[1]<c: axis="construction"
        else: axis=None
        if axis is None: self.remaining=[before[0]-w,before[1]-c]
        event={"site":[d,s,self.visits[d,s]],"invocation":act,"row":row,"request":[w,c],
               "before":before,"debit":[0,0] if axis else [w,c],"available":self.remaining[:],
               "end":("stopped-"+axis) if axis else "Commit"}
        if detail is not None: event["detail"]=detail
        if axis:
            event["deficit"]=[max(0,w-before[0]),max(0,c-before[1])]
        elif value is not None: event["value"]=value
        self.trace.append(event)
        if axis: raise Stop(axis)
        return value
    def invoke(self,name,values,depth):
        assert depth<MAX_DEPTH
        self.activation+=1
        act=self.activation
        d=self.defs[name]
        env={name+"."+p:v for p,v in zip(d["parameters"],values)}
        return self.ev(name,d["root"],env,act,depth)
    def ev(self,d,s,env,act,depth):
        op,*a=self.defs[d]["sites"][s]
        e=lambda u:self.ev(d,u,env,act,depth)
        q=lambda row,w,c,value=None,detail=None:self.charge(d,s,row,w,c,act,value=value,detail=detail)
        if op=="literal": return q("literal.read",1,0,self.decode(a[0]))
        if op=="local": return q("local.read",1,0,env[a[0]],{"binder":a[0]})
        if op=="let":
            x=e(a[0])
            return self.ev(d,a[1],{**env,d+"."+s:x},act,depth)
        if op=="case_of":
            x=e(a[0])
            assert x[0:2]==("case","order")
            selected=dict(a[2])[x[2]]
            self.trace.append({"structural":"analysis.select","definition":d,"occurrence":s,
                               "subject":x,"selected":selected,"invocation":act})
            return e(selected)
        if op=="tuple":
            vals=[e(child) for child in a[0]]
            j=len(vals); h=sum(width(x) if type(x)==int else 1 for x in vals)
            return q("tuple.form",h+j+1,j+1,("tuple",*vals),{"positions":j,"contributions":h})
        if op=="get":
            t,i=(e(x) for x in a)
            assert t[0]=="tuple" and type(i)==int and i<len(t)-1
            return q("get.inside",2+width(i),0,t[1+i],{"slot":i})
        if op=="call":
            args=[e(child) for child in a[1]]
            # All these argument positions return separate paid local/literal, arithmetic or call events.
            q("call.ordinary",1,0,detail={"target":a[0],"args":args})
            return self.invoke(a[0],args,depth+1)
        if op=="prim":
            x,y=(e(child) for child in a[1])
            l,r=width(x),width(y); m=max(l,r); p=width(2*(l+r+2))
            details={"operands":[x,y],"widths":[l,r],"p":p}
            if a[0]=="add":
                result=x+y
                return q("add.natural",l+r+3*(m+1)+4*p,width(result),result,details)
            if a[0]=="sub":
                result=max(x-y,0)
                return q("sub.natural",l+r+l+4*p+2*(m+1),width(result),result,details)
            assert a[0]=="compare"
            tag=0 if x<y else 1 if x==y else 2
            return q("compare.same-width" if l==r else "compare.different-width",
                     l+r+4+4*p+(2*m if l==r else 0),2,("case","order",tag,("tuple",)),details)
        raise AssertionError(op)
    def run(self):
        input_value=self.decode(self.doc["admissions"][self.doc["offered"][0]])
        try:
            self.charge("main","entry","top.entry",1,0,1,value=input_value)
            result=self.invoke("main",[input_value],0)
            end={"result":result}
        except Stop as err:
            end={"stop":{"axis":str(err)}}
        for k in ("public_actions","later_readable_state"): end[k]=[] if k=="public_actions" else {}
        selected=[r for r in self.trace if r.get("site")==self.doc["selection"] and r["end"]=="Commit"]
        assert len(selected)<=1
        sample={"selected_debit":selected[0]["debit"] if selected else [0,0],
                "available":selected[0]["available"] if selected else self.remaining}
        return {"ordinary_normalized":end,"linked_exact_normalized":{**end,**sample},
                "paid":[a-b for a,b in zip(self.grant,self.remaining)],"remaining":self.remaining,
                "priced_attempts":self.count,"trace":self.trace}

empty=("tuple",)
equal=("case","order",1,empty)
expected=[(7,[2,0]),(5,[32,3]),(6,[62,5]),(("tuple",1,4,9),[16,4]),(9,[7,0]),
          (("case","order",0,empty),[28,2]),(5,[29,2]),(("tuple",*(equal for _ in range(8))),[578,25]),
          (2,[177,10]),(None,[3,0])]

def main():
    (HERE/"starts").mkdir(exist_ok=True)
    (HERE/"records").mkdir(exist_ok=True)
    for i,doc in enumerate(starts(),1):
        outcome=Model(doc).run()
        value,paid=expected[i-1]
        assert outcome["ordinary_normalized"].get("result")==value,(i,outcome)
        assert outcome["paid"]==paid,(i,outcome["paid"],paid)
        if i==10: assert outcome["ordinary_normalized"]["stop"]=={"axis":"construction"}
        dump(HERE/"starts"/f"{i:02d}.candidate.json",doc)
        dump(HERE/"records"/f"{i:02d}.normalized.json",outcome)
        print(f"{i:02d}: paid {paid}, attempts {outcome['priced_attempts']}, selection {doc['selection']}; sample {outcome['linked_exact_normalized']['selected_debit']}, {outcome['linked_exact_normalized']['available']}")
    print("10/10 hand results and paid pairs reproduced; no actual reader/installed bytes invoked.")

if __name__=="__main__": main()
