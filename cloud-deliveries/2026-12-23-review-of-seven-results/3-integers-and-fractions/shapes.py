"""Task: every public function of both libraries with wrong shapes at every argument place, and wrong envelopes.
usage: shapes.py own|ref [plant]   own: both the command and the direct call of the function, my evaluator.
ref: the same commands and direct calls on the reference evaluator, value and price compared with mine."""
from oracle import *
from collections import Counter
r=z(3); half=(z(1),2)
W={SIGN:[5,0,Case("truth",1,()),Case("truth",0,3),(z(3),),Case("zrow",0,z(3)),Case("zrow",1,()),Case("zrow",0,(3,)),Case("option",1,z(3)),Case("order",1,()),(0,3),Case("zrow",1,Case("order",1,())),(z(0),1),()],
 NAT:[z(3),z(-1),Case("truth",1,()),Case("order",1,()),Case("order",2,()),(3,),(),Case("option",1,3),(z(3),1),Case("order",0,3),((),())],
 FR:[z(1),1,(1,2),(2,z(1)),(z(1),0),(z(-1),0),(z(0),0),(z(2),4),(z(-4),6),(z(0),5),half+(1,),(z(1),),(),Case("qout",0,half),(half,),(Case("zrow",0,()),1),(z(1),z(2)),(z(1),Case("order",1,())),(half,2),(Case("truth",1,()),1)]}
W[RAW]=[x for x in W[FR] if not(tup(x) and state(x,True)==0)]
GOOD={"fromnat":[4],"neg":[z(4)],"size":[z(4)],"check":[z(-7),z(3),z(-3),z(2)],"q_fromint":[z(4)],"q_read":[(z(4),6)],"q_gcdpublic":[12,18],"q_harmeach":[3],"q_harmfinal":[3],
 "q_checkadd":[half,(z(1),3),(z(5),6),z(-1),z(1)],"q_checkmul":[half,(z(2),3),(z(1),3),z(1),z(0)],"q_solve":[fr(Q(x)) for x in(1,2,3,4,5,6)]}
def good(op,kinds): return GOOD.get(op) or [half,(z(-2),3)][:len(kinds)] if op.startswith("q_") else GOOD.get(op) or [z(0),z(5)]
def refusal(op): return 0 if "check" in op else BAD if op.startswith("q_") else NONE
def cases():
    for doc,L in(("integer-F.json",INT),("fraction-F.json",FRA)):
        for op,kinds in L:
            g=good(op,kinds); assert right(op,g)!=refusal(op)
            if len(kinds)==1: yield doc,op,"good",g,cmd(op,g),right(op,g)
            else: yield doc,op,"good",g,cmd(op,g),right(op,g)
            for i,k in enumerate(kinds):
                for w in W[k]:
                    xs=g[:i]+[w]+g[i+1:]; e=right(op,xs); assert e==refusal(op) or (e==ZERO and w[1]==0),(op,xs)
                    yield doc,op,"place %d"%(i+1),xs,cmd(op,xs),e
            # envelopes, command only (xs None)
            c=cmd(op,g); mk=lambda p:Case(c.name,c.tag,p); other="qcmd" if c.name=="zcmd" else "zcmd"
            E=[mk(())]
            if len(kinds)>1: E+=[mk(tuple(g[:-1])),mk(tuple(g)+(g[0],)),mk(tuple(g)+((),)),mk((tuple(g),)),mk(g[0]),mk(7),mk(Case("order",1,())),mk(Case("option",1,tuple(g))),mk(Case(c.name,c.tag,tuple(g)))]
            else: E+=[mk((g[0],)),mk((g[0],g[0])),mk(c),mk(Case("order",1,()))]
            for v in E: yield doc,op,"envelope",None,v,refusal(op)
            F=[Case("order",1,c.payload),Case("option",1,c.payload),c.payload if type(c.payload) is not int else (1,)]+([Case("zcmd",c.tag%9,c.payload)] if c.name=="qcmd" else [])
            for v in F: yield doc,op,"foreign command",None,v,NONE
def main():
    how=sys.argv[1]; plant=sys.argv[2] if len(sys.argv)>2 else None; docs={d:load(d) for d in("integer-F.json","fraction-F.json")}
    if plant=="old": docs={"integer-F.json":load("integer-O.json"),"fraction-F.json":load("fraction-O.json")}   # the libraries before the guards
    mach={d:Machine(x) for d,x in docs.items()}; direct={}; N=Counter(); bad=Counter(); miss=[]; per=Counter()
    for doc,op,kind,xs,c,e in cases():
        runs=[("command",docs[doc],mach[doc],c)]
        if xs is not None:
            if op not in direct: x=host(docs[doc],op,len(xs)); direct[op]=(x,Machine(x))
            runs.append(("direct",*direct[op],xs[0] if len(xs)==1 else tuple(xs)))
        for way,d,m,v in runs:
            try: a=m.run(v)
            except Stop as s: a=("stop "+str(s),0,0,0)
            got,exp=(show(a[0]) if type(a[0]) is not str else a[0]),show(e)
            if how=="ref":
                q=reference(d,v); N["runs of the reference"]+=1
                if q[:4]!=(got,*a[1:]): N["reference and own evaluator differ"]+=1; print("DIFFER",op,show(v),q,a)
            k=(way,"right call" if kind=="good" else "wrong "+("argument" if xs else kind)); N[k,exp if kind!="good" else "value"]+=1
            if xs and kind!="good": per[op,kind,way]+=1
            if got!=exp: bad[k]+=1; miss.append((way,op,kind,show(v),got,exp))
    for k,v in sorted(N.items(),key=str): print(k,v)
    print("least number of wrong shapes at one argument place:",min(per.values()),"places:",len(per)//2)
    print("not as expected:",sum(bad.values()),dict(bad)); 
    for m in miss[:6]: print("  ",m)
    if plant: print("argument places where the planted library is caught:",len({(m[1],m[2]) for m in miss if m[2].startswith("place")}),"envelopes:",len({m[1] for m in miss if m[2]=="envelope"}))
if __name__=="__main__": big(main)
