"""Card 0193: seeded study offers and fixed, disjoint-profile coverage controls."""
import copy
import random
from collections import Counter
from model import Caps, E3_DI, evaluate

B8 = "b8-pair"
A = "a3a-pair"
B = "a3b-pair"
OBSERVERS = ("ordinary","linked-exact")
SEED = 18720261221
RECHECK = 18720261222
BALANCED = 18720261223
BALANCED_RECHECK = 18720261224
RELEASE = 18720261231
RELEASE_RECHECK = 18720261232


class Build:
    def __init__(self, profile, index, x):
        self.profile = profile
        self.pool = {}
        self.content = {}
        self.decls = [["A",2],["B",2]]
        self.program = {}
        self.reserved = []
        if profile == B8:
            self.reserved.extend((self.intern(["tuple",[]]),))
            self.reserved.append(self.intern(["case","option",2,0,self.reserved[0]]))
        self.input = self.intern(x)
        self.index = index

    def intern(self, v):
        k = repr(v)
        if k not in self.content:
            i = f"p{len(self.pool)}"
            if self.profile == B8 and type(v) is int:
                digit = bin(v)[2:][::-1]
                v = ["natural",len(digit),digit]
            self.pool[i] = v
            self.content[k] = i
        return self.content[k]

    def choice(self, label,n,ord,p):
        return self.intern(["case",label,n,ord,p])

    def definition(self, d, params, body=None, rules=None):
        sites = {}
        def walk(expr):
            tag,*xs = expr
            n = f"n{len(sites)}"
            sites[n] = None
            if tag == "input":
                site = ["local", d+"."+params[0]]
            elif tag == "local":
                site = ["local", d+"."+xs[0]]
            elif tag == "literal":
                site = ["literal", self.intern(xs[0])]
            elif tag == "pool":
                site = ["literal", xs[0]]
            elif tag == "let":
                site = ["let", walk(xs[0]), None]
                site[2] = walk(xs[1](n))
            elif tag == "call":
                site = ["call",xs[0],[walk(a) for a in xs[1]]]
            elif tag == "tuple":
                site = ["tuple",[walk(a) for a in xs[0]]]
            elif tag == "case":
                site = ["case",xs[0],xs[1],walk(xs[2])]
            elif tag == "case_of":
                tgt = walk(xs[0])
                arms = [[j, walk(body(n,pos))] for pos,(j,body) in enumerate(xs[2])]
                site = ["case_of",tgt,xs[1],arms,None if xs[3] is None else walk(xs[3])]
            elif tag == "prim":
                l = walk(xs[1])
                r = l if xs[2] is None else walk(xs[2])
                site = ["prim",xs[0],[l,r]]
            elif tag == "get":
                site = ["get",walk(xs[0]),walk(xs[1])]
            elif tag == "length":
                site = ["length",walk(xs[0])]
            else:
                raise AssertionError(tag)
            sites[n] = site
            return n
        definition = {"parameters":list(params),"sites":sites}
        if rules is None:
            definition["root"] = walk(body)
        else:
            definition["rules"] = [{"patterns":p,"body":walk(b)} for p,b in rules]
        self.program[d] = definition

    def finish(self, expr):
        self.definition("d",("x",),expr)
        tag = f"doc-{self.index:03}"
        doc = {"batch":"synthetic-0187","start":tag,
               "context":{"admission":"paper-bound","admission_map":"synthetic-map-"+tag,"build":"paper-evaluator",
                          "descriptors":{"canonical":"E3-source-rows" if self.profile!=B8 else "B8-trial-source-rows",
                                         "hash":E3_DI if self.profile!=B8 else "not-an-installed-binding","profile":self.profile},
                          "export":"b","program":"synthetic-program-"+tag,"schedule":"no-external-interruption",
                          "scope":"serial-root"},
               "pool":self.pool,"builtin_pool":self.reserved,"admissions":{"H0":self.input},"offered":["H0"],
               "grant":{"W":4096,"C":1024},"declarations":self.decls,
               "program":{"entry":"d","definitions":self.program},"selection":["d","entry",1]}
        if self.profile == B8:
            doc["fixture_key"] = "synthetic-0187/"+tag
            doc["admission_mode"] = "program-choice-roots"
        return doc


I = ("input",)
def L(n): return ("literal",n)
def V(n): return ("local",n)
def P(pool): return ("pool",pool)
def T(*fields): return ("tuple",fields)
def K(choice,j,e): return ("case",choice,j,e)
def F(name,*args): return ("call",name,args)
def Ltr(x,y): return ("let",x,y)
def Op(name,x,y): return ("prim",name,x,y)
def Av(j,f): return (j,f)
def Ax(x,name,arms,other): return ("case_of",x,name,arms,other)
def Var(name): return ["var",name]
def Con(name,j,*args): return ["con",name,j,list(args)]


SHAPES = (
    "let", "add", "add-wrong", "sub", "sub-wrong", "compare-equal-width",
    "compare-diff-width", "compare-wrong", "get-in", "get-out", "get-wrong",
    "length-good", "length-wrong", "case-nested", "call-nested", "call-order", "call-bare",
    "analysis-mapped", "analysis-else", "analysis-outside", "match-reorder",
    "match-empty", "match-group", "unmatched", "tail", "b8-short", "b8-unit",
    "b8-funded", "b8-zero", "b8-wrong", "b8-compare",
)


def make(shape,rng,index,caps=Caps()):
    x = rng.randrange(1 << min(5,caps.bits))
    y = rng.randrange(1 << min(5,caps.bits))
    a,b = (A if rng.randrange(2) else B), B
    g = Build(B8 if shape.startswith("b8-") else b if shape in {
        "call-bare","analysis-mapped","analysis-else","analysis-outside",
        "match-reorder","match-empty","match-group","unmatched","tail"} else a,index,x)
    if shape == "let":
        return g.finish(Ltr(L(y),lambda s:T(V(s),I,V(s))))
    if shape == "add":
        return g.finish(Op("add",I,L(y)))
    if shape == "add-wrong":
        return g.finish(Op("add",K("A",0,I),T()))
    if shape == "sub":
        return g.finish(Op("sub",I,L(y)))
    if shape == "sub-wrong":
        return g.finish(Op("sub",I,T()))
    if shape == "compare-equal-width":
        n = rng.choice([2,3])
        return g.finish(Op("compare",L(n),rng.choice([None,L(5-n)])))
    if shape == "compare-diff-width":
        return g.finish(Op("compare",L(0),L(2+y%16)))
    if shape == "compare-wrong":
        return g.finish(Op("compare",I,T(I)))
    if shape == "get-in":
        return g.finish(("get",T(I,L(y),I),L(rng.randrange(3))))
    if shape == "get-out":
        return g.finish(("get",T(I,L(y)) if y % 2 else T(),L(2+y)))
    if shape == "get-wrong":
        return g.finish(("get",I,L(0)) if y%2 else ("get",T(I),K("B",1,L(y))))
    if shape == "length-good":
        return g.finish(("length",T(*[I]*rng.randrange(4))))
    if shape == "length-wrong":
        return g.finish(("length",K("A",1,I) if y%2 else I))
    if shape == "case-nested":
        return g.finish(K("A",0,K("B",y%2,I)))
    if shape == "call-nested":
        g.definition("f",("p",),V("p"))
        g.definition("g",("p",),V("p"))
        return g.finish(F("g",Ltr(L(y),lambda s:F("f",I))))
    if shape == "call-order":
        g.definition("f",("p","q"),V("p"))
        return g.finish(F("f",L(y),K("A",0,K("B",0,I))))
    if shape == "call-bare":
        g.definition("f",("p",),V("p"))
        operand = Ax(K("B",0,I),"A",[Av(0,lambda s,i:V(s+".b"+str(i)))],L(y))
        return g.finish(F("f",operand))
    if shape == "analysis-mapped":
        return g.finish(Ax(K("A",y%2,I),"A",
            [Av(1,lambda s,i:L(x+1)), Av(0,lambda s,i:V(s+".b"+str(i)))],None))
    if shape == "analysis-else":
        return g.finish(Ax(K("A",1,I),"A",[Av(0,lambda s,i:V(s+".b"+str(i)))], L(y)))
    if shape == "analysis-outside":
        return g.finish(Ax(K("B",0,I),"A",[Av(0,lambda s,i:V(s+".b"+str(i)))], L(y)))
    if shape == "match-reorder":
        g.definition("f",("p",),rules=[([Var("any")],L(y)),([Con("A",0)],L(y+1))])
        return g.finish(F("f",K("A",0,T())))
    if shape == "match-empty":
        g.definition("f",("p",),rules=[([Con("A",0)],L(y)),([Var("other")],L(y+1))])
        return g.finish(F("f",K("A",0,I)))
    if shape == "match-group":
        g.definition("f",("p","q"),rules=[([Var("v"),Var("w")], T(V("r0.v"),V("r0.w")))])
        return g.finish(F("f",I,I))
    if shape == "unmatched":
        g.definition("f",("p","q"),rules=[([Con("A",0),Var("j")],L(y))])
        fail = F("f",K("B",0,I),I)
        wrapper = rng.randrange(4)
        expr = (T(L(y),fail,I) if wrapper == 0 else K("A",1,fail) if wrapper == 1 else
                Ax(fail,"B",[Av(0,lambda s,i: I)],L(y)) if wrapper == 2 else Op("add",fail,L(y)))
        return g.finish(expr)
    if shape == "tail":
        for _ in range(2+y%3):
            g.input = g.choice("A",2,1,g.input)
        g.definition("f",("p",),rules=[
            ([Con("A",1,Var("rest"))],Ltr(L(y),lambda s:F("f",V("r0.rest")))),
            ([Var("done")],V("r1.done"))])
        return g.finish(F("f",I))
    if shape == "b8-short":
        return g.finish(Op("divmod",L(y%2),L(3+y)))
    if shape == "b8-unit":
        return g.finish(Op("divmod",I,L(1)))
    if shape == "b8-funded":
        return g.finish(Op("divmod",L(16+y%16),L(2+x%5)))
    if shape == "b8-zero":
        return g.finish(Op("divmod",I,L(0)))
    if shape == "b8-wrong":
        empty = g.reserved[0]
        return g.finish(Op("divmod",P(empty if y%2 else g.reserved[1]),I))
    if shape == "b8-compare":
        return g.finish(Op("compare",L(2+y%2),None if y%2 else I))
    raise ValueError(shape)


def frontier(doc,mode,rng,index,caps=Caps(),call_frontier=False):
    full=evaluate(doc,"linked-exact",caps)
    assert full["status"] == "classified", (doc["start"],full)
    es = full["events"]
    choice = [e for e in es[1:] if e["phase"]=="Commit"]
    event = choice[(index+rng.randrange(len(choice)))%len(choice)] if choice else es[0]
    if mode == "W" and call_frontier:
        defs = doc["program"]["definitions"]
        ruled = [e for e in choice if e["row"]=="call.ordinary"
                 and "rules" in defs[defs[e["site"][0]]["sites"][e["site"][1]][1]]]
        if ruled:
            event = ruled[0]
    if mode in ("C","WC"):
        sized = [e for e in choice if e["debit"][1] > 0]
        if sized:
            event = sized[rng.randrange(len(sized))]
        else:
            mode = "W" if mode=="WC" else "generous"
    if mode in ("W", "C", "WC", "exact"):
        w,c = event["debit"]
        p,q = event["available_before"]
        used = (4096-p,1024-q)
        doc["grant"] = {
            "W": used[0]+w-1 if mode in ("W","WC") else used[0]+w if mode=="exact" else 4096,
            "C": used[1]+c-1 if mode in ("C","WC") else used[1]+c if mode=="exact" else 1024}
    elif mode in ("before-quote","hold","commit","unreached"):
        if mode=="before-quote" and doc["context"]["descriptors"]["profile"]==B8:
            mode="hold"
        loc=list(event["site"])
        if mode=="unreached":
            loc[2]+=20
        doc["context"]["schedule"] = {"selection":loc,"after":"commit" if mode=="unreached" else mode,
                                      "cause":"synthetic-marker"}
    if index % 5 == 0:
        doc["selection"] = ["d","entry",1]
    elif index % 11 == 1:
        doc["selection"] = [*event["site"][:2],event["site"][2]+20]
    else:
        doc["selection"] = list(event["site"])
    return mode


PLANTS = (
    "missing-W","missing-C","missing-both","visit-zero","unknown-occurrence","structural-selection",
    "unadmitted-handle","built-in-choice-redeclared","duplicate-choice-declaration","descriptor",
    "root-range","undeclared-choice","case-number-out-of-range","undeclared-analysis-choice",
    "duplicate-branch-number","branch-number-out-of-range","incomplete-case-coverage","empty-rule-definition",
    "rule-head-arity","duplicate-pattern-variable","undeclared-pattern-choice","pattern-alternative-out-of-range",
    "missing-analysis-row","missing-rule-row","unadmitted-handle",
)


def planted(label,rng,index):
    x = rng.randrange(32)
    selection_observer = label in ("visit-zero","unknown-occurrence","structural-selection")
    if label == "structural-selection":
        doc = make("let",rng,index)
    elif label in ("descriptor","root-range"):
        g = Build(A,index,x)
        r = g.choice("A",2,1,g.input)
        g.reserved.append(r)
        doc = g.finish(I)
    elif label in ("undeclared-choice","case-number-out-of-range"):
        g = Build(A,index,x)
        doc = g.finish(K("A",0,I))
    elif label in ("undeclared-analysis-choice","duplicate-branch-number","branch-number-out-of-range","missing-analysis-row"):
        g = Build(B,index,x)
        doc = g.finish(Ax(I,"A",[Av(0,lambda s,i:L(2)),Av(1,lambda s,i:L(5))],L(7)))
    elif label == "incomplete-case-coverage":
        g = Build(B,index,x)
        g.decls[0][1] = 1
        doc = g.finish(Ax(I,"A",[Av(0,lambda s,i:L(2))],None))
    elif label in ("empty-rule-definition","rule-head-arity","duplicate-pattern-variable",
                   "undeclared-pattern-choice","pattern-alternative-out-of-range","missing-rule-row"):
        g = Build(B,index,x)
        args,heads=("p",),[([Con("A",0)],L(6))]
        if label == "duplicate-pattern-variable":
            args,heads=("p","q"),[([Var("v"),Var("w")],V("r0.v"))]
        g.definition("f",args,rules=heads)
        doc = g.finish(F("f",*([I]*len(args))))
    else:
        g = Build(A,index,x)
        doc=g.finish(I)
    valid = copy.deepcopy(doc)
    defs = doc["program"]["definitions"]
    base = label
    if label in ("missing-W","missing-C","missing-both"):
        if label != "missing-C":
            del doc["grant"]["W"]
        if label != "missing-W":
            del doc["grant"]["C"]
        base="missing-required-grant"
    elif label == "visit-zero":
        doc["selection"][2]=0
    elif label == "unknown-occurrence":
        doc["selection"][1]="not-written"
    elif label=="structural-selection":
        doc["selection"][1]="n0"
    elif label=="unadmitted-handle":
        del doc["admissions"]["H0"]
    elif label=="built-in-choice-redeclared":
        doc["declarations"].append(["truth",2])
    elif label=="duplicate-choice-declaration":
        doc["declarations"].append(["A",2])
    elif label=="descriptor":
        doc["pool"][doc["builtin_pool"][0]][2]=3
        base="choice-descriptor-outside-program"
    elif label=="root-range":
        doc["pool"][doc["builtin_pool"][0]][3]=2
        base="root-case-number-out-of-range"
    elif label=="undeclared-choice":
        defs["d"]["sites"]["n0"][1]="unwritten"
    elif label=="case-number-out-of-range":
        defs["d"]["sites"]["n0"][2]=2
    elif label=="undeclared-analysis-choice":
        defs["d"]["sites"]["n0"][2]="unwritten"
    elif label=="duplicate-branch-number":
        defs["d"]["sites"]["n0"][3][1][0]=0
    elif label=="branch-number-out-of-range":
        defs["d"]["sites"]["n0"][3][1][0]=2
    elif label=="incomplete-case-coverage":
        doc["declarations"][0][1]=2
    elif label=="empty-rule-definition":
        defs["f"]={"parameters":["p"],"sites":{},"rules":[]}
    elif label=="rule-head-arity":
        defs["f"]["rules"][0]["patterns"].append(Var("extra"))
    elif label=="duplicate-pattern-variable":
        defs["f"]["rules"][0]["patterns"][1][1]="v"
    elif label=="undeclared-pattern-choice":
        defs["f"]["rules"][0]["patterns"][0][1]="unwritten"
    elif label=="pattern-alternative-out-of-range":
        defs["f"]["rules"][0]["patterns"][0][2]=2
    elif label.startswith("missing-"):
        doc["context"]["descriptors"]["profile"]=A
        base="missing-operation-row"
    else:
        raise ValueError(label)
    return valid,doc,base,selection_observer


def population(seed=SEED,caps=Caps(),balanced=False,call_frontier=False):
    rng = random.Random(seed)
    # Eight fully paid repeats of each stratum, then fill to 275 with predefined
    # varied-grant repeats. Shuffling changes detection order, not stratum balance.
    modes=("generous","generous","hold","commit","before-quote","W","C","WC","exact","unreached")
    tags = [(s,modes[i]) for i in range(8) for s in SHAPES]
    tags += [(SHAPES[(i*7)%len(SHAPES)],modes[(8+i//len(SHAPES))%len(modes)]) for i in range((250 if balanced else 275)-len(tags))]
    tags += [("plant:"+s,"planted") for s in PLANTS*(2 if balanced else 1)]
    rng.shuffle(tags)
    for j,(shape,mode) in enumerate(tags,1):
        if shape.startswith("plant:"):
            valid, doc, reason, only_linked = planted(shape[6:],rng,j)
            for o in OBSERVERS:
                before=evaluate(valid,o,caps,evidence=False)
                assert before["status"]=="classified", (shape,o,before)
                after=evaluate(doc,o,caps,evidence=False)
                if only_linked and o == "ordinary":
                    assert after["status"]=="classified",(shape,o,after)
                else:
                    assert after["status"]=="pre-entry" and after["report"]["cause"]==reason, (shape,o,after)
            yield {"index":j,"stratum":shape,"grant_mode":mode,"planted_expected":reason,"document":doc}
        else:
            d=make(shape,rng,j,caps)
            used_mode=frontier(d,mode,rng,j,caps,call_frontier)
            yield {"index":j,"stratum":shape,"grant_mode":used_mode,"document":d}


def capped_population(seed,count,mode,caps):
    """Generate correct/one-ground study documents at adjustable caps.
    
    A fixed finite retry band truncates the available shapes at small caps;
    the final fallback is an admitted unary input read (one written site).
    """
    if count < 1 or count > 300 or min(caps.sites,caps.depth,caps.frames,caps.pool,caps.bits) < 1 or caps.events < 2:
        raise ValueError("need 1..300 rows, positive caps and at least two dynamic reaches")
    if caps.bits > 64 or caps.sites > 512 or caps.depth > 42 or caps.frames > 24 or caps.pool > 64 or caps.events > 2048:
        raise ValueError("unsupported study envelope; do not use as a stress generator")
    rng=random.Random(seed)
    for i in range(1,count+1):
        for attempt in range(65):
            if attempt == 64:
                shape="capped-leaf-fallback"
                doc=Build(A,i,rng.randrange(1 << min(5,caps.bits))).finish(I)
                reason=None
                if mode=="one-fault":
                    del doc["admissions"]["H0"]
                    reason="unadmitted-handle"
            elif mode=="one-fault":
                label=rng.choice(PLANTS)
                shape="plant:"+label
                valid,doc,reason,_=planted(label,rng,i)
                if evaluate(valid,"linked-exact",caps,evidence=False)["status"]!="classified":
                    continue
            else:
                reason=None
                shape=rng.choice(SHAPES)
                doc=make(shape,rng,i,caps)
            out=evaluate(doc,"linked-exact",caps,evidence=False)
            if mode=="one-fault":
                if out["status"]!="pre-entry" or out["report"]["cause"]!=reason:
                    continue
            else:
                if out["status"]!="classified":
                    continue
            yield {"index":i,"stratum":shape,"grant_mode":"capped-custom","planted_expected":reason,"document":doc}
            break
        else:
            raise ValueError("no qualifying generator fallback at these caps")


PROFILES = (A, B, B8)
R1_SEEDS = (19320261221, 19320261222, 19320261223)


def _profile_of(doc):
    return doc["context"]["descriptors"]["profile"]


def _set_e3_profile(doc, profile):
    assert profile in (A, B) and _profile_of(doc) in (A, B)
    doc["context"]["descriptors"]["profile"] = profile


def _ready_cut(doc, op, caps, *, c_cut=False):
    """Cut only at the specified paid quote (not at a convenience sentinel)."""
    ans = evaluate(doc, "linked-exact", caps, evidence=False)
    if ans["status"] != "classified":
        return False
    hits = [r for r in ans["events"] if r.get("row") == op and r.get("phase") == "Commit"]
    if not hits:
        return False
    row = hits[0]
    debit = row["debit"][1 if c_cut else 0]
    if debit <= 0:
        return False
    key = "C" if c_cut else "W"
    doc["grant"][key] -= row["available_before"][1 if c_cut else 0] - debit + 1
    doc["selection"] = list(row["site"])
    return True


def _rare_all(caps):
    """Fixed controls, separate from random seed denominators.

    Intentional one-/multiple-ground refusals and bounded B14 tool terminals
    are kept with their declared profile. No actual image is invoked.
    """
    rng = random.Random(19350001)
    index = 20000

    def add(label, doc):
        nonlocal index
        index += 1
        tag = f"r1-fixed-{index}"
        doc["batch"] = "synthetic-0193-fixed"
        doc["start"] = tag
        doc["context"]["admission_map"] = "synthetic-map-" + tag
        doc["context"]["program"] = "synthetic-program-" + tag
        if "fixture_key" in doc:
            doc["fixture_key"] = "synthetic-0193-fixed/" + tag
        return {"index":index,"stratum":"rare:"+label,"document":doc}

    for e3 in (A, B):
        for arity,j in ((3,1),(3,2),(3,3),(3,4),(0,0),(2,8)):
            # Unequal positions make the last-slot test compare paid values, not
            # two renderings of a shared name. Arity 0 and width-skip are separate.
            inputs = [L(k+2) for k in range(arity)]
            g = Build(e3,index,1)
            doc = g.finish(("get",T(*inputs),L(j)))
            doc["selection"] = ["d","n0",1]
            yield add(f"{e3}:get-{arity}-{j}",doc)
        for shape in ("let","add","add-wrong","sub","sub-wrong","compare-equal-width",
                      "compare-diff-width","compare-wrong","get-wrong",
                      "length-good","length-wrong","case-nested","call-nested","call-order"):
            doc = make(shape,rng,index,caps)
            _set_e3_profile(doc,e3)
            frontier(doc,"generous",rng,index,caps)
            yield add(f"{e3}:{shape}:paid",doc)
        for phase in ("before-quote","hold","commit","unreached"):
            doc = Build(e3,index,1).finish(I)
            frontier(doc,phase,rng,index,caps)
            yield add(f"{e3}:marker:{phase}",doc)
        for label in dict.fromkeys(PLANTS):
            _,doc,ground,_ = planted(label,rng,index)
            if label.startswith(("missing-analysis-","missing-rule-")) and e3 != A:
                continue
            if e3 == A and _profile_of(doc) == B and label not in (
                    "structural-selection", "missing-W", "missing-C", "missing-both",
            ):
                # a3a adds a missing-row ground; do not pass an altered
                # multi-ground outcome as the same singleton witness.
                continue
            _set_e3_profile(doc,e3)
            out = evaluate(doc,"linked-exact",caps,evidence=False)
            if out["status"] == "pre-entry" and out["report"]["cause"] == ground:
                yield add(f"{e3}:admission:{label}",doc)

    for shape in ("call-bare","analysis-mapped","analysis-else","analysis-outside",
                  "match-reorder","match-empty","match-group","unmatched","tail"):
        doc=make(shape,rng,index,caps)
        frontier(doc,"generous",rng,index,caps)
        yield add(f"{B}:{shape}:paid",doc)
    doc=make("unmatched",rng,index,caps)
    assert _ready_cut(doc,"call.ordinary",caps)
    yield add(f"{B}:matcher-unreached",doc)
    # Separate B14's zero-ground tool path and through-call near control.
    direct = lambda: Ax(K("A",0,I),"A",[Av(0,lambda s,i:L(2))],L(3))
    for location in ("direct","through-let","through-call"):
        g=Build(B,index,1)
        if location=="through-call":
            g.definition("f",("p",),direct())
            target=F("f",I)
        elif location=="through-let":
            target=Ltr(L(0),lambda s:direct())
        else:
            target=direct()
        doc=g.finish(Op("add",target,L(1)))
        doc["grant"]["W"]=0 if location!="through-call" else 4096
        yield add(f"{B}:B14:{location}",doc)

    for op in ("divmod","compare"):
        for side in ("left","right"):
            # A real zero on the other side tests priority of kind dispatch.
            g=Build(B8,index,0)
            shape=Op(op,P(g.reserved[0]),I) if side=="left" else Op(op,I,P(g.reserved[1]))
            doc=g.finish(shape)
            doc["selection"]=["d","n0",1]
            yield add(f"{B8}:{op}:wrong-kind-{side}:paid",doc)
            short=copy.deepcopy(doc)
            assert _ready_cut(short,op+".wrong-kind",caps)
            yield add(f"{B8}:{op}:wrong-kind-{side}:cut",short)
    for shape in ("b8-short","b8-unit","b8-funded","b8-zero","b8-compare"):
        doc=make(shape,rng,index,caps)
        yield add(f"{B8}:{shape}:paid",doc)

    # The fixed-deck amendment appends only; no seeded panels are changed.
    for profile in (A,B):
        for axis in ("W","C"):
            doc=Build(profile,index,1).finish(T(I))
            assert _ready_cut(doc,"tuple.form",caps,c_cut=axis=="C")
            yield add(f"{profile}:tuple-1-{axis}-short",doc)
    g=Build(A,index,1)
    g.definition("f",("p",),F("f",I))
    doc=g.finish(F("f",I))
    doc["grant"]["W"]=6
    yield add(f"{A}:plain-self-tail-with-work-cut",doc)
    doc=Build(B8,index,1).finish(Op("compare",I,L(3)))
    yield add(f"{B8}:compare-unequal-width-paid",doc)
    for axis in ("W","C"):
        short=copy.deepcopy(doc)
        assert _ready_cut(short,"compare.different-width",caps,c_cut=axis=="C")
        yield add(f"{B8}:compare-unequal-width-{axis}-short",short)
    for phase in ("hold","commit"):
        doc=Build(B8,index,1).finish(I)
        frontier(doc,phase,rng,index,caps)
        yield add(f"{B8}:local-marker-{phase}",doc)


def rare_controls(profile=None,caps=Caps()):
    if profile is not None and profile not in PROFILES:
        raise ValueError("profile must be a3a-pair, a3b-pair, or b8-pair")
    yield from (r for r in _rare_all(caps) if profile is None or _profile_of(r["document"]) == profile)


def runner_deck(seed, count, profile=None, caps=Caps()):
    """Lazy bounded test deck; count is exact, fixed rare controls are separate."""
    if type(count) is not int or not 1 <= count <= 10000:
        raise ValueError("need 1..10000 observations in one deck")
    if profile is not None and profile not in PROFILES:
        raise ValueError("unknown paper profile")
    capvals=(caps.sites,caps.depth,caps.frames,caps.pool,caps.bits,caps.events)
    if any(type(x) is not int for x in capvals) or not all(1 <= x <= b for x,b in
            zip(capvals,(512,42,24,64,64,2048),strict=True)) or caps.events < 2:
        raise ValueError("unsupported finite caps")
    rng=random.Random(seed)
    for i in range(1,count+1):
        selected = rng.choice(PROFILES) if profile is None else profile
        candidates = tuple(s for s in SHAPES if s.startswith("b8-") == (selected == B8))
        for n in range(33):
            if n == 32:
                shape = "bounded-leaf-fallback"
                doc = Build(selected,i,rng.randrange(1 << min(5,caps.bits))).finish(I)
            else:
                shape = rng.choice(candidates)
                doc = make(shape,rng,i,caps)
                if selected != B8:
                    _set_e3_profile(doc,selected)
            ans=evaluate(doc,"linked-exact",caps,evidence=False)
            if ans["status"] != "classified":
                continue
            mode = frontier(doc,rng.choice(("generous","W","C","WC","exact","hold",
                                            "commit","before-quote","unreached")),rng,i,caps)
            # Fallback/shape acceptance always validates with the same model bounds.
            if all(evaluate(doc,o,caps,evidence=False)["status"] == "classified" for o in OBSERVERS):
                yield {"index":i,"stratum":shape,"grant_mode":mode,"document":doc}
                break
        else:
            raise ValueError("no admitted program can be generated in this profile/cap envelope")
