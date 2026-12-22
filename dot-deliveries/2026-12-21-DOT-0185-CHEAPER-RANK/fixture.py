"""Bounded Loom test-fixture builder; no claim about installed profile."""
import copy
import json
from pathlib import Path
import paper_template as X

V,L,T,G,A,Eq,C,Let,Pack=X.V,X.L,X.T,X.G,X.A,X.Eq,X.C,X.Let,X.Pack
seq,cons,nil,sel,H,B,if_bit,pivot,no_pivot=X.seq,X.cons,X.nil,X.sel,X.H,X.B,X.if_bit,X.pivot,X.no_pivot
WIDTHS=(4,6,8)
KS=(1,2,4,8,16,32)
NORMAL="fold"
ARMS=("group","skinny","trim","sym","trim-sym","sym-special","trim-sym-special","compact-trim")
READABLE=Path("programs")
COMPACT=Path("compact")

def xor(a,b):
    return if_bit(H(V(a)),H(V(b)), if_bit(H(V(b)),V("one"),V("zero")))

def replace(d,defs):
    p=Pack()
    for j in range(9):
        p.pool_ref(j)
    for name, (params,tree) in defs.items():
        d["program"]["definitions"][name]=p.definition(name,tuple(params.split()),tree)
    assert d["pool"]==p.pool

def xor_group(k,style,fault=None):
    # Direct groups retain pending constructors rather than reverse a row.
    # The tail in a group is not a last call; the caller must construct
    # those positions after the call returns.
    assert k in KS
    skinny = style != "group"
    trim = style in ("trim","trim-sym","trim-sym-special","compact-trim")
    params="a b zero one" if skinny else "a b out zero one"
    extra=() if skinny else (V("out"),)
    def go(a,b):
        return C("xorrows",a,b,*extra,V("zero"),V("one"))
    def append(cell, remainder, j):
        if not trim:
            return cons(cell,remainder)
        # If the tail has no one, a leading zero is also implicit. Otherwise
        # every leading zero is a real position and must still be formed.
        nm=f"tail_{j}"
        save=V(nm)
        if style=="compact-trim":
            return Let(nm,remainder,C("emit",cell,save))
        return Let(nm,remainder,
            seq(save,if_bit(cell,save,cons(cell,save)),f"_has{j}",cons(cell,save)))
    def cells(a,b,j):
        bit=xor(a,b)
        if fault=="wrong-truth":
            # Toggle the x=y=1 cell in the Boolean table; all other cells unchanged.
            bit=if_bit(H(V(a)),H(V(b)),V("one"))
        # In trim arm the value is taken before its tail, just as in the group
        # arms. Pure private order is retained; bill includes the extra Local.
        if j==k-1:
            tail=go(B(V(a)),B(V(b)))
            if trim:
                return Let(f"bit_{j}",bit,append(V(f"bit_{j}"),tail,j))
            return append(bit,tail,j)
        x=f"bval{j}"
        xa,xb=f"ap{j+1}",f"bp{j+1}"
        both=append(V(x),cells(xa,xb,j+1),j)
        # In the trimming arm the two retained vectors may differ in stored
        # length. An absent suffix is zero.
        when_a_empty=append(V(x),B(V(b)) if trim else nil(),j)
        # The branch binder xa is the (head, tail) *payload*, not a seq.
        # Keep the tagged B(a) pointer, not the shorter raw tuple.
        left_suffix=V(xa) if fault=="bad-left-tail-shape" else B(V(a))
        when_b_empty=append(V(x),left_suffix,j) if trim else nil()
        remainder=seq(B(V(a)),when_a_empty,xa,seq(B(V(b)),when_b_empty,xb,both))
        return Let(x,bit,remainder)
    expression=seq(V("a"),V("b") if trim else nil(),"ap0",
                     seq(V("b"),V("a") if trim else nil(),"bp0",cells("ap0","bp0",0)))
    return params,expression

def elim(style):
    # Standard rank argument already used in 0178. In trim only, the
    # implicit all-zero row is skipped instead of signaling every row empty:
    # it may occur earlier than another retained nonzero row.
    trim=style in ("trim","trim-sym","trim-sym-special","compact-trim")
    recur=lambda acc,p,r:C("eliminate",B(V("rs")),acc,p,r,V("zero"),V("one"))
    z=recur(cons(B(V("r")),V("out")),V("p"),V("rank"))
    new=recur(V("out"),pivot(B(V("r"))),X.plus(V("rank"),1))
    # Direct groups never read an output accumulator.
    out=cons(V("rr"),V("out"))
    if style=="compact-trim":
        out=seq(V("rr"),V("out"),"_live",out)
    use=Let("rr",C("xorrows",B(V("r")),V("pv"),V("zero"),V("one")),
                  recur(out,V("p"),V("rank")))
    one=sel(V("p"),"pivot",[(0,"_missing",new),(1,"pv",use)])
    reset=seq(V("out"),V("rank"),"_remain",
              C("eliminate",V("out"),nil(),no_pivot(),V("rank"),V("zero"),V("one")))
    empty=recur(V("out"),V("p"),V("rank")) if trim else V("rank")
    return ("rows out p rank zero one",seq(V("rows"),reset,"rs",
          seq(H(V("rs")),empty,"r",if_bit(H(V("r")),z,one))))

def symmetric_defs(special=False):
    # lower[j] is a reversed incoming prefix for each unfinished pair j.
    # Compute one bit for each upper position and insert it both into the
    # current row and the future column prefix. As in the baseline both
    # final axes are in reverse pairing order.
    def D(ps,tree):return ps,tree
    nextbit = Let("b",H(V("p")),
              C("walk",V("a"),B(V("b")),L(0),V("fuel"),V("zero"),V("one")))
    update = Let("v",nextbit,
                 C("symrow",B(V("p")),B(V("low")),V("a"),cons(V("v"),V("row")),
                   cons(cons(V("v"),H(V("low"))),V("out")),V("fuel"),V("zero"),V("one")))
    done=T(V("row"),C("restore",V("out"),nil()))
    # The table is tested only for 4<=t<=8; z is the diagonal because both
    # colors carry the same mate and the loop returns in two edges.
    rparams="pairs lower a row out fuel zero one"
    symrow=D(rparams,seq(V("pairs"),done,"p",seq(V("lower"),V("row") if special else done,"low",update)))
    mat = Let("origin",H(H(V("p"))),
              Let("a",C("symrow",B(V("p")),B(V("low")),V("origin"),
                       cons(V("zero"),H(V("low"))),nil(),V("fuel"),V("zero"),V("one")),
                  C("matrix",B(V("p")),B(V("a")),V("t"),cons(H(V("a")),V("acc")),
                    V("fast"),V("fuel"),V("zero"),V("one"))))
    matrix=D("items lower t acc fast fuel zero one",seq(V("items"),V("acc"),"p",
               seq(V("lower"),V("acc"),"low",mat)))
    prep=D("items out",seq(V("items"),V("out"),"p",
                           C("symprep",B(V("p")),cons(nil(),V("out")))))
    table=C("matrix",V("pairs"),C("symprep",V("pairs"),nil()),V("t"),nil(),
            V("fast"),V("fuel"),V("zero"),V("one"))
    main=C("eliminate",V("table"),nil(),no_pivot(),L(0),V("zero"),V("one"))
    fast=V("one") if special else X.le(V("t"),L(8),V("one"),V("zero"))
    binds=(("zero",X.zbit()),("one",X.obit()),("fast",fast),
           ("pairs",C("pairings",V("t"),L(0),nil(),V("fast"))),
           ("fuel",C("timefuel",V("t"),L(2),X.last())),("table",table))
    for n,v in reversed(binds):
        main=Let(n,v,main)
    # Outside the finite panel the symmetric fixture explicitly returns the
    # sentinel zero rather than purport to run an untested wider algorithm.
    main=Eq(V("t"),L(8),main,L(0)) if special else X.lt(V("t"),L(4),L(0),X.le(V("t"),L(8),main,L(0)))
    return dict(symrow=symrow,matrix=matrix,symprep=prep,main=D("t",main))

def specialized(repl,style):
    # The orbit-size fixture has a single offered t=8. The clock branch
    # is proved selected by that admission; unused transport arguments
    # in the affected procedures can be eliminated explicitly.
    g=X.defns("clock")
    eo=g["encode"][1]
    assert eo[0:3]==("case_of",V("fast"),"bit")
    repl["encode"]=("edges fast",eo[3][1][2])
    for n in ("pairings","enumerate"):
        ps,body=g[n]
        repl[n]=(" ".join(ps),body)
    discard={"matrix":{"t","fast"},"encode":{"fast"},"pairings":{"fast"},
             "enumerate":{"fast"}}
    index={f:frozenset(j for j,p in enumerate(repl[f][0].split()) if p in drop)
           for f,drop in discard.items()}
    def walk(e):
        tag,*v=e
        if tag=="local" or tag=="literal":return e
        if tag=="let":
            if v[0]=="fast":
                return walk(v[2])
            return ("let",v[0],walk(v[1]),walk(v[2]))
        if tag=="get":return (tag,walk(v[0]),walk(v[1]))
        if tag=="case":return (tag,v[0],v[1],walk(v[2]))
        if tag=="case_of":
            return (tag,walk(v[0]),v[1],tuple((i,n,walk(b)) for i,n,b in v[2]),
                    None if v[3] is None else walk(v[3]))
        if tag=="tuple":return (tag,tuple(walk(x) for x in v[0]))
        if tag=="prim":return (tag,v[0],tuple(walk(x) for x in v[1]))
        if tag=="call":
            ignored=index.get(v[0],frozenset())
            return (tag,v[0],tuple(walk(x) for i,x in enumerate(v[1]) if i not in ignored))
        raise AssertionError(tag)
    for n,(ps,body) in tuple(repl.items()):
        ps=" ".join(p for j,p in enumerate(ps.split()) if j not in index.get(n,frozenset()))
        repl[n]=(ps,walk(body))


def ddoc(t,k,style="group",grant=None,fault=None):
    assert t in WIDTHS
    if k==NORMAL:
        assert style=="group"
        return X.document(t,"clock",grant)
    d=X.document(t,"clock",grant)
    d["batch"]="DOT0185"
    d["start"]=f"H{t}-{style}-k{k}"
    d["context"]["program"]=d["start"]
    repl={"xorrows":xor_group(k,style,fault)}
    if style!="group":
        repl["eliminate"]=elim(style)
    if style in ("sym","trim-sym","sym-special","trim-sym-special","compact-trim"):
        repl.update(symmetric_defs(style.endswith("-special") or style=="compact-trim"))
        del d["program"]["definitions"]["row"]
        del d["program"]["definitions"]["scanwalk"]
    if style=="compact-trim":
        repl["emit"]=("b r",seq(V("r"),if_bit(V("b"),V("r"),cons(V("b"),V("r"))),"_has",cons(V("b"),V("r"))))
    if style=="compact-trim":
        assert t==8
        specialized(repl,style)
    replace(d,repl)
    d["selection"][1]=next(s for s,x in d["program"]["definitions"]["main"]["sites"].items() if x[:2]==["call","eliminate"])
    return d

def names(d):
    # Alpha-short written site IDs only: retains definitions, binding
    # positions, and exact resolved sites incl. separate selections.
    # Keep this operation explicit; it changes model trace strings.
    e=copy.deepcopy(d)
    abc="0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    def idn(n):
        out=""
        while True:
            n,j=divmod(n,len(abc)); out=abc[j]+out
            if n==0:return out
    for f,q in e["program"]["definitions"].items():
        trans={s:"s"+idn(j) for j,s in enumerate(q["sites"])}
        assert set(q["parameters"]).isdisjoint(trans.values())
        q["root"]=trans[q["root"]]
        def one(r):
            tag=r[0]
            qrow=list(r)
            if tag=="local":
                bits=r[1].split(".")
                if bits[1] in trans:bits[1]=trans[bits[1]]
                qrow[1]=".".join(bits)
            elif tag in ("call","prim"):
                qrow[2]=[trans[x] for x in r[2]]
            elif tag=="tuple":
                qrow[1]=[trans[x] for x in r[1]]
            elif tag in ("let","get"):
                qrow[1],qrow[2]=trans[r[1]],trans[r[2]]
            elif tag=="case":
                qrow[3]=trans[r[3]]
            elif tag=="case_of":
                qrow[1]=trans[r[1]]
                qrow[3]=[[j,trans[x]] for j,x in r[3]]
                qrow[4]=None if r[4] is None else trans[r[4]]
            return qrow
        q["sites"]={trans[s]:one(r) for s,r in q["sites"].items()}
        if e["selection"][0]==f:e["selection"][1]=trans[e["selection"][1]]
    return e

def encode(d,pretty=False):
    if pretty:
        return json.dumps(d,indent=2,ensure_ascii=True)+"\n"
    return json.dumps(d,separators=(",",":"),ensure_ascii=True)

def emit(pretty_paths,selected8):
    def retain(path,data):
        if path.exists():
            assert path.read_bytes()==data,(path,"would change already emitted document")
        else:
            path.write_bytes(data)
    for out in (READABLE,COMPACT):
        out.mkdir(exist_ok=True)
    for t in (4,6):
        original=pretty_paths/f"H{t}.json"
        raw=original.read_bytes()
        p=READABLE/f"H{t}.json"
        retain(p,raw)
        q=COMPACT/f"H{t}.json"
        retain(q,encode(json.loads(raw)).encode())
        assert json.loads(p.read_bytes())==json.loads(q.read_bytes())
    p=READABLE/"H8.json"; q=COMPACT/"H8.json"
    retain(p,encode(selected8,True).encode());retain(q,encode(selected8).encode())
    assert json.loads(p.read_bytes())==json.loads(q.read_bytes())
    return {t:{"readable":(READABLE/f"H{t}.json").stat().st_size,
               "minified":(COMPACT/f"H{t}.json").stat().st_size} for t in WIDTHS}
