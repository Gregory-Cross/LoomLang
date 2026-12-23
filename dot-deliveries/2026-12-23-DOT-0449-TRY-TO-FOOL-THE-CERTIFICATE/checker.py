"""Independent finite syntax certificate for unary plain E3 tree program C.
Reject all unsupported data and every text outside the canonical template.
No imports from writer; no C execution. Not an admission checker.
"""
import hashlib,json,re
class Refused(Exception):pass
def need(condition,msg):
    if not condition:raise Refused(msg)
def atom(x):
    if isinstance(x,list):return b"L"+str(len(x)).encode()+b":"+b"".join(atom(y) for y in x)
    b=x if isinstance(x,bytes) else str(x).encode("utf-8")
    return b"A"+str(len(b)).encode()+b":"+b
def syntax(d):
    need(d["context"]["descriptors"]=={"canonical":"K0","hash":"H0","profile":"a3a-pair"},"profile")
    need(d["declarations"] in ([],{}),"declarations")
    pool=d["pool"];need(type(pool) is dict and all(re.fullmatch(r"[a-zA-Z0-9_-]+",k) and type(v) is int and v>=0 for k,v in pool.items()) and len(set(pool.values()))==len(pool),"natural pool")
    prog=d["program"];need(set(prog)=={"entry","definitions"} and prog["entry"]=="d" and set(prog["definitions"])=={"d"},"unary single entry")
    body=prog["definitions"]["d"];need(set(body)=={"parameters","root","sites"} and body["parameters"]==["p"],"plain single parameter")
    sites=body["sites"];need(type(sites) is dict and 1<=len(sites)<=127 and all(re.fullmatch(r"n[0-9]+",s) for s in sites),"site names")
    graph={}
    for s,item in sites.items():
        need(type(item) is list and len(item)>=1,"form")
        op=item[0]
        if op=="local":
            need(item==["local","d.p"],"parameter binder");children=[];lit=None
        elif op=="literal":
            need(len(item)==2 and item[1] in pool,"literal");children=[];lit=item[1]
        elif op=="prim":
            need(len(item)==3 and item[1] in ("add","sub") and type(item[2]) is list and len(item[2])==2,"primitive")
            op=item[1];children=item[2];lit=None
        elif op=="tuple":
            need(len(item)==2 and type(item[1]) is list,"tuple");children=item[1];lit=None
        elif op in ("length","get"):
            need(len(item)==(2 if op=="length" else 3),"vector");children=item[1:];lit=None
        else:raise Refused("unsupported "+op)
        need(all(type(x) is str and x in sites for x in children),"child")
        graph[s]=(op,lit,children)
    root=body["root"];need(root in graph,"root")
    # Independent obligations: unique path to each site; direct structural recursion.
    post=[];parent={root:(None,0)};active=set()
    def walk(s):
        need(s not in active,"cycle")
        active.add(s)
        for j,t in enumerate(graph[s][2],1):
            need(t not in parent,"shared child")
            parent[t]=(s,j);walk(t)
        active.remove(s);post.append(s)
    walk(root);need(set(post)==set(sites),"disconnected")
    return sites,root,pool,graph,post,parent
def subject(d,sites,root,pool,graph):
    # P2-2 subset as explicit typed relational encoding, written order independent of execution order.
    at={s:i for i,s in enumerate(sites)}
    rows=[];lits=[]
    for s,(op,lit,children) in graph.items():
        args=[at[x] for x in children]
        if op=="local":r=["local","param",0]
        elif op=="literal":r=["literal",lit];lits.append([0,at[s],lit])
        elif op=="tuple":r=["tuple",args]
        else:r=[op,*args]
        rows.append([s,r])
    ctx=d["context"];declarations=[]
    tree=[ctx["program"],0,[["d",["p"],["root",at[root]],rows]]]
    labels={x[2] for x in lits}
    closure=[[k,["natural",v]] for k,v in pool.items() if k in labels]
    record=["P2-2",atom(tree),declarations,lits,closure,ctx["descriptors"]["profile"],ctx["build"],[list(x)for x in ctx["descriptors"].items()],[ctx["admission"],ctx["admission_map"]],[list(x) for x in d["admissions"].items()]]
    return hashlib.sha256(atom(record)).hexdigest()
def obligations(d):
    sites,root,pool,g,post,parent=syntax(d)
    num={s:i for i,s in enumerate(post,1)};N=len(post)+1
    return sites,root,pool,g,post,parent,num,N
def required_lines(d):
    sites,root,pool,g,post,parent,num,N=obligations(d)
    S=subject(d,sites,root,pool,g)
    q=json.dumps
    lines=['#include "a1.h"',f'ticket loom_a1_tickets[{N+1}]={{0}};',f'uint64_t loom_a1_visits[{N}]={{0}};','cell loom_a1_projection={0};']
    for s in post:
        children=g[s][2];i=num[s]
        if children:lines.append(f'static const size_t args_{i}[]={{'+','.join(str(num[c]) for c in children)+'};')
    literals=[num[s] for s in sites if g[s][0]=="literal"]
    lines+=['static const size_t written[]={'+''.join(f'{i},'for i in literals)+'0};',
    'static const m1_choice declared[]={{NULL,NULL}};','static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};','static const char *const spoiled[]={NULL};','static const node nodes[]={','{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},']
    for s in post:
        op,lit,children=g[s];i=num[s];pr,j=parent[s]
        cols=[q(s),q("d."+s),q(lit)if lit is not None else"NULL",op.upper(),"0","0",str(num[pr] if pr else 0),str(j),'"d"',"NULL",str(len(children)),"0",str(i),f"args_{i}"if children else"NULL","NULL","0","0","0","NULL","NULL"]
        lines.append('{'+','.join(cols)+'},')
    profile='"'+''.join("\\%03o"%b for b in b"a3a-pair")+'"'
    lines+=['};','static const image program={'+','.join([q(S),profile,'"d"','"d.p"','nodes',str(N),str(N+1),'loom_a1_tickets','loom_a1_visits','&loom_a1_projection','NULL','NULL','0','0','written',str(len(literals)),'0','3','declared','0','choices','3','spoiled','0','{NULL,NULL}','NULL','NULL','0','NULL','NULL','0'])+'};',
      'const image *a1_image(void) { return &program; }',
      'A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {',
      'volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })',
      'static __attribute__((noinline)) m1_status root(run *r) {',
      f'cell frame[{N}]={{0}}; activation f={{.cells=frame}};',
      'if(!a1_step(r,&f,0)) goto stop;']
    # Holders: each proper child survives until parent succeeds; no leaf-order swap allowed.
    for s in post:
        lines.append(f'if(!a1_step(r,&f,{num[s]})) goto stop;')
        for c in reversed(g[s][2]):lines.append(f'if(!a1_release(r,&f,{num[c]},false)) return M1_INVALID;')
    lines.extend([f'if(!a1_move(r,&f,{num[root]})) goto stop;',
      'if(!a1_release(r,&f,0,false)) return M1_INVALID;',
      'if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }',
      'if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;',
      'return M1_DONE;','stop:','if(r->fault) return M1_INVALID;',
      f'for(size_t i={N};i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;',
      'a1_abandon(r,&f);',
      'if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }',
      'return a1_project(r)?M1_DONE:M1_INCOMPLETE;','}',
      'm1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }',
      'const char *a1_empty(size_t i,bool read) {'])
    for i in range(N):
        h="root" if i==0 else f"t{i}"
        lines.append(f'if(i=={i}) return read?"empty read source {h}":"empty {h}";')
    lines+=['return read?"empty read source projection":"empty projection"; }','const char *a1_full(size_t i) {']
    for i in range(N):
        h="root" if i==0 else f"t{i}"
        lines.append(f'if(i=={i}) return "full destination {h}";')
    lines+=['return "full destination projection"; }',
      'const char *a1_cell_name(size_t call,size_t i,bool read) {',
      'if(i==SIZE_MAX) return a1_empty(i,read);','switch(call) {','} return a1_empty(i,read); }',
      'const char *a1_cell_full(size_t call,size_t i) {',
      'if(i==SIZE_MAX) return a1_full(i);','switch(call) {','} return a1_full(i); }']
    return lines
def horizontal_shape(text):
    # A conservative quotient: only ASCII space/tab run multiplicity changes.
    # Preserve all run *positions*, all LF, all literal spelling and punctuation.
    # No comment decoding, token splitting/joining, newline normalization or
    # literal equivalence. Compare with the independently synthesized program.
    out=[];quote=None;escaped=False;in_gap=False
    for c in text:
        if ord(c)>126 or (ord(c)<32 and c not in ('\n','\t')):
            raise Refused("nonportable source byte")
        if quote is not None:
            if c=='\n':raise Refused("newline in quoted token")
            out.append(c)
            if escaped:escaped=False
            elif c=='\\':escaped=True
            elif c==quote:quote=None
        elif c in (' ', '\t'):
            if not in_gap:out.append(' ')
            in_gap=True
            continue
        else:
            out.append(c)
            if c in ('"', "'"):quote=c
        in_gap=False
    if quote is not None or escaped:raise Refused("unterminated quoted token")
    return ''.join(out)

def check(doc,raw):
    try:
        expect=required_lines(doc)
        text=raw.decode("ascii",errors="strict")
        want="\n".join(expect)+"\n"
        if text==want:return True,"exact closed certificate"
        if horizontal_shape(text)==horizontal_shape(want):
            return True,"horizontal-run certificate (fixed gap positions)"
        have=text.splitlines()
        j=next((i for i,(x,y) in enumerate(zip(have,expect),1)
                if horizontal_shape(x)!=horizontal_shape(y)),None)
        return False,f"line {j if j else min(len(have),len(expect))+1}: mismatch (bytes or shape)"
    except (KeyError,IndexError,TypeError,ValueError,Refused,RecursionError,UnicodeError)as ex:
        return False,f"unsupported: {ex}"
if __name__=="__main__":
    import sys,pathlib
    d=json.loads(pathlib.Path(sys.argv[1]).read_bytes());c=pathlib.Path(sys.argv[2]).read_bytes()
    ok,why=check(d,c);print("ACCEPT" if ok else "REFUSE",why);sys.exit(0 if ok else 1)
