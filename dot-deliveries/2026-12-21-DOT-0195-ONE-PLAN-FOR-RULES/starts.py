"""0195 precommitted corpus constructors (paper B14/E3 offers only)."""
from random import Random

SEED = 6195
CASES = 2400
CHOICES = {"a": 2, "b": 2, "option": 2}
N = lambda n: ("natural", n)
T = lambda *p: ("tuple", tuple(p))
C = lambda d, j, p: ("case",d,CHOICES[d],j,p)
V = lambda x: ["var", x]
P = lambda c,j,*sub: ["con",c,j,list(sub)]
E = T()
B = (("a",0),("a",1),("b",0),("b",1),("option",0),("option",1))

class Catalogue:
    def __init__(self):
        self.pool = {}
        self.keys = {}
    def add(self, v):
        if v not in self.keys:
            if v[0]=="natural":
                raw=v[1]
            elif v[0]=="tuple":
                raw=["tuple",[self.add(x) for x in v[1]]]
            elif v[0]=="case":
                raw=["case",v[1],v[2],v[3],self.add(v[4])]
            else:
                raise AssertionError(v)
            key="v"+str(len(self.keys))
            self.keys[v]=key
            self.pool[key]=raw
        return self.keys[v]

def offer(name, heads, values, *, work=None, select=None, hook=None,
          recursive=False, extra_bind=False):
    k=len(values)
    cat=Catalogue()
    labs=[cat.add(v) for v in values]
    nodes={"root":["let","go","out"],"go":["call","f",["u"+str(i) for i in range(k)]],
           "out":["local","d.root"],"u0":["local","d.p"]}
    nodes.update({"u"+str(i):["literal",labs[i]] for i in range(1,k)})
    f, hh = {}, []
    def gather(p):
        if p[0]=="var":
            yield p[1]
        for child in p[3] if p[0]=="con" else []:
            yield from gather(child)
    for r, s in enumerate(heads):
        ns="b"+str(r)
        variables=[x for p in s for x in gather(p)]
        if recursive and r==0:
            f[ns]=["call","f",["x"]]
            f["x"]=["local","f.r0.x"]
        elif extra_bind and variables:
            f[ns]=["local",f"f.r{r}.{variables[-1]}"]
        elif not extra_bind and variables and r%2:
            f[ns]=["local",f"f.r{r}.{variables[0]}"]
        else:
            f[ns]=["literal",cat.add(N(100+r))]
        hh.append({"patterns":s,"body":ns})
    descriptor={"canonical":"K0","hash":"H0","profile":"a3b-pair"}
    return {"batch":"0195", "start":name, "context":{
                "admission":"A0","admission_map":"A0","build":"paper",
                "descriptors":descriptor, "export":"b","program":name, "scope":"serial-root",
                "schedule":hook or "no-external-interruption"},
            "pool":cat.pool,"admissions":{"h":labs[0]},"offered":["h"],
            "grant":{"W":k+4 if work is None else work,"C":0},"declarations":[["a",2],["b",2]],
            "program":{"entry":"d","definitions":{"d":{"parameters":["p"],"sites":nodes,"root":"root"},
                         "f":{"parameters":["p"+str(i) for i in range(k)],"sites":f,"rules":hh}}},
            "selection":select or ["d","go",1],"builtin_pool":[]}

def fixed():
    """Ten source-shaped regression candidates, in independent review order."""
    h={"selection":["d","go",1],"after":"commit","cause":"card-0195-scheduled"}
    two=C("a",0,E)
    triples=C("a",1,C("a",1,N(31)))
    return [
        ("chosen-first-complete", "Install first complete match; no later successful head may overwrite it.",
         offer("S01-first-complete",[[V("x")],[V("y")]], [N(8)])),
        ("rollback-parameter-witness", "Rejected head binds position 1 before position 2 fails; no leaked binder or late read.",
         offer("S02-first-failure",[[V("x"),P("a",0),P("b",0)],
                                    [V("y"),V("x"),V("z")]], [N(2),N(5),C("b",0,E)],extra_bind=True)),
        ("full-resolved-tag", "Same ordinal and case kind, different declaration; failing tag must not read its payload.",
         offer("S03-full-tag",[[P("b",0)],[P("a",0)]], [two])),
        ("empty-payload-required", "An exact tag match does not make a nullary head match a nonempty held value.",
         offer("S04-nullary",[[P("a",0)],[P("a",0,V("x"))]], [C("a",0,N(4))])),
        ("depth-first-before-next-position", "At depth 1 nested constructor fails before trying any later parameter.",
         offer("S05-nested-order",[[P("a",1,P("b",1,V("x"))),P("b",0)],
                                    [P("a",1,V("y")),V("u")]], [C("a",1,N(4)), C("b",0,E)])),
        ("logical-versus-physical-tag-reuse", "Both written heads read one same-position case tag; don't counterfeit the second physical read.",
         offer("S06-tag-reuse",[[P("a",1)],[P("a",0)]], [two])),
        ("ready-unfunded-not-inspected", "WorkCheck refusal is an unreached matcher, not a successful or failed inspection.",
         offer("S07-unfunded",[[P("b",0)]], [two],work=2)),
        ("commit-stop-not-unreached-line", "Scheduled Commit retains call payment, but produces no matcher line and does not transfer.",
         offer("S08-stopped-commit",[[P("b",0)]],[two],hook=h)),
        ("payload-preserves-all-positions", "Paid no-match carries both ordered equal arguments, not one unique value.",
         offer("S09-duplicate-payload",[[P("b",0),V("x")]], [two,two])),
        ("fresh-activation-cache", "A recursive paid call returns to the same site with a new subject; never re-use old activation cache.",
         offer("S10-recursion",[[P("a",1,V("x"))],[V("y")]], [triples],
               work=11,recursive=True,select=["f","b0",2])),
    ]

def population():
    rng=Random(SEED)

    def value(depth):
        mode=rng.randrange(5 if depth else 3)
        if mode<=1:
            return N(rng.randrange(1,40))
        if mode==2:
            return E if rng.randrange(2) else T(N(rng.randrange(4)))
        c,j=rng.choice(B)
        return C(c,j,value(depth-1))

    def pattern(depth, label):
        if not depth or rng.randrange(3)==0:
            return V(label)
        c,j=rng.choice(B)
        return P(c,j) if rng.randrange(3)==0 else P(c,j,pattern(depth-1,label))

    def good(v, depth, label):
        if not depth or v[0]!="case" or rng.randrange(4)==0:
            return V(label)
        return P(v[1],v[3]) if v[4]==E and rng.randrange(2)==0 else P(v[1],v[3],good(v[4],depth-1,label))

    def perturb(node):
        if node[0]=="var":
            return P("a",0)
        return P(node[1],(node[2]+1)%2,*node[3])

    for n in range(CASES):
        k,r = rng.randint(1,3),rng.randint(1,6)
        values=[value(4) for _ in range(k)]
        if n%5==4 and k>1:
            values[-1]=values[0]
        a=[]
        for j in range(r):
            if n%5 in (0,4):
                row=[pattern(4,"x"+str(i)) for i in range(k)]
            else:
                row=[good(v,4,"x"+str(i)) for i,v in enumerate(values)]
                if n%5==1 and j+1<r:
                    i=rng.randrange(k); row[i]=perturb(row[i])
                elif n%5==2 and j%2==0:
                    i=k-1; row[i]=perturb(row[i])
                elif n%5==3 and j==0:
                    # Deliberately correlated tag reuse after a late failure.
                    i=k-1; row[i]=perturb(row[i])
            a.append(row)
        sel=["d",rng.choice(("go","out","entry")),1+rng.randrange(3)//2]
        # All seeded starts pay the opening call and reach the matcher.
        w=k+3 if n%13==0 else k+4
        yield offer(f"R{n+1:04d}",a,values,work=w,select=sel)
