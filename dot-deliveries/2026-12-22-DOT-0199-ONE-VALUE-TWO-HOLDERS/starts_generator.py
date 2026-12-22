"""Author-created starts after evaluator freeze. No external or inherited code."""
import json
from pathlib import Path
def lit(x="x"):return ("literal",x)
def local(x):return ("local",x)
def tup(*xs):return ("tuple",xs)
def con(x,alt=1,choice="a"):return ("case",choice,alt,x)
def let(n,x,y):return ("let",n,x,y)
def analysis(x,b,y):return ("analysis",x,b,y)
def call(d,*args):return ("call",d,args)
def length(x):return ("length",x)
def get(x,y):return ("get",x,y)
def prim(op,x,y):return ("prim",op,x,y)
class Build:
    def __init__(self):self.defs={};self.fnum=0
    def mkdef(self,d,params,expr,patterns=None):
        sites={};i=0
        def walk(a,scope):
            nonlocal i
            o="n"+str(i);i+=1;op=a[0];s=d+"."+o
            if op=="literal":n=[op,a[1]]
            elif op=="local":n=[op,scope[a[1]]]
            elif op=="let":n=[op,walk(a[2],scope),walk(a[3],{**scope,a[1]:s})]
            elif op=="analysis":n=["case_of",walk(a[1],scope),"a",[[1,walk(a[3],{**scope,a[2]:s+".b0"})]],walk(lit(),scope)]
            elif op=="tuple":n=[op,[walk(x,scope) for x in a[1]]]
            elif op=="case":n=[op,a[1],a[2],walk(a[3],scope)]
            elif op=="call":n=[op,a[1],[walk(x,scope) for x in a[2]]]
            elif op=="length":n=[op,walk(a[1],scope)]
            elif op=="get":n=[op,walk(a[1],scope),walk(a[2],scope)]
            elif op=="prim":n=[op,a[1],[walk(a[2],scope),walk(a[3],scope)]]
            else:raise ValueError(op)
            sites[o]=n;return o
        if patterns is None:
            root=walk(expr,{p:d+"."+p for p in params})
            self.defs[d]={"parameters":params,"sites":sites,"root":root}
        else:
            rules=[]
            def names(p):
                return [p[1]] if p[0]=="var" else [v for c in p[3] for v in names(c)]
            for k,(pats,body) in enumerate(patterns):
                sc={v:d+".r"+str(k)+"."+v for p in pats for v in names(p)}
                r=walk(body,sc);rules.append({"patterns":pats,"body":r})
            self.defs[d]={"parameters":params,"sites":sites,"rules":rules}
    def helper(self, ruled,expr=None,patterns=None):
        self.fnum+=1;d="f"+str(self.fnum)
        if ruled:
            self.mkdef(d,["p","q"],None,patterns or [([["var","u"],["var","v"]],expr)])
        else:self.mkdef(d,["p","q"],expr)
        return d
    def wrapper(self,k,K):
        if k=="L":return let("q",lit(),K)
        if k=="F":return tup(lit(),K)
        if k=="A":return call(self.helper(False,local("p")),lit(),K)
        if k=="B":return analysis(con(lit()),"arm",K)
        if k=="V":return call(self.helper(True,K),lit(),lit())
        raise ValueError(k)
    def nest(self,seq,inner):
        for k in reversed(seq):inner=self.wrapper(k,inner)
        return inner
    def make(self,id,expr,profile,pool=None,description=""):
        self.mkdef("d",["p"],expr)
        pool=pool or {"x":1}
        doc={"batch":"holder-model","start":id,
             "context":{"admission":"A","admission_map":"A","build":"B","descriptors":{"canonical":"K","hash":"H","profile":profile},"export":"b","program":id,"schedule":"no-external-interruption","scope":"serial-root"},
             "pool":pool,"admissions":{"h":"x"},"offered":["h"],"grant":{"W":10000,"C":10000},
             "declarations":[["a",2]],"program":{"entry":"d","definitions":self.defs},"builtin_pool":[x for x,v in pool.items() if isinstance(v,list)],"selection":["d","entry",1]}
        return {"id":id,"description":description,"doc":doc}
def panel():
    out=[]
    def add(desc, expr, profile="a3a-pair",pool=None,b=None):
        b=b or Build(); out.append(b.make(f"H{len(out)+1:02}",expr,profile,pool,desc))
    add("Direct pooled read with entry parameter",local("p"))
    add("Two simultaneously scoped locals alias; result outlives let",let("l",local("p"),local("l")))
    add("Two ordered tuple positions share one value",tup(lit(),lit()))
    add("Two different case keys have one payload",tup(con(lit(),0),con(lit(),1)))
    add("Selector result equals index and one stored field",get(lit("t"),lit()),pool={"x":1,"t":["tuple",["x","x"]]})
    add("Separate equal tuple formation events, logical hit",tup(tup(lit()),tup(lit())))
    b=Build();f=b.helper(False,local("p"));add("Two ordered equal call positions and distinct callee parameters",call(f,lit(),lit()),b=b)
    b=Build();f=b.helper(False,local("p"));add("Pending argument spans a nested tuple",call(f,lit(),tup(lit(),lit())),b=b)
    b=Build();f=b.helper(False,local("p"));add("Pending field spans a nested call",tup(lit(),call(f,lit(),lit())),b=b)
    add("Nested mapped arm variables alias",analysis(con(lit()),"b",analysis(con(lit()),"c",local("b"))),"a3b-pair")
    b=Build();f=b.helper(True,local("u"));add("Aliased ordered arguments match two distinct variables",call(f,lit(),lit()),"a3b-pair",b=b)
    b=Build();f=b.helper(True,None,[([["con","a",1,[["var","u"]]],["var","v"]],local("v"))]);add("Constructor variable and direct variable name one payload",call(f,con(lit()),lit()),"a3b-pair",b=b)
    b=Build();f=b.helper(True,None,[([["con","a",1,[]],["var","v"]],local("v"))]);add("Unmatched ordered duplicates remain through failure projection",tup(lit(),call(f,lit(),lit())),"a3b-pair",b=b)
    add("Nested three-plus tuple and case holders in scope",let("t",tup(lit(),lit()),let("c",con(lit()),tup(lit(),local("t"),local("c")))))
    for seq in ("LFABV","VBAFL","LAFVB","BVLFA"):
        b=Build();z=b.nest(seq,lit())
        z=let("t",tup(lit(),lit()),let("c",con(lit()),z))
        add("Cross-context nesting "+seq,z,"a3b-pair",b=b)
    for seq in ("LFA","AFL"):
        b=Build();z=b.nest(seq,lit());z=let("t",tup(lit(),lit()),let("c",con(lit()),z))
        add("A3a-only cross-context nesting "+seq,z,b=b)
    add("One mapped arm releases before its returned reference",analysis(con(lit()),"b",local("b")),"a3b-pair")
    add("Nested let returns prior field through selector",let("t",tup(lit(),lit()),get(local("t"),lit())))
    add("Built-in empty and none references from admission; wrong-kind length",tup(length(lit()),length(tup())))
    add("Compare on two separately paid equal operands",prim("compare",lit(),lit()))
    add("Outside analysis returns bare none to tuple field",tup(lit(),analysis(lit(),"b",local("b"))),"a3b-pair")
    add("Separate tuple and case keys reference same fresh compound",let("x0",tup(lit()),tup(local("x0"),con(local("x0")))))
    add("Two names formed apart with unequal keys, same payload",tup(con(lit(),0),con(lit(),1)))
    add("Arithmetic and selector pending operand: small exact widths",prim("add",lit(),lit()))
    return out
def main():
    p=Path(__file__).resolve().parent
    data=panel()
    assert len(data)<=30
    for x in data:
        (p/"starts"/(x["id"]+".json")).write_text(json.dumps(x["doc"],separators=(",",":"),ensure_ascii=False)+"\n",encoding="utf8")
    (p/"STARTS.json").write_text(json.dumps([{"id":x["id"],"description":x["description"]} for x in data],indent=2)+"\n",encoding="utf8")
if __name__=="__main__":main()
