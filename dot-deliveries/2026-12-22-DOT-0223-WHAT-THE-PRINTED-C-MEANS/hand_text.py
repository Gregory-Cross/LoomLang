"""Hand-written indices/effects for twenty source-shaped healthy examples.
The helper transcribes the explicitly listed rows and actions into line forms.
It does not derive rows, ordering or actions from the source notation.
It never reads/runs the project printer. No native text is executed.
"""
import json
from pathlib import Path

def row(occ,op,parent=0,pos=0,dest=0,binding=0,lit=None,args=(),owner="d",callee=None,formal=None,binder=0):
    # Each call below spells its own row fields; left/right always 0 for E2.
    return (occ,op,parent,pos,dest,binding,lit,list(args),owner,callee,formal,binder)

def root(n,actions):
    return ("root",n,actions)
def callee(n,actions):
    return (1,n,actions)

cases={}
def hand(key,rows,functions,written=(),formals=None):
    cases[key]=(rows,functions,list(written),formals or {})

# Hand tables (numbering 1..n = position after the entry row). The helper
# supplies only routine punctuation, shared headers and suffixes.
hand("01-local",[row("n1","LOCAL",dest=1)], [root(2,"s0 s1 m1 r0")])
hand("02-literal",[row("n1","LITERAL",dest=1,lit="v1")],[root(2,"s0 s1 m1 r0")],[1])
hand("03-add",[row("n1","LITERAL",3,1,1,lit="v1"),row("n2","LITERAL",3,2,2,lit="v2"),row("n3","ADD",dest=3,args=(1,2))],[root(4,"s0 s1 s2 s3 r2 r1 m3 r0")],[2,1])
hand("04-sub",[row("n1","LOCAL",3,1,1),row("n2","LITERAL",3,2,2,lit="v1"),row("n3","SUB",dest=3,args=(1,2))],[root(4,"s0 s1 s2 s3 r2 r1 m3 r0")],[2])
hand("05-nested-arithmetic",[row("n1","LOCAL",3,1,1),row("n2","LITERAL",3,2,2,lit="v1"),row("n3","SUB",5,1,3,args=(1,2)),row("n4","LITERAL",5,2,4,lit="v2"),row("n5","ADD",dest=5,args=(3,4))],[root(6,"s0 s1 s2 s3 r2 r1 s4 s5 r4 r3 m5 r0")],[2,4])
hand("06-empty-tuple",[row("n1","TUPLE",dest=1)],[root(2,"s0 s1 m1 r0")])
hand("07-singleton-tuple",[row("n1","LOCAL",2,1,1),row("n2","TUPLE",dest=2,args=(1,))],[root(3,"s0 s1 s2 r1 m2 r0")])
hand("08-repeated-local-tuple",[row("n1","LOCAL",4,1,1),row("n2","LOCAL",4,2,2),row("n3","LITERAL",4,3,3,lit="v2"),row("n4","TUPLE",dest=4,args=(1,2,3))],[root(5,"s0 s1 s2 s3 s4 r3 r2 r1 m4 r0")],[3])
hand("09-get",[row("n1","LOCAL",3,1,1),row("n2","LOCAL",3,2,2),row("n3","TUPLE",5,1,3,args=(1,2)),row("n4","LITERAL",5,2,4,lit="v0"),row("n5","GET",dest=5,args=(3,4))],[root(6,"s0 s1 s2 s3 r2 r1 s4 s5 r4 r3 m5 r0")],[4])
hand("10-length",[row("n1","TUPLE",2,1,1),row("n2","LENGTH",dest=2,args=(1,))],[root(3,"s0 s1 s2 r1 m2 r0")])
hand("11-get-natural-kind",[row("n1","LOCAL",3,1,1),row("n2","LITERAL",3,2,2,lit="v0"),row("n3","GET",dest=3,args=(1,2))],[root(4,"s0 s1 s2 s3 r2 r1 m3 r0")],[2])
hand("12-let",[row("n1","LITERAL",3,1,2,lit="v1"),row("n2","LOCAL",3,2,3,binding=1,binder=3),row("n3","LET",dest=3,binding=1,args=(1,2))],[root(4,"s0 s1 b3 s2 r1 m3 r0")],[1])
hand("13-nested-let",[row("n1","LOCAL",6,1,3),row("n2","LOCAL",3,1,4,binding=1,binder=6),row("n3","TUPLE",5,1,5,args=(2,)),row("n4","LOCAL",5,2,6,binding=2,binder=5),row("n5","LET",6,2,6,binding=2,args=(3,4)),row("n6","LET",dest=6,binding=1,args=(1,5))],[root(7,"s0 s1 b6 s2 s3 r4 b5 s4 r2 r1 m6 r0")])
hand("14-let-tuple",[row("n1","LOCAL",2,1,2),row("n2","TUPLE",4,1,3,args=(1,)),row("n3","LOCAL",4,2,4,binding=1,binder=4),row("n4","LET",dest=4,binding=1,args=(2,3))],[root(5,"s0 s1 s2 r2 b4 s3 r1 m4 r0")])
hand("15-unary-call",[row("n1","LOCAL",2,1,1),row("n2","CALL",dest=2,args=(1,),callee="f",formal=1),row("n3","LOCAL",dest=1,owner="f")],[callee(2,"q0 close s3 v1 r0"),root(3,"s0 o2 s1 s2 p2:1:1 m2 r0")],formals={1:["f.x"]})
hand("16-binary-call",[row("n1","LITERAL",3,1,1,lit="v1"),row("n2","LITERAL",3,2,2,lit="v2"),row("n3","CALL",dest=3,args=(1,2),callee="f",formal=1),row("n4","LOCAL",6,1,2,owner="f"),row("n5","LOCAL",6,2,3,binding=1,owner="f"),row("n6","ADD",dest=4,args=(4,5),owner="f")],[callee(5,"q0 q1 close s4 s5 s6 r3 r2 v4 r1 r0"),root(4,"s0 o3 s1 s2 s3 p3:1:1,2 m3 r0")],[1,2],{1:["f.x","f.y"]})
hand("17-nested-call",[row("n1","LOCAL",2,1,1),row("n2","CALL",3,1,2,args=(1,),callee="f",formal=1),row("n3","CALL",dest=3,args=(2,),callee="f",formal=1),row("n4","LOCAL",dest=1,owner="f")],[callee(2,"q0 close s4 v1 r0"),root(4,"s0 o3 o2 s1 s2 p2:1:1 s3 p3:1:2 m3 r0")],formals={1:["f.x"]})
hand("18-callee-let",[row("n1","LITERAL",2,1,1,lit="v1"),row("n2","CALL",dest=2,args=(1,),callee="f",formal=1),row("n3","LOCAL",5,1,2,owner="f"),row("n4","LOCAL",5,2,3,binding=1,binder=5,owner="f"),row("n5","LET",dest=3,binding=1,args=(3,4),owner="f")],[callee(4,"q0 close s3 b5 s4 r1 v3 r0"),root(3,"s0 o2 s1 s2 p2:1:1 m2 r0")],[1],{1:["f.x"]})
hand("19-self-tail",[row("n1","LOCAL",2,1,1),row("n2","CALL",dest=2,args=(1,),callee="d",formal=0)],[root(3,"s0 body o2 s1 t2 r0 j2")],formals={0:["d.p"]})
hand("20-let-tail",[row("n1","LITERAL",4,1,2,lit="v1"),row("n2","LOCAL",3,1,3,binding=1,binder=4),row("n3","CALL",4,2,4,args=(2,),callee="d",formal=0),row("n4","LET",dest=4,binding=1,args=(1,3))],[root(5,"s0 body s1 b4 o3 s2 t3 r1 r0 j3")],[1],{0:["d.p"]})

def q(s):
    return "NULL" if s is None else json.dumps(s)

def fragment(rows,functions,written,formals):
    out=[]
    for i,f in sorted(formals.items()):
        out.append(f"static const char *const formals_{i}[]={{"+",".join(q(x) for x in f)+"};")
    for i,r in enumerate(rows,1):
        args=r[7]
        if args:out.append(f"static const size_t args_{i}[]={{"+",".join(map(str,args))+"};")
    out.append("static const size_t written[]={"+",".join(map(str,written+[0]))+"};")
    out.extend(["static const node nodes[]={", '{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0},'])
    for i,r in enumerate(rows,1):
        occ,op,parent,pos,dest,binding,lit,args,owner,fn,formal,binder=r
        values=[q(occ),q(owner+"."+occ),q(lit),op,0,0,parent,pos,q(owner),q(fn),len(args),binding,dest,
                f"args_{i}" if args else "NULL",f"formals_{formal}" if formal is not None else "NULL",binder]
        out.append("{"+",".join(map(str,values))+"},")
    out.append("};")
    for f,size,seq in functions:
        top=f=="root";bad="M1_INVALID" if top else "false"
        if top:
            out.extend(["static __attribute__((noinline)) m1_status root(run *r) {", f"cell frame[{size}]={{0}}; activation f={{.cells=frame}};"])
        else:
            out.extend([f"static __attribute__((noinline,unused)) bool definition_{f}(run *r,activation *caller,size_t call,cell *pass) {{",
                        f"cell frame[{size}]={{0}};",
                        "activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};"])
        for a in seq.split():
            if a=="close":out.append("a1_close(r,&f);");continue
            if a=="body":out.append("body:");continue
            k,n=a[0],a[1:]
            if k=="p":
                site,target,vector=n.split(":");v=vector.split(",")
                out.append("{ cell pass["+str(len(v))+"]={"+",".join("frame["+x+"]" for x in v)+"};")
                for x in v:out.append("frame["+x+"]=(cell){0};")
                out.extend(["A1_GUARD(stack_call,fill();)",f"if(!definition_{target}(r,&f,{site},pass)) goto stop; }}"])
            elif k=="q":out.append(f"if(!a1_receive(r,&f,{n},pass+{n})) return false;")
            elif k=="r":out.append(f"if(!a1_release(r,&f,{n},false)) return {bad};")
            else:
                call={"s":"step","o":"open","m":"move","v":"return","b":"bind","t":"tail","j":"jump"}[k]
                out.append(f"if(!a1_{call}(r,&f,{n})) goto stop;")
                if k=="j":out.append("goto body;")
        has_normal=seq.split()[-1][0]!="j"
        if has_normal:
            if top:out.extend(["if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }",
                               "if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;","return M1_DONE;"])
            else:out.append("return true;")
        out.extend(["stop:",f"if(r->fault) return {bad};",
                    f"for(size_t i={size};i-->0;) if(!a1_release(r,&f,i,true)) return {bad};","a1_abandon(r,&f);"])
        if top:out.extend(["if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }","return a1_project(r)?M1_DONE:M1_INCOMPLETE;"])
        else:out.append("return false;")
        out.append("}")
    return "\n".join(out)+"\n"

if __name__=="__main__":
    out=Path(__file__).resolve().parent
    # Separate ordinary fragments as JSON strings; never feed C toolchain.
    (out/"TEXT-FIXTURES.json").write_text(json.dumps({k:fragment(*v) for k,v in cases.items()},indent=2)+"\n")
