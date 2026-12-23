"""Independent packet check: no import of experiment or its producer/model."""
from pathlib import Path
from collections import Counter, defaultdict
import json

P=Path(__file__).resolve().parent
def read(name): return json.loads((P/name).read_text(encoding="utf-8"))
def lines(name):
    return [json.loads(line) for line in (P/name).read_text(encoding="utf-8").splitlines()]
def natural(x): return type(x) is int and x>=0
def width(x): return max(1,x.bit_length())

def check_schema(doc):
    assert set(doc)=={"batch","start","context","pool","admissions","offered","grant","declarations","program","selection","builtin_pool"}
    assert doc["declarations"]==[["signed",2],["certificate",2]]
    counts={"option":2,"order":3,"truth":2,"signed":2,"certificate":2}
    pool=doc["pool"]; cached={}
    def resolve(label,active=()):
        assert label not in active
        if label in cached: return cached[label]
        x=pool[label]
        if natural(x): val=("natural",x)
        elif x[0]=="tuple":
            assert len(x)==2
            val=("tuple",tuple(resolve(k,active+(label,)) for k in x[1]))
        else:
            assert x[0]=="case" and len(x)==5
            _,name,count,tag,label2=x
            assert counts[name]==count and natural(tag) and tag<count
            val=("case",name,tag,resolve(label2,active+(label,)))
        cached[label]=val;return val
    for k in pool: resolve(k)
    assert len(set(cached.values()))==len(pool)
    h,=doc["offered"]; assert doc["admissions"][h] in pool
    assert resolve(doc["builtin_pool"][0])==("tuple",())
    assert resolve(doc["builtin_pool"][1])==("case","option",0,("tuple",()))
    prog=doc["program"]; defs=prog["definitions"]
    assert doc["selection"]==[prog["entry"],"entry",1]
    assert len(defs[prog["entry"]]["parameters"])==1
    reached=0; arg_positions=0
    for d,df in defs.items():
        params=df["parameters"]; sites=df["sites"]
        assert len(set(params))==len(params) and set(params).isdisjoint(sites)
        assert all(x and "." not in x and x!="entry" for x in [d,*params,*sites])
        visited=set()
        def visit(site,scope):
            nonlocal arg_positions
            assert site not in visited
            visited.add(site)
            op,*a=sites[site]
            if op=="local": assert len(a)==1 and a[0] in scope
            elif op=="literal": assert len(a)==1 and a[0] in pool
            elif op=="let":
                assert len(a)==2
                visit(a[0],scope); visit(a[1],scope|{f"{d}.{site}"})
            elif op=="case_of":
                assert len(a)==4 and a[1] in counts and a[3] is None
                visit(a[0],scope)
                assert [b[0] for b in a[2]]==list(range(counts[a[1]]))
                for i,(_,child) in enumerate(a[2]):visit(child,scope|{f"{d}.{site}.b{i}"})
            else:
                if op=="prim":
                    assert a[0] in ("add","sub","compare") and len(a[1])==2
                    children=a[1]
                elif op=="call":
                    assert a[0] in defs and len(a[1])==len(defs[a[0]]["parameters"])>0
                    children=a[1]
                    assert all(sites[c][0] not in ("let","case_of") for c in children)
                    arg_positions+=len(children)
                elif op=="tuple": children=a[0]
                elif op=="get":
                    assert len(a)==2
                    children=a
                elif op=="length":
                    assert len(a)==1
                    children=a
                elif op=="case":
                    assert a[0] in counts and natural(a[1]) and a[1]<counts[a[0]]
                    children=[a[2]]
                else: raise AssertionError(op)
                for child in children: visit(child, scope)
        visit(df["root"],{f"{d}.{x}" for x in params})
        assert visited==set(sites)
        reached+=len(visited)
    return reached,arg_positions,len(pool)

def check_trace(doc,ts):
    w,c=doc["grant"]["W"],doc["grant"]["C"]
    visits=defaultdict(int)
    for i,row in enumerate(ts,1):
        assert row["ordinal"]==i
        key=row["definition"],row["site"]
        visits[key]+=1;assert row["visit"]==visits[key]
        dw,dc=row["debit"]; assert dw>0 and dc>=0
        w-=dw;c-=dc
        assert [w,c]==row["available"] and min(w,c)>=0
        event=row["row"];res=row["result_model"]
        if event in ("top.entry","call.ordinary","local.read","literal.read"): assert [dw,dc]==[1,0]
        if event in ("add.natural","sub.natural","length.tuple"):
            assert natural(res) and dc==width(res)
        if event in ("case.form","compare.same-width","compare.different-width"): assert dc==2
        if event=="tuple.form": assert dc==len(res)+1
        if event.startswith("get."): assert dc==0
    assert (w,c)==(0,0)

docs=[read("START-SOLUTION.json"),read("START-CONTRADICTION.json")]
print("Candidate syntax, scope, pool, literal and call positions:",[check_schema(d) for d in docs])
for doc,name in zip(docs,("TRACE-SOLUTION.jsonl","TRACE-CONTRADICTION.jsonl")):
    rows=lines(name);check_trace(doc,rows)
    assert rows[-1]["result_model"]==["truth",1,[]]
    print(name,len(rows),"account and construction checks pass")
future=read("FUTURE-PROGRAM.json")["program"]["definitions"]
earlier=docs[0]["program"]["definitions"]
assert set(future)==set(earlier)-{"mulLoop"}
assert all(d==earlier[k] for k,d in future.items() if k!="mul")
assert future["mul"]["sites"]["s000"]==["prim","mul",["s001","s002"]]
print("Future program differs only by Mul body and removal of dead mulLoop.")

systems=[o for p in sorted(P.glob("SYSTEMS-*.jsonl")) for o in lines(p.name)]
assert [r["id"] for r in systems]==list(range(606))
labels=Counter()
sums=[0,0,0,0]
for r in systems:
    A,b,n=r["A"],r["b"],r["n"];m=len(A)
    assert len(b)==m and all(len(row)==n for row in A)
    cert=r["certificate"]
    if cert[0]=="solution":
        _,d,x,rank=cert
        assert d>0 and len(x)==n and r["kind"]=="consistent"
        # Integer residual equation, not producer elimination.
        assert [sum(a*z for a,z in zip(row,x)) for row in A]==[d*t for t in b]
    else:
        _,y,rank=cert
        assert len(y)==m and r["kind"]=="inconsistent"
        assert [sum(y[i]*A[i][j] for i in range(m)) for j in range(n)]==[0]*n
        assert sum(a*z for a,z in zip(y,b))!=0
    assert r["oracle"] and r["model"] and r["future_model"]
    assert all(a<=b for a,b in zip(r["price"],r["bound"]))
    assert all(a<=b for a,b in zip(r["future_price"],r["future_bound"]))
    labels[r["kind"]]+=1
    sums=[a+b for a,b in zip(sums,r["price"]+r["future_price"])]
assert labels=={"consistent":304,"inconsistent":302}
summary=read("COUNTS.json")
assert sums==[summary[k] for k in ("system_work","system_construction","future_system_work","future_system_construction")]
print("Independent residual equations:",dict(labels),"both price sums:",sums)

# Independently decode the reported ordinary false certificates.
def reject_oracle(obj):
    try:
        m,n,A,b,tag=obj
        assert natural(m) and natural(n) and len(A)==m and len(b)==m
        def z(x):
            name,t,a=x
            assert name=="signed" and t in (0,1) and natural(a) and (t==0 or a>0)
            return -a if t else a
        assert all(len(row)==n for row in A)
        nums=[[z(x) for x in row] for row in A]; rhs=[z(x) for x in b]
        name,t,payload=tag;assert name=="certificate"
        if t==0:
            d,xx=payload;assert natural(d) and d>0 and len(xx)==n
            x=[z(t0) for t0 in xx]
            return any(sum(a*v for a,v in zip(row,x))!=d*r for row,r in zip(nums,rhs))
        assert t==1 and len(payload)==m
        y=[z(x) for x in payload]
        return any(sum(y[i]*nums[i][j] for i in range(m))!=0 for j in range(n)) or sum(a*v for a,v in zip(y,rhs))==0
    except (AssertionError,TypeError,ValueError): return True
for name,count in (("FALSE.jsonl",50),("SHAPES.jsonl",14)):
    rows=lines(name);assert len(rows)==count
    assert all(reject_oracle(r["input"]) and r["model_return"]!=["truth",1,[]] and
               r["future_return"]!=["truth",1,[]] for r in rows)
    print(name,count,"negative checks pass")
print("This check is packet mathematics and syntactic structure, not installed admission, runtime or wire.")
