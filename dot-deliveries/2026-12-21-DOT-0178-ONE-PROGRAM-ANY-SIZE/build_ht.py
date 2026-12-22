"""Construct the Card 0178 paper a3b-pair start; no host matching data."""
from hashlib import sha256
from pathlib import Path
from author0176_pack import V,L,T,G,A,Eq,C,Let,Pack,write

HERE=Path(__file__).resolve().parent
ARMS=("scan","index","clock")
SIZES=(4,6,8)
CAP={"W":200_000_000,"C":50_000_000}

def sel(value,choice,arms,otherwise=None):
    return ("case_of",value,choice,tuple(arms),otherwise)

def mk(choice,tag,payload):
    return ("case",choice,tag,payload)

def nil(): return mk("seq",0,T())
def cons(head,tail): return mk("seq",1,T(head,tail))
def no_pivot(): return mk("pivot",0,T())
def pivot(row): return mk("pivot",1,row)
def zbit(): return mk("bit",0,T())
def obit(): return mk("bit",1,T())
def last(): return mk("clock",0,T())
def more(rem): return mk("clock",1,rem)
def H(p): return G(p,L(0))
def B(p): return G(p,L(1))
def plus(x,k): return A(x,L(k))
def seq(v,no,bind,yes): return sel(v,"seq",[(0,"_nil",no),(1,bind,yes)])
def if_bit(v,no,yes): return sel(v,"bit",[(0,"_zero",no),(1,"_one",yes)])
def lt(x,y,yes,no): return sel(("prim","compare",(x,y)),"order",[(0,"_lt",yes)],no)
def le(x,y,yes,no): return sel(("prim","compare",(x,y)),"order",[(2,"_gt",no)],yes)
def defns(arm):
    assert arm in ARMS
    defs={}
    def D(name,params,body):
        defs[name]=(tuple(params.split()),body)

    D("restore","r tail",
      seq(V("r"),V("tail"),"p",
          C("restore",B(V("p")),cons(H(V("p")),V("tail")))))
    # Free vertices live in a list. Process the smallest remaining list
    # position next; the numeric order is whatever the in-program range produced.
    # A pending state contains exactly (unmatched vertices, already fixed edges).
    child=T(V("remaining"),cons(T(V("a"),V("b")),V("edges")))
    children=C("children",V("after"),cons(V("b"),V("rev")),V("a"),V("edges"),cons(child,V("todo")))
    children=Let("remaining",C("restore",V("rev"),V("after")),children)
    children=Let("b",H(V("bs")),Let("after",B(V("bs")),children))
    D("children","choices rev a edges todo",seq(V("choices"),V("todo"),"bs",children))
    mate_step=Eq(H(V("e")),V("u"),B(V("e")),
                 Eq(B(V("e")),V("u"),H(V("e")),C("mate",V("u"),B(V("p")))))
    D("mate","u edges",seq(V("edges"),L(0),"p",Let("e",H(V("p")),mate_step)))

    if arm!="scan":
        raw=T(*(V(f"m{i}") for i in range(8)))
        if arm=="clock":
            flagged=T(*(C("flag",V(f"m{i}")) for i in range(8)))
            raw=T(raw,flagged)
            D("flag","u",Eq(V("u"),L(0),mk("landing",0,T()),mk("landing",1,V("u"))))
        for i in reversed(range(8)):
            raw=Let(f"m{i}",C("mate",L(i),V("edges")),raw)
        D("encode","edges fast",if_bit(V("fast"),V("edges"),raw))
    else:
        D("encode","edges fast",V("edges"))

    leaf=C("enumerate",V("rest"),cons(C("encode",V("edges"),V("fast")),V("out")),V("fast"))
    expand=C("enumerate",C("children",B(V("f")),nil(),H(V("f")),V("edges"),V("rest")),V("out"),V("fast"))
    enum=seq(V("free"),leaf,"f",expand)
    for name,value in reversed((("state",H(V("work"))),("free",H(V("state"))),
                                ("edges",B(V("state"))),("rest",B(V("work"))))):
        enum=Let(name,value,enum)
    D("enumerate","todo out fast",seq(V("todo"),V("out"),"work",enum))
    D("pairings","t i free fast",
      Eq(V("i"),V("t"),C("enumerate",cons(T(V("free"),nil()),nil()),nil(),V("fast")),
         C("pairings",V("t"),plus(V("i"),1),cons(V("i"),V("free")),V("fast"))))
    if arm=="clock":
        D("timefuel","t i result",
          lt(V("i"),V("t"),C("timefuel",V("t"),plus(V("i"),2),more(V("result"))),V("result")))

    def numeric_walk(name,hop):
        D(name,"a b t x d zero one",
          Let("at",hop,Let("dnext",plus(V("d"),2),
              Eq(V("at"),L(0),Eq(V("dnext"),V("t"),V("one"),V("zero")),
                 C(name,V("a"),V("b"),V("t"),V("at"),V("dnext"),V("zero"),V("one"))))))
    numeric_walk("scanwalk",C("mate",C("mate",V("x"),V("a")),V("b")))
    if arm=="index":
        numeric_walk("walk",G(V("b"),G(V("a"),V("x"))))
    if arm=="clock":
        # A has raw numeric mates. B has the mate represented as a zero/nonzero
        # landing tag. A clock of k limbs permits exactly k paired hops; reaching
        # zero earlier is an immediate rejection, *not* a divisibility score.
        hit=sel(V("fuel"),"clock",[(0,"_last",V("one")),(1,"_short",V("zero"))])
        miss=sel(V("fuel"),"clock",[(0,"_last",V("zero")),
                                   (1,"rest",C("walk",V("a"),V("b"),V("next"),V("rest"),V("zero"),V("one")))])
        D("walk","a b x fuel zero one",
          sel(G(V("b"),G(V("a"),V("x"))),"landing",[(0,"_hit",hit),(1,"next",miss)]))

    scan=C("scanwalk",V("a"),V("b"),V("t"),L(0),L(0),V("zero"),V("one"))
    if arm=="clock":
        fastwalk=C("walk",V("a"),B(V("b")),L(0),V("fuel"),V("zero"),V("one"))
    if arm=="index":
        fastwalk=C("walk",V("a"),V("b"),V("t"),L(0),L(0),V("zero"),V("one"))
    bit=scan if arm=="scan" else if_bit(V("fast"),scan,fastwalk)
    D("row","pairs t a acc fast fuel zero one",
      seq(V("pairs"),V("acc"),"p",
          Let("b",H(V("p")),
          Let("v",bit,
          C("row",B(V("p")),V("t"),V("a"),cons(V("v"),V("acc")),V("fast"),
            V("fuel"),V("zero"),V("one"))))))
    component=H(V("p"))
    if arm=="clock":
        component=if_bit(V("fast"),component,H(component))
    D("matrix","items pairs t acc fast fuel zero one",
      seq(V("items"),V("acc"),"p",
          Let("a",component,
          Let("r",C("row",V("pairs"),V("t"),V("a"),nil(),V("fast"),V("fuel"),V("zero"),V("one")),
          C("matrix",B(V("p")),V("pairs"),V("t"),cons(V("r"),V("acc")),V("fast"),
            V("fuel"),V("zero"),V("one"))))))

    # xorrows accumulates backwards; restore is a different (one-frame) helper
    # and returns its forward order once. No non-tail self-call anywhere.
    xor=if_bit(H(V("ap")), H(V("bp")), if_bit(H(V("bp")),V("one"),V("zero")))
    D("xorrows","a b out zero one",
      seq(V("a"),C("restore",V("out"),nil()),"ap",
          seq(V("b"),nil(),"bp",
              Let("bitval",xor,C("xorrows",B(V("ap")),B(V("bp")),cons(V("bitval"),V("out")),
                                  V("zero"),V("one"))))))
    recur=lambda acc,p,r: C("eliminate",B(V("rs")),acc,p,r,V("zero"),V("one"))
    zerobr=recur(cons(B(V("r")),V("out")),V("p"),V("rank"))
    newp=recur(V("out"),pivot(B(V("r"))),plus(V("rank"),1))
    usep=Let("rr",C("xorrows",B(V("r")),V("pv"),nil(),V("zero"),V("one")),
             recur(cons(V("rr"),V("out")),V("p"),V("rank")))
    onebr=sel(V("p"),"pivot",[(0,"_missing",newp),(1,"pv",usep)])
    restart=seq(V("out"),V("rank"),"_remain",
                C("eliminate",V("out"),nil(),no_pivot(),V("rank"),V("zero"),V("one")))
    D("eliminate","rows out p rank zero one",
      seq(V("rows"),restart,"rs",
          seq(H(V("rs")),V("rank"),"r",if_bit(H(V("r")),zerobr,onebr))))

    # An optional accelerator for the same algorithm: for <=8 vertices
    # only, use constant-arity tuples for quick slot access. Above eight,
    # the very same program uses edge-list lookup; no external matching input.
    fast=V("zero") if arm=="scan" else le(V("t"),L(8),V("one"),V("zero"))
    fuel=C("timefuel",V("t"),L(2),last()) if arm=="clock" else L(0)
    main=C("eliminate",V("table"),nil(),no_pivot(),L(0),V("zero"),V("one"))
    bindings=(("zero",zbit()),("one",obit()),("fast",fast),
              ("pairs",C("pairings",V("t"),L(0),nil(),V("fast"))),("fuel",fuel),
              ("table",C("matrix",V("pairs"),V("pairs"),V("t"),nil(),V("fast"),V("fuel"),V("zero"),V("one"))))
    for name,value in reversed(bindings):
        main=Let(name,value,main)
    D("main","t",lt(V("t"),L(2),L(0),main))
    return defs

def document(t,arm,grant=None):
    p=Pack()
    for i in range(9):
        p.pool_ref(i)
    defs={name:p.definition(name,ps,body) for name,(ps,body) in defns(arm).items()}
    sel_site=next(s for s,row in defs["main"]["sites"].items() if row[:2]==["call","eliminate"])
    doc={
        "batch":"DOT0178",
        "start":"matchings-rank-"+arm,
        "context":{
            "admission":"a3b-paper","admission_map":"single-natural","build":"paper-no-installed-image",
            "descriptors":{"canonical":"A3B-paper","hash":sha256((HERE/"PROFILE.md").read_bytes()).hexdigest(),
                           "profile":"a3b-pair"},
            "export":"b","program":"matchings-rank-"+arm,"schedule":"no-external-interruption",
            "scope":"serial-root"
        },
        "pool":p.pool,"admissions":{"h0":p.pool_ref(t)},"offered":["h0"],
        "grant":CAP.copy() if grant is None else grant.copy(),
        "declarations":{"seq":2,"bit":2,"pivot":2,"landing":2,"clock":2},
        "builtin_pool":[],"program":{"entry":"main","definitions":defs},
        "selection":["main",sel_site,1]
    }
    assert all(type(n) is int for n in doc["pool"].values())
    return doc

if __name__=="__main__":
    from argparse import ArgumentParser
    import json
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--measure",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    cfg=parser.parse_args()
    measured=json.loads(cfg.measure.read_text())
    selected=measured["winner"]
    for t in SIZES:
        row=next(r for r in measured["runs"] if r["t"]==t and r["arm"]==selected)
        assert row["status"]=="returned"
        write(cfg.out/f"H{t}.json",document(t,selected,row["debit"]))
