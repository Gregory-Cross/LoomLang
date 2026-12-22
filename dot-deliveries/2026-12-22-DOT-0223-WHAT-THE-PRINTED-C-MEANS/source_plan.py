"""Independent expected plan from hand-written source trees.
Uses recursive composition and explicit scopes, not hand_text or reader.
"""
def v(occ,name="d.p"):return (occ,"LOCAL",name,())
def lit(occ,value):return (occ,"LITERAL",value,())
def app(occ,op,*children):return (occ,op,None,children)
def let(occ,a,b):return app(occ,"LET",a,b)
def call(occ,target,*children):return (occ,"CALL",target,children)
def program(tree,*callees,written=None):return (["d",["d.p"],tree],*callees), written

sources={
"01-local":program(v("n1")),
"02-literal":program(lit("n1","v1")),
"03-add":program(app("n3","ADD",lit("n1","v1"),lit("n2","v2")),written=[("d","n2"),("d","n1")]),
"04-sub":program(app("n3","SUB",v("n1"),lit("n2","v1"))),
"05-nested-arithmetic":program(app("n5","ADD",app("n3","SUB",v("n1"),lit("n2","v1")),lit("n4","v2"))),
"06-empty-tuple":program(app("n1","TUPLE")),
"07-singleton-tuple":program(app("n2","TUPLE",v("n1"))),
"08-repeated-local-tuple":program(app("n4","TUPLE",v("n1"),v("n2"),lit("n3","v2"))),
"09-get":program(app("n5","GET",app("n3","TUPLE",v("n1"),v("n2")),lit("n4","v0"))),
"10-length":program(app("n2","LENGTH",app("n1","TUPLE"))),
"11-get-natural-kind":program(app("n3","GET",v("n1"),lit("n2","v0"))),
"12-let":program(let("n3",lit("n1","v1"),v("n2","d.n3"))),
"13-nested-let":program(let("n6",v("n1"),let("n5",app("n3","TUPLE",v("n2","d.n6")),v("n4","d.n5")))),
"14-let-tuple":program(let("n4",app("n2","TUPLE",v("n1")),v("n3","d.n4"))),
"15-unary-call":program(call("n2","f",v("n1")), ["f",["f.x"],v("n3","f.x")]),
"16-binary-call":program(call("n3","f",lit("n1","v1"),lit("n2","v2")), ["f",["f.x","f.y"],app("n6","ADD",v("n4","f.x"),v("n5","f.y"))]),
"17-nested-call":program(call("n3","f",call("n2","f",v("n1"))), ["f",["f.x"],v("n4","f.x")]),
"18-callee-let":program(call("n2","f",lit("n1","v1")), ["f",["f.x"],let("n5",v("n3","f.x"),v("n4","f.n5"))]),
"19-self-tail":program(call("n2","d",v("n1"))),
"20-let-tail":program(let("n4",lit("n1","v1"),call("n3","d",v("n2","d.n4")))),
}

def post(tree):
    for t in tree[3]:yield from post(t)
    yield tree

def expected(source):
    defs,written_order=source
    by_owner={d[0]:i for i,d in enumerate(defs)}
    params={d[0]:d[1] for d in defs}
    ids={}
    serial=[]
    for owner,parameters,tree in defs:
        for t in post(tree):ids[(owner,t[0])]=1+len(serial);serial.append((owner,t))
    rows=[["entry","d.entry",None,"ENTRY",0,0,0,0,"d",None,0,0,0,None,None,0]]+[None]*len(serial)
    arrays={};formals={};functions={}
    default_written=[]
    for f,(owner,parameters,tree) in enumerate(defs):
        # Bindings are allocated after initial values are completed but before
        # the scope's body; the let and its body's last value share a result cell.
        binders=[]
        def bindings(t):
            if t[1]=="LET":
                bindings(t[3][0]);binders.append(t[0]);bindings(t[3][1])
            else:
                for k in t[3]:bindings(k)
        bindings(tree)
        env={name:(i,0) for i,name in enumerate(parameters)}
        env.update({owner+"."+name:(len(parameters)+i,ids[(owner,name)]) for i,name in enumerate(binders)})
        carriers={}
        def result_owners(t,holder):
            carriers[t[0]]=holder
            for j,k in enumerate(t[3]):
                result_owners(k,holder if t[1]=="LET" and j==1 else k[0])
        result_owners(tree,tree[0])
        slot={}
        for t in post(tree):
            name=t[0]
            if carriers[name]==name:slot[name]=len(env)+len(slot)
        def dest(t):return slot[carriers[t[0]]]
        frame=len(env)+len(slot)
        root_id=ids[(owner,tree[0])]
        def table(t,parent=0,pos=0):
            name,op,data,kids=t
            i=ids[(owner,name)];children=[ids[(owner,k[0])] for k in kids];b,origin=(0,0)
            if op=="LET":b=env[owner+"."+name][0]
            if op=="LOCAL":b,origin=env[data]
            if op=="LITERAL":default_written.append(i)
            args=None;formal=None
            if kids:args=i;arrays[str(i)]=children
            if op=="CALL":
                formal=by_owner[data]
                formals[str(formal)]=params[data]
            rows[i]=[name,owner+"."+name,data if op=="LITERAL" else None,op,0,0,parent,pos,owner,data if op=="CALL" else None,len(kids),b,dest(t),args,formal,origin]
            for j,k in enumerate(kids,1):table(k,i,j)
        table(tree)
        action=[["step",0]] if f==0 else [["receive",i] for i in range(len(parameters))]+[["close"]]
        def self_at_root(t):return self_at_root(t[3][1]) if t[1]=="LET" else t[1]=="CALL" and t[2]==owner
        jumps=self_at_root(tree)
        if jumps:action+=[["body"]]
        def code(t,tail,bound):
            name,op,data,kids=t;i=ids[(owner,name)]
            if op=="LET":
                code(kids[0],False,bound);action.append(["bind",i]);b=env[owner+"."+name][0]
                has_value=code(kids[1],tail,[b]+bound)
                if has_value:action.append(["release",b])
                return has_value
            if op=="CALL":action.append(["open",i])
            for k in kids:code(k,False,bound)
            if op=="CALL":
                if data==owner and tail:
                    action.append(["tail",i])
                    action.extend(["release",b] for b in bound)
                    action.extend(["release",b] for b in reversed(range(len(parameters))))
                    action.append(["jump",i]);return False
                action.extend([["step",i],["pass",i,by_owner[data],[dest(k) for k in kids]]])
            else:
                action.append(["step",i])
                action.extend(["release",dest(k)] for k in reversed(kids))
            return True
        normal=code(tree,True,[])
        if normal:
            action.append(["move" if f==0 else "return",dest(tree)])
            action.extend(["release",k] for k in reversed(range(len(parameters))))
            if f==0:action.extend([["project"],["release_projection"]])
            action.append(["finish"])
        action.extend([["stop"],["fault"],["sweep",frame],["abandon"]])
        action.extend([["cleanup_projection"],["stopped_project"]] if f==0 else [["stopped_return"]])
        action.append(["end"])
        functions["root" if f==0 else str(f)]={"frame":frame,"actions":action}
    # The declared source written order may differ from evaluation order.
    written=default_written if written_order is None else [ids[f] for f in written_order]
    return {"rows":rows,"children":arrays,"formals":formals,"written":written,"functions":functions}

if __name__=="__main__":
    import json
    from pathlib import Path
    out=Path(__file__).resolve().parent
    (out/"SOURCE-TREES.json").write_text(json.dumps(sources,indent=2)+"\n")
    (out/"EXPECTED-PLANS.json").write_text(json.dumps({k:expected(v) for k,v in sources.items()},indent=2)+"\n")
