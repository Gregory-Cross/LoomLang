"""Generate bounded Loom paper starts; algorithms are written as resolved Loom nodes."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from pack_sites import Pack

HERE = Path(__file__).resolve().parent
W_CAP = 12_000_000
C_CAP = 12_000_000


def V(x): return ("local", x)
def L(x): return ("literal", x)
def T(*a): return ("tuple", a)
def G(t, i): return ("get", t, i)
def Size(t): return ("length", t)
def A(a, b): return ("prim", "add", (a, b))
def C(name, *xs): return ("call", name, xs)
def Let(name, a, b): return ("let", name, a, b)
def Head(t): return G(t, L(0))
def Tail(t): return G(t, L(1))
def Inc(t): return A(t, L(1))
def Cons(x, parent): return T(x, parent)
def cmp(a, b, num, yes, no):
    return ("case_of", ("prim", "compare", (a, b)), "order", ((num, "_payload", yes),), no)
def Eq(a, b, yes, no): return cmp(a, b, 1, yes, no)
def Lt(a, b, yes, no): return cmp(a, b, 0, yes, no)


def spanning_definitions(mutant=False):
    """Graph carrier = (vertex count, finite ordered tuple of unordered edges)."""
    graph = V("input")
    setup = Let("n", Head(graph), Let("edges", Tail(graph),
              Let("m", Size(V("edges")),
                  C("choices", V("n"), V("edges"), V("m"), L(0), L(0), T()))))
    choice_next = lambda taken, trail: C("choices", V("n"), V("edges"), V("m"),
                                          Inc(V("i")), taken, trail)
    choose = Eq(Inc(V("picked")), V("n"),
                C("score", V("n"), V("trail")),
                Eq(V("i"), V("m"), L(0),
                   A(choice_next(Inc(V("picked")),
                                 Cons(G(V("edges"), V("i")), V("trail"))),
                     choice_next(V("picked"), V("trail")))))
    lookup = Eq(V("scan"), V("k"), V("point"),
                Let("first", Head(V("history")),
                    Eq(Head(V("first")), V("point"),
                       Tail(V("first")),
                       C("lookup", Tail(V("history")), V("k"), Inc(V("scan")), V("point")))))
    root = Let("up", C("lookup", V("history"), V("k"), L(0), V("point")),
               Eq(V("up"), V("point"), V("point"),
                  C("rootof", V("history"), V("k"), V("up"))))
    merged = C("accept", V("n"), Tail(V("trail")), Inc(V("k")),
               Cons(T(V("r"), V("s")), V("history")))
    process = Eq(Inc(V("k")), V("n"), L(1),
                 Let("edge", Head(V("trail")),
                     Let("r", C("rootof", V("history"), V("k"), Head(V("edge"))),
                         Let("s", C("rootof", V("history"), V("k"), Tail(V("edge"))),
                             Eq(V("r"), V("s"), L(1 if mutant else 0), merged)))))
    return {
        "main": (("input",), A(setup, L(0))),
        "choices": (("n", "edges", "m", "i", "picked", "trail"), choose),
        "score": (("n", "trail"), C("accept", V("n"), V("trail"), L(0), T())),
        "accept": (("n", "trail", "k", "history"), process),
        "rootof": (("history", "k", "point"), root),
        "lookup": (("history", "k", "scan", "point"), lookup),
    }


def canonical_definitions(mutant=False):
    """Graph carrier = n×n adjacency tuple; return sentinel-prefixed upper row."""
    adj = V("input")
    setup = Let("n", Size(adj), C("perm", adj, V("n"), L(0), T(), L(0), L(0)))
    wins = Lt(V("best"), V("body"), V("body"), V("best")) if mutant else (
        Lt(V("body"), V("best"), V("body"), V("best")))
    done = Let("body", C("rowcode", V("adj"), V("n"), V("trail"), L(0), L(1), L(1)),
               Eq(V("best"), L(0), V("body"), wins))
    pursue = lambda best: C("perm", V("adj"), V("n"), V("depth"), V("trail"),
                             Inc(V("i")), best)
    descend = C("perm", V("adj"), V("n"), Inc(V("depth")),
                Cons(V("i"), V("trail")), L(0), V("best"))
    choose = Eq(V("depth"), V("n"), done,
                Eq(V("i"), V("n"), V("best"),
                   Eq(C("used", V("trail"), V("depth"), L(0), V("i")), L(1),
                      pursue(V("best")),
                      Let("nextbest", descend, pursue(V("nextbest"))))))
    used = Eq(V("scan"), V("end"), L(0),
              Eq(Head(V("trail")), V("point"), L(1),
                 C("used", Tail(V("trail")), V("end"), Inc(V("scan")), V("point"))))
    nth = Eq(V("at"), V("goal"), Head(V("trail")),
             C("nth", Tail(V("trail")), Inc(V("at")), V("goal")))
    # The path through rowcode is self-tail; index scans are separate helper frames.
    step = Eq(V("i"), V("n"), V("code"),
              Eq(V("j"), V("n"),
                 C("rowcode", V("adj"), V("n"), V("trail"), Inc(V("i")),
                   A(V("i"), L(2)), V("code")),
                 Let("a", C("nth", V("trail"), L(0), V("i")),
                     Let("b", C("nth", V("trail"), L(0), V("j")),
                         C("rowcode", V("adj"), V("n"), V("trail"), V("i"), Inc(V("j")),
                           A(A(V("code"), V("code")), G(G(V("adj"), V("a")), V("b"))))))))
    return {
        "main": (("input",), A(setup, L(0))),
        "perm": (("adj", "n", "depth", "trail", "i", "best"), choose),
        "used": (("trail", "end", "scan", "point"), used),
        "rowcode": (("adj", "n", "trail", "i", "j", "code"), step),
        "nth": (("trail", "at", "goal"), nth),
    }


def make_doc(name, arg, defs, declaration=None):
    p = Pack()
    handle = p.pool_ref(arg)
    f = {d: p.definition(d, params, body) for d, (params, body) in defs.items()}
    return {"batch":"DOT0179", "start":name,
            "context": {"admission":"a3b-paper", "admission_map":"h0="+handle,
                        "build":"paper-no-installed-image", "descriptors":{
                            "canonical":"A3B-paper", "hash": sha256((HERE/"PROFILE.md").read_bytes()).hexdigest(),
                            "profile":"a3b-pair"},
                        "export":"b", "program":name, "schedule":"no-external-interruption",
                        "scope":"serial-root"},
            "pool":p.pool, "admissions":{"h0":handle}, "offered":["h0"],
            "grant":{"W":W_CAP,"C":C_CAP}, "declarations":declaration or {}, "builtin_pool":[],
            "program":{"entry":"main","definitions":f}, "selection":["main",f["main"]["root"],1]}


def labelled_edges(n): return tuple(combinations(range(n), 2))


def adjacency(n, es):
    assert n in (3,4)
    s = set(es)
    assert len(es)==len(s) and s <= set(labelled_edges(n))
    return tuple(tuple(int((min(i,j),max(i,j)) in s) for j in range(n)) for i in range(n))


def tree_doc(name,n,es,mutant=False):
    assert n in (3,4,5) and set(es) <= set(labelled_edges(n)) and len(es)==len(set(es))
    return make_doc(name,(n,tuple(es)),spanning_definitions(mutant))


def canon_doc(name,n,es,mutant=False):
    return make_doc(name,adjacency(n,es),canonical_definitions(mutant))


P3 = ((0,1),(1,2))
P4 = ((0,1),(1,2),(2,3))
C4 = ((0,1),(0,3),(1,2),(2,3))
ISOLATED_TRIANGLE = ((0,1),(0,2),(1,2))


def graph_specs():
    # The 4 requested ordinary examples are separate from the 3 tree census controls.
    yield "programs","TREE-K3",3,labelled_edges(3),False
    yield "programs","TREE-K4",4,labelled_edges(4),False
    yield "controls","TREE-K5",5,labelled_edges(5),False
    yield "controls","TREE-C4",4,C4,False
    yield "controls","TREE-TRIANGLE-PLUS-ISOLATE",4,ISOLATED_TRIANGLE,False
    yield "controls","TREE-WRONG-ACCEPT-CYCLE",4,ISOLATED_TRIANGLE,True
    yield "programs","CANON-P3",3,P3,False
    yield "programs","CANON-P4",4,P4,False
    yield "controls","CANON-WRONG-MAX",4,P4,True


def micro_docs():
    main = lambda e: {"main": (("input",),e)}
    # Fixed marks sample the root; all root forms are priced.
    yield make_doc("MICRO-REUSE",2,main(V("input")))
    yield make_doc("MICRO-WRAP-GET",2,main(Head(T(V("input")))))
    yield make_doc("MICRO-LENGTH-LITERAL", (0,1),main(L(2)))
    yield make_doc("MICRO-LENGTH",(0,1),main(Size(V("input"))))
    yield make_doc("MICRO-ONE-POSITION",2,{
        "main": (("input",),C("first", V("input"))),
        "first": (("x",),V("x"))})
    yield make_doc("MICRO-TWO-POSITIONS",2,{
        "main": (("input",),C("first", V("input"), V("input"))),
        "first": (("x","y"),V("x"))})
    yield make_doc("MICRO-DIRECT",0,main(A(L(1),L(0))))
    yield make_doc("MICRO-CHOOSE",0,main(A(Eq(L(1),L(1),L(1),L(0)),L(0))))
    wrong_choice = ("case_of",("case","other",0,L(0)),"right",(),L(7))
    read_none = ("case_of",wrong_choice,"option",((0,"empty",L(1)),(1,"unused",L(2))),None)
    yield make_doc("MICRO-BARE-NONE",0,main(A(read_none,L(0))), {"other":1,"right":1})


def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=True,allow_nan=False)+"\n",
                    encoding="utf-8",newline="\n")
