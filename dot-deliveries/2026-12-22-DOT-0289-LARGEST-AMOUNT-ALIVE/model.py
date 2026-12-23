"""Tiny source-aligned model; outputs custom owner ledger, never a native program."""
import json, hashlib
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent
MAXROWS=500
MAXNODES=60
def Node(kind, value=None, children=()):
    return {"kind":kind,"value":value,"children":list(children)}
def bits(n):return max(1,n.bit_length())
def cost(n):return bits(n["value"]) if n["kind"]=="nat" else 1+len(n["children"])
def A(op,*args):return [op,*args]
def assemble(name,body,fn=None,pool=None,grant=(200,50),schedule=None,source="E3-f reconstruction"):
    pool={"empty":Node("tuple"),"none":Node("case",["option",0],["empty"]),
          "one":Node("nat",1),"seven":Node("nat",7), **(pool or {})}
    f={"main":{"params":["x"],"body":body},**(fn or {})}
    return {"name":name,"source":source,"entry":"main","input":"one","pool":pool,
           "grant":list(grant),"schedule":schedule,"functions":f}
L=lambda n:A("local",n)
K=lambda n:A("lit",n)
# Each AST occurrence has a position-derived site ID; values kept at scope until exit.
def panel():
    return [
    assemble("MixA-like",A("let","a",A("add",L("x"),K("one")),A("tuple",L("a"),A("compare",L("a"),K("seven"))))),
    assemble("MixB-like",A("analysis",A("case",["a",1],K("seven")),"a",1,"v",A("case",["a",0],A("add",L("v"),K("one"))),K("one"))),
    assemble("Repeat-F-like",A("let","a",A("tuple",L("x")),A("tuple",L("a"),L("a")))),
    assemble("ZeroSeed-like",A("tuple",A("sub",L("x"),K("one")),A("sub",L("x"),K("one"))),pool={"zero":Node("nat",0)}),
    assemble("ZeroNew-like",A("tuple",A("sub",L("x"),K("one")),A("sub",L("x"),K("one")))),
    assemble("BareArg-like",A("call","id",A("analysis",K("seven"),"a",1,"v",L("v"),K("one"))),fn={"id":{"params":["p"],"body":L("p")}}),
    assemble("Fail-like",A("call","bad",A("tuple",L("x")),A("tuple",K("one"))),fn={"bad":{"params":["p","q"],"unmatched":True}}),
    assemble("CallShort-like",A("call","bad",L("x")),fn={"bad":{"params":["p"],"unmatched":True}},grant=(2,0)),
    assemble("Construction-cut",A("tuple",L("x"),K("seven")),grant=(30,2)),
    assemble("AfterCommit-stop",A("tuple",A("tuple",L("x")),K("seven")),schedule={"site":"main/0","edge":"commit"})]
def canonical(d):return json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
class End(Exception):pass
class Run:
    def __init__(self,d):
        self.d=d;self.rows=[];self.nodes={};self.holders={};self.frames=[];self.counter=0;self.fcounter=0;self.ncounter=0;self.seen=set()
        self.W,self.C=d["grant"];self.built=0;self.visits=Counter();self.status=None
        actions=[]
        for p in d["pool"]:
            actions.append(["new",p,d["pool"][p]])
            actions.append(["retain","pool:"+p,p])
        self.emit("init",actions)
    def newtmp(self):
        self.counter+=1;return "tmp:"+str(self.counter)
    def newnode(self):
        self.ncounter+=1;return "fresh:"+str(self.ncounter)
    def reach(self):
        todo=list(self.holders.values());s=set()
        while todo:
            x=todo.pop()
            if x not in s:s.add(x);todo+=self.nodes[x]["children"]
        return s
    def content(self,x):
        n=self.nodes[x]
        return [n["kind"],n["value"],[self.content(c) for c in n["children"]]]
    def snap(self):
        live=self.reach()
        sizes=sum(cost(self.nodes[x]) for x in live)
        # Equal-content collapse is a comparison metric, not a different holder graph.
        unique={json.dumps(self.content(x)):cost(self.nodes[x]) for x in live}
        slots=sum(t.startswith("bind:") for t in self.holders)
        return {"value_cells":sizes,"content_cells":sum(unique.values()),"frames":len(self.frames),"bindings":slots,
                "amount":sizes+len(self.frames)+slots,"content_amount":sum(unique.values())+len(self.frames)+slots,
                "holders":len(self.holders),"live_nodes":len(live),"built":self.built,"available":[self.W,self.C]}
    def emit(self,kind,actions=(),**fields):
        assert len(self.rows)<MAXROWS
        for a in actions:
            op=a[0]
            if op=="new":
                assert a[1] not in self.seen and len(self.seen)<MAXNODES
                self.seen.add(a[1]);self.nodes[a[1]]=a[2]
            elif op=="retain":self.holders[a[1]]=a[2]
            elif op=="move":self.holders[a[2]]=self.holders.pop(a[1])
            elif op=="drop":del self.holders[a[1]]
            elif op=="open":self.frames.append(a[1])
            elif op=="close":assert self.frames.pop()==a[1]
            else:raise AssertionError(a)
        if kind=="commit":
            self.W-=fields["pair"][0];self.C-=fields["pair"][1];self.built+=fields["pair"][1]
        s=self.reach()
        self.nodes={x:self.nodes[x] for x in s}
        self.rows.append(dict(kind=kind,actions=list(actions),**fields,snapshot=self.snap()))
    def end(self,kind,**fields):
        self.status=kind
        self.emit("terminal",[],end=kind,**fields);raise End
    def pay(self,row,site,frame,operands,price,actions):
        self.visits[site]+=1;v=self.visits[site]
        # A normalized oracle computes C for all events for testing, not a claim
        # that a real work-refusal record measured that result.
        request=list(price)
        sched=self.d["schedule"]
        hit=sched is not None and sched["site"]==site
        if hit and sched["edge"]=="before":self.end("scheduled",site=site,visit=v,edge="before")
        if self.W<price[0] or self.C<price[1]:
            self.emit("refuse",[],row=row,site=site,frame=frame,visit=v,operands=operands,
                      pair=request,axis="work" if self.W<price[0] else "construction")
            self.end("stop",site=site,visit=v,axis="work" if self.W<price[0] else "construction")
        if hit and sched["edge"]=="hold":self.end("scheduled",site=site,visit=v,edge="hold",released=request)
        self.emit("commit",actions,row=row,site=site,frame=frame,visit=v,operands=operands,pair=request)
        if hit and sched["edge"]=="commit":self.end("scheduled",site=site,visit=v,edge="commit")
    def ref(self,t):return self.holders[t]
    def h(self,n):return bits(n["value"]) if n["kind"]=="nat" else 1
    def natops(self,op,x,y):
        a,b=self.h(x),self.h(y);m=max(a,b);p=bits(2*(a+b+2))
        if x["kind"]!="nat" or y["kind"]!="nat":return op+".wrong-kind",(a+b+1,0),None
        x,y=x["value"],y["value"]
        if op=="add":n=x+y;return op+".natural",(a+b+3*(m+1)+4*p,bits(n)),Node("nat",n)
        if op=="sub":n=max(x-y,0);return op+".natural",(a+b+a+4*p+2*(m+1),bits(n)),Node("nat",n)
        return "compare."+("same-width" if a==b else "different-width"),(a+b+4+4*p+(2*m if a==b else 0),2),Node("case",["order",0 if x<y else 1 if x==y else 2],["empty"])
    def invoke(self,f,frame,env):
        spec=self.d["functions"][f]
        if spec.get("unmatched"):
            args=[env[p] for p in spec["params"]]
            refs=[self.ref(k) for k in args]
            self.emit("failure.transfer",[["move",t,"failure:"+str(i)] for i,t in enumerate(args)],arguments=refs)
            self.end("failure",definition=f,arguments=refs)
        out=self.ev(spec["body"],f,frame,env)
        drops=[["drop",t] for t in reversed(list(env.values()))]
        self.emit("return",drops+[["close",frame]])
        return out
    def ev(self,e,site,frame,env):
        op=e[0];out=self.newtmp()
        if op in ("lit","local"):
            source="pool:"+e[1] if op=="lit" else env[e[1]]
            self.pay("literal.read" if op=="lit" else "local.read",site,frame,[source],(1,0),[["retain",out,self.ref(source)]])
        elif op=="let":
            t=self.ev(e[2],site+"/0",frame,env)
            dst=f"bind:{frame}:{e[1]}:{site}"
            self.emit("let.bind",[["move",t,dst]])
            out=self.ev(e[3],site+"/1",frame,{**env,e[1]:dst})
            self.emit("let.exit",[["drop",dst]])
        elif op=="analysis":
            t=self.ev(e[1],site+"/0",frame,env);n=self.nodes[self.ref(t)]
            if n["kind"]=="case" and n["value"][0]==e[2] and n["value"][1]==e[3]:
                dst=f"bind:{frame}:{e[4]}:{site}"; self.emit("analysis.select",[["retain",dst,n["children"][0]],["drop",t]],route="mapped")
                out=self.ev(e[5],site+"/1",frame,{**env,e[4]:dst});self.emit("analysis.exit",[["drop",dst]])
            elif n["kind"]=="case" and n["value"][0]==e[2]:
                self.emit("analysis.select",[["drop",t]],route="else")
                out=self.ev(e[6],site+"/2",frame,env)
            else:self.emit("analysis.select",[["retain",out,"none"],["drop",t]],route="outside")
        elif op=="call":
            args=[self.ev(x,site+"/"+str(i),frame,env) for i,x in enumerate(e[2:])]
            self.pay("call.ordinary",site,frame,args,(1,0),[])
            self.fcounter+=1;child="f"+str(self.fcounter)
            bindings={p:f"bind:{child}:{p}" for p in self.d["functions"][e[1]]["params"]}
            self.emit("call.transfer",[["open",child]]+[["move",t,u] for t,u in zip(args,bindings.values())],target=e[1])
            out=self.invoke(e[1],child,bindings)
        else:
            args=[self.ev(a,site+"/"+str(i),frame,env) for i,a in enumerate(e[2:] if op=="case" else e[1:])]
            ids=[self.ref(t) for t in args]; ns=[self.nodes[n] for n in ids]
            if op=="tuple":row="tuple.form";n=Node("tuple",None,ids);q=(sum(map(self.h,ns))+len(ns)+1,len(ns)+1)
            elif op=="case":row="case.form";n=Node("case",e[1],ids);q=(self.h(ns[0])+2,2)
            elif op in ("add","sub","compare"):row,q,n=self.natops(op,*ns)
            else:raise AssertionError(op)
            if n is None:actions=[["retain",out,"none"]]
            else:
                a=self.newnode();actions=[["new",a,n],["retain",out,a]]
            self.pay(row,site,frame,args,q,actions)
            self.emit("drop.operands",[["drop",t] for t in reversed(args)])
        return out
    def execute(self):
        try:
            self.pay("top.entry","entry",None,["pool:"+self.d["input"]],(1,0),
                     [["open","f0"],["retain","bind:f0:x",self.d["input"]]])
            t=self.invoke("main","f0",{"x":"bind:f0:x"})
            self.emit("result.transfer",[["move",t,"result"]])
            self.end("return",result=self.ref("result"))
        except End:
            pass
        # Explicit terminal projection surface is retained until final cleanup.
        while self.frames:
            f=self.frames[-1]
            toks=[t for t in self.holders if t.startswith("bind:"+f+":")]
            self.emit("unwind.frame",[["drop",x] for x in reversed(toks)]+[["close",f]])
        self.emit("cleanup",[["drop",x] for x in reversed(list(self.holders)) if not x.startswith("pool:")])
        self.emit("close.pool",[["drop",x] for x in reversed(list(self.holders))])
        self.emit("closed",[])
        return {"name":self.d["name"],"document_sha256":hashlib.sha256(canonical(self.d)).hexdigest(),"rows":self.rows}
if __name__=="__main__":
    ds=panel();rs=[Run(d).execute() for d in ds]
    (P/"DOCUMENTS.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in ds))
    # One row per case file, bounded and human-readably indexed.
    for i,x in enumerate(rs,1):(P/("RECORD-%02d.json"%i)).write_text(json.dumps(x,indent=1,ensure_ascii=False)+"\n")
    print("cases",len(ds),"atomic rows",sum(len(x["rows"]) for x in rs))
