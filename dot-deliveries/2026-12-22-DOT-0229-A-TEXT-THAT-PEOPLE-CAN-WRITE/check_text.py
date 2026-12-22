"""Ordinary finite checks. Independent source generator and graph inspection."""
import json,hashlib,random,collections,pathlib,sys,time
from text_reader import compile_text,Refusal
from text_writer import print_document
ROOT=pathlib.Path(__file__).parent
SAMPLES=ROOT/"examples"
SAMPLES.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def write(name,b):
    (SAMPLES/name).write_bytes(b if isinstance(b,bytes) else b.encode())
def check_shape(raw):
    d=json.loads(raw)
    pool=d["pool"];choices=dict([("option",2),("truth",2),("order",3)]+d["declarations"])
    contents={}
    for index,(label,n) in enumerate(pool.items()):
        assert label=="p"+str(index)
        if type(n)==int:
            assert n>=0;v=("num",n)
        elif n[0]=="tuple":v=("tuple",tuple(contents[x] for x in n[1]))
        elif n[0]=="case":
            assert n[2]==choices[n[1]] and 0<=n[3]<n[2]
            v=("case",n[1],n[3],contents[n[4]])
        else:raise AssertionError(n)
        assert v not in contents.values()
        contents[label]=v
    assert d["selection"]==[d["program"]["entry"],"entry",1]
    defs=d["program"]["definitions"]
    assert len(defs[d["program"]["entry"]]["parameters"])==1
    out={}; kinds=collections.Counter()
    for f,de in defs.items():
        seen=set();sites=de["sites"]
        def walk(s,env):
            assert s==f"s{len(seen)}" and s not in seen
            seen.add(s)
            node=sites[s];kind=node[0];kinds[kind]+=1
            if kind=="local":return ("local",len(env)-1-env.index(node[1]))
            if kind=="literal":return ("lit",contents[node[1]])
            if kind=="let":return ("let",walk(node[1],env),walk(node[2],env+[f"{f}.{s}"]))
            if kind=="case_of":
                sub=walk(node[1],env);a=node[3]
                assert node[2] in choices and len({j for j,_ in a})==len(a)
                assert all(0<=j<choices[node[2]] for j,_ in a)
                assert node[4] is not None or len(a)==choices[node[2]]
                return ("analysis",sub,node[2],tuple((j,walk(b,env+[f"{f}.{s}.b{i}"])) for i,(j,b) in enumerate(a)),None if node[4] is None else walk(node[4],env))
            if kind=="case":
                assert 0<=node[2]<choices[node[1]]
                return ("case",node[1],node[2],walk(node[3],env))
            if kind=="tuple":return ("tuple",tuple(walk(a,env) for a in node[1]))
            if kind=="call":
                assert len(node[2])==len(defs[node[1]]["parameters"])>0
                return ("call",node[1],tuple(walk(a,env) for a in node[2]))
            if kind=="prim":
                assert node[1] in ("add","sub","compare") and len(node[2])==2
                return ("op",node[1],tuple(walk(a,env) for a in node[2]))
            if kind in ("length","get"):
                assert len(node)== (2 if kind=="length" else 3)
                return ("op",kind,tuple(walk(a,env) for a in node[1:]))
            raise AssertionError(node)
        if "root" in de:
            out[f]=walk(de["root"],[f"{f}.{x}" for x in de["parameters"]])
        else:
            bodies=[]
            for i,r in enumerate(de["rules"]):
                env=[]
                def p(q):
                    if q[0]=="var":
                        b=f"{f}.r{i}.{q[1]}";assert b not in env;env.append(b);return ("var",q[1])
                    assert q[0]=="con" and len(q[3])<=1 and 0<=q[2]<choices[q[1]]
                    return ("con",q[1],q[2],tuple(p(x) for x in q[3]))
                pats=tuple(p(x) for x in r["patterns"])
                assert len(pats)==len(de["parameters"])
                bodies.append((pats,walk(r["body"],env)))
            out[f]=tuple(bodies)
        assert seen==set(sites)
    return out,kinds,contents[d["admissions"]["H0"]]
def roundtrip(src):
    raw=compile_text(src);graph,kinds,inputv=check_shape(raw)
    pretty=print_document(raw);second=compile_text(pretty)
    assert raw==second
    assert pretty==print_document(second)
    return raw,pretty,graph,kinds,inputv

prefix="input 3;\nentry main;\n"
examples=[
("leaves",prefix+"main(x) = tuple(x, 0, 42, 0);"),
("calls",prefix+"main(x) = plus(x, 1);\nplus(a,b) = add(a,b);"),
("shadow",prefix+"main(x) = let x = add(x,1); let y = x; tuple(x,y);"),
("tuple",prefix+"main(x) = tuple(tuple(),tuple(x,x),length(tuple(x)),get(tuple(x,2),0));"),
("formation","colour has 2 cases;\ninput colour.1(3);\nentry main;\nmain(x) = colour.0(tuple(x));"),
("literal",prefix+"main(x) = tuple(literal tuple(1,2), tuple(1,2), literal option.0(tuple()), option.0(tuple()));"),
("analysis","colour has 2 cases;\ninput colour.1(3);\nentry main;\nmain(x) = case x of colour { colour.1(p) => p; else => x; };"),
("complete",prefix+"main(x) = let r = case compare(x,0) of order { order.2(p) => 2; order.0(q) => 0; order.1(t) => 1; }; sub(r,1);"),
("rules",prefix+"main(x) = pick(option.1(x),x);\nrules pick(a,b) { (option.0(), y) = y; (option.1(v), y) = tuple(v,y); (z,y) = z; }"),
("zero-empty","emptychoice has 0 cases;\ninput 3;\nentry main;\nmain(x) = case x of emptychoice { };"),
]
observed=collections.Counter()
for label,src in examples:
    raw,pretty,graph,kinds,inp=roundtrip(src)
    observed.update(kinds)
    write(label+".loom.txt",src+"\n");write(label+".json",raw);write(label+".canonical.txt",pretty)
    print("EXAMPLE",label,sum(kinds.values()),len(raw),sha(raw))
    # Fixed anchors not merely equal after two shared translations.
    if label=="leaves":assert graph["main"]==("tuple",(("local",0),("lit",("num",0)),("lit",("num",42)),("lit",("num",0))))
    if label=="shadow":assert graph["main"][2][2]==("tuple",(("local",1),("local",0)))
    if label=="literal":
        assert graph["main"][1][0][0]=="lit" and graph["main"][1][1][0]=="tuple"
        assert graph["main"][1][2][0]=="lit" and graph["main"][1][3][0]=="case"
    if label=="analysis":assert graph["main"]==("analysis",("local",0),"colour",((1,("local",0)),),("local",0))
    if label=="rules":
        assert graph["pick"][0]==((("con","option",0,()),("var","y")),("local",0))
        assert graph["pick"][1][1]==("tuple",(("local",1),("local",0)))
        assert graph["pick"][2][1]==("local",1)
assert set(observed)=={"local","literal","let","call","tuple","case","case_of","prim","length","get"}
print("HAND_NODE_KINDS",dict(observed))

rng=random.Random(229);random_sizes=collections.Counter();random_kinds=collections.Counter();digests=[]
def generate(depth,env,serial,allow_analysis=True):
    # independent produced source text and expected graph with de Bruijn local index.
    if depth<=0 or rng.randrange(6)==0:
        if rng.randrange(2):
            i=rng.randrange(len(env));return env[-1-i],("local",i)
        n=rng.randrange(8);return str(n),("lit",("num",n))
    pick=rng.randrange(8 if allow_analysis else 7)
    def child(analysis=True):return generate(depth-1,env,serial,analysis)
    if pick==0:
        a=[child() for _ in range(rng.randrange(4))]
        return "tuple("+",".join(x[0] for x in a)+")",("tuple",tuple(x[1] for x in a))
    if pick==1:
        j=rng.randrange(2);a=child();return f"option.{j}("+a[0]+")",("case","option",j,a[1])
    if pick==2:
        op=rng.choice(["add","sub","compare","length","get"]);a=[child(False) for _ in range(1 if op=="length" else 2)]
        return op+"("+",".join(x[0] for x in a)+")",("op",op,tuple(x[1] for x in a))
    if pick==3:
        n="v"+str(serial[0]);serial[0]+=1;a=child()
        b=generate(depth-1,env+[n],serial,allow_analysis)
        return "let "+n+" = "+a[0]+"; "+b[0],("let",a[1],b[1])
    if pick==4:
        a=child();return "helper("+a[0]+")",("call","helper",(a[1],))
    if pick==5:
        n=rng.randrange(5);return f"literal option.1(tuple({n}))",("lit",("case","option",1,("tuple",(("num",n),))))
    if pick==6:
        a=child();return "selector("+a[0]+")",("call","selector",(a[1],))
    n="b"+str(serial[0]);serial[0]+=1;a=child()
    j=rng.randrange(2);b=generate(depth-1,env+[n],serial);c=child()
    return f"case {a[0]} of option {{ option.{j}({n}) => {b[0]}; else => {c[0]}; }}",("analysis",a[1],"option",((j,b[1]),),c[1])
for i in range(2000):
    src,expected=generate(1+i%5,["x"],[0])
    h,he=generate(2,["y"],[0])
    txt=prefix+"main(x) = "+src+";\nhelper(y) = "+h+";\nrules selector(p) { (option.0()) = 0; (v) = v; }"
    raw,pretty,graph,kinds,inp=roundtrip(txt)
    assert graph["main"]==expected,(i,src,graph["main"],expected)
    assert graph["helper"]==he
    assert inp==("num",3)
    random_sizes[sum(kinds.values())]+=1;random_kinds.update(kinds)
    digests.append(f"{i}\t{sha(raw)}\t{sum(kinds.values())}\n")
(ROOT/"random-digests.tsv").write_text("index\tsha256\tsites\n"+"".join(digests))
print("RANDOM",len(digests),"distinct_digests",len(set(x.split("\t")[1] for x in digests)),"min",min(random_sizes),"max",max(random_sizes),"sites",sum(k*v for k,v in random_sizes.items()),"kinds",dict(random_kinds))

bad=[
("missing-entry-semicolon","input 3; entry main main(x)=x;"),
("missing-input-semicolon","input 3 entry main; main(x)=x;"),
("missing-close",prefix+"main(x)=add(x,1;"),
("forgot-comma",prefix+"main(x)=tuple(x 1);"),
("missing-equals",prefix+"main(x) x;"),
("forgot-let-semi",prefix+"main(x)=let y=x y;"),
("unknown-local",prefix+"main(x)=y;"),
("unknown-function",prefix+"main(x)=total(x);"),
("wrong-call-arity",prefix+"main(x)=helper(x,x); helper(y)=y;"),
("primitive-arity",prefix+"main(x)=add(x);"),
("empty-parameters",prefix+"main()=0;"),
("duplicate-formals",prefix+"main(x)=f(x,x); f(y,y)=y;"),
("entry-arity","input 3; entry main; main(x,y)=x;"),
("unknown-entry","input 3; entry mn; main(x)=x;"),
("duplicate-function",prefix+"main(x)=x; main(y)=y;"),
("unknown-choice",prefix+"main(x)=colour.0(x);"),
("tag-range",prefix+"main(x)=option.2(x);"),
("duplicate-choice","colour has 2 cases; colour has 3 cases; "+prefix+"main(x)=x;"),
("missing-cases-word","colour has 2; "+prefix+"main(x)=x;"),
("missing-of",prefix+"main(x)=case x option { else => 0; };"),
("wrong-branch-choice",prefix+"main(x)=case x of option { truth.0(p)=>p; else=>x; };"),
("duplicate-arm",prefix+"main(x)=case x of option { option.0(p)=>p; option.0(q)=>q; else=>x; };"),
("missing-else",prefix+"main(x)=case x of option { option.0(p)=>p; };"),
("missing-arrow",prefix+"main(x)=case x of option { else = x; };"),
("else-binder",prefix+"main(x)=case x of option { option.0(p)=>p; else=>p; };"),
("head-arity",prefix+"main(x)=f(x); rules f(p) { (a,b)=a; }"),
("duplicate-head-var",prefix+"main(x)=f(x,x); rules f(p,q) { (a,a)=a; }"),
("empty-rules",prefix+"main(x)=f(x); rules f(p) { }"),
("missing-definition-semicolon",prefix+"main(x)=x"),
("direct-analysis-operand",prefix+"main(x)=add(case x of option { else=>0; },1);"),
]
diagnostics=[]
for label,src in bad:
    try:compile_text(src)
    except Refusal as e:
        diagnostics.append({"case":label,"text":src,"line":e.t.line,"column":e.t.col,"expected":e.expected,"found":e.t.s})
    else:raise AssertionError("accepted ordinary typo "+label)
(ROOT/"diagnostics.json").write_text(json.dumps(diagnostics,indent=2)+"\n")
print("ORDINARY_TYPOS",len(diagnostics))
large=[
("wide_tuple",prefix+"main(x)=tuple(\n"+",\n".join("  add(x,"+str(i)+")" for i in range(50))+"\n);"),
("nested_fields",prefix+"main(x)=tuple(\n"+",\n".join("  compare(sub(x,"+str(i)+"),add(x,1))" for i in range(32))+"\n);"),
("many_functions",prefix+"main(x)=tuple("+",".join(f"f{i}(x)" for i in range(40))+");\n"+"\n".join(f"f{i}(v)=add(v,{i});" for i in range(40))),
]
for label,src in large:
    raw,pretty,graph,kinds,inp=roundtrip(src)
    n=sum(kinds.values());assert n>=100
    write(label+".loom.txt",src+"\n");write(label+".json",raw)
    write(label+".canonical.txt",pretty)
    print("LARGE",label,"sites",n,"text_bytes",len((src+"\n").encode()),"canonical_text_bytes",len(pretty.encode()),"document_bytes",len(raw),"sha256",sha(raw))
# Good ordinary source variations demonstrate binder spelling and byte loss;
# this isn't an arbitrary malformed document intake test.
raw=compile_text(prefix+"main(x)=let a=x; a;")
assert raw==compile_text(prefix+"main(x) = let b = x; b;")
assert raw==compile_text(prefix+"main(x) = let x = x; x;")
doc=json.loads(raw)
doc["start"]="another-start"
changed=(json.dumps(doc,separators=(",",":"))+"\n").encode()
assert compile_text(print_document(changed))!=changed
plain=compile_text(prefix+"main(x)=add(x,x);")
doc=json.loads(plain);s=doc["program"]["definitions"]["main"]["sites"]
s["s0"][2][1]="s1"; del s["s2"]
shared=(json.dumps(doc,separators=(",",":"))+"\n").encode()
assert compile_text(print_document(shared))!=shared
print("LOSS_CONTROLS", "alpha/whitespace identical; different start and valid E3 repeated primitive child not reconstructible")
print("PASS canonical subset; installed admission NOT RUN")
