"""Independent static candidate-document and finite evidence audit; imports neither model nor program."""
import json
from pathlib import Path
from collections import Counter
D=Path(__file__).parent
def require(x,msg):
    if not x:raise AssertionError(msg)

def static(doc):
    defs=doc["program"]["definitions"];pool=doc["pool"];counts=dict(doc["declarations"],option=2,order=3,truth=2)
    bound={}
    def value(label,seen=None):
        seen=set() if seen is None else seen
        require(label in pool and label not in seen,"cycle/ref")
        if label in bound:return bound[label]
        r=pool[label]
        if type(r)is int:
            require(r>=0,"nat");u=("N",r)
        elif r[0]=="tuple":u=("T",tuple(value(x,seen|{label})for x in r[1]))
        else:
            require(r[0]=="case" and r[1]in counts and r[2]==counts[r[1]] and 0<=r[3]<r[2],"case");u=("C",r[1],r[3],value(r[4],seen|{label}))
        bound[label]=u;return u
    for a in pool:value(a)
    require(len(set(bound.values()))==len(pool),"unique content")
    require(len(doc["offered"])==1 and doc["offered"][0]in doc["admissions"],"offer")
    require(all(a in pool for a in doc["builtin_pool"]),"builtin")
    callsites=0;sitesall=0;plain=0;ruled=0;maxsites=0
    for name,f in defs.items():
        sites=f["sites"];seen=set();params=f["parameters"];require(params and len(set(params))==len(params),"params")
        maxsites=max(maxsites,len(sites))
        def visit(s,env):
            nonlocal callsites
            require(s in sites and s not in seen,"tree");seen.add(s);r=sites[s];t=r[0]
            if t=="local":require(r[1]in env,"scope")
            elif t=="literal":require(r[1]in pool,"literal")
            elif t=="let":visit(r[1],env);visit(r[2],env|{name+"."+s})
            elif t=="call":
                callsites+=1
                require(r[1]in defs and len(r[2])==len(defs[r[1]]["parameters"]),"call arity")
                for a in r[2]:
                    require(sites[a][0]in {"local","literal","prim","get","length","call","tuple","case"},"direct paid producer")
                    visit(a,env)
            elif t=="case":
                require(r[1]in counts and 0<=r[2]<counts[r[1]],"tag");visit(r[3],env)
            elif t=="case_of":
                ordinals=[x[0]for x in r[3]]
                require(r[2]in counts and len(set(ordinals))==len(ordinals) and set(ordinals)==set(range(counts[r[2]])) and r[4]is None,"case coverage")
                visit(r[1],env)
                for j,(_,body)in enumerate(r[3]):visit(body,env|{name+"."+s+".b"+str(j)})
            elif t=="tuple":
                for a in r[1]:visit(a,env)
            else:
                if t=="prim":require(r[1]in {"add","sub","compare"} and len(r[2])==2,"prim");cs=r[2]
                elif t=="get":cs=r[1:]
                else:require(t=="length","form");cs=[r[1]]
                for a in cs:
                    x=a
                    while sites[x][0]=="let":x=sites[x][2]
                    require(sites[x][0]!="case_of","B14")
                    visit(a,env)
        if "root"in f:
            plain+=1;visit(f["root"],{name+"."+x for x in params})
        else:
            ruled+=1;require(f["rules"][-1]["patterns"][0][0]=="var","fallback")
            for j,q in enumerate(f["rules"]):
                env=set()
                def pat(p):
                    if p[0]=="var":env.add(name+".r"+str(j)+"."+p[1])
                    else:
                        require(p[0]=="con" and p[1]in counts and 0<=p[2]<counts[p[1]] and len(p[3])<=1,"pattern")
                        for c in p[3]:pat(c)
                require(len(q["patterns"])==len(params),"head arity")
                for p in q["patterns"]:pat(p)
                visit(q["body"],env)
        require(seen==set(sites),"disconnected")
        sitesall+=len(seen)
    return len(pool),sitesall,callsites,plain,ruled,maxsites

def oracle(inp):
    if not isinstance(inp,list)or len(inp)!=3:return False
    T=inp[0]
    if not isinstance(T,list)or not T:return False
    n=len(T)
    if any(not isinstance(r,list)or len(r)!=n or any(type(x)is not int or not 0<=x<n for x in r)for r in T):return False
    ids=set(range(n))
    # Independent equivalent finite group check: Latin rows and columns plus associativity.
    # An associative finite quasigroup has identity and inverses; directly check them too.
    if any(set(r)!=ids for r in T) or any({r[i]for r in T}!=ids for i in range(n)):return False
    if any(T[T[i][j]][k]!=T[i][T[j][k]]for i in range(n)for j in range(n)for k in range(n)):return False
    es=[e for e in range(n)if all(T[e][i]==T[i][e]==i for i in range(n))]
    return len(es)==1 and all(any(T[i][j]==T[j][i]==es[0]for j in range(n))for i in range(n))

def main():
    for f in sorted(D.glob("START-S3*.json")):
        b=f.read_bytes();require(b.endswith(b"\n")and b.count(b"\n")==1,"framing")
        doc=json.loads(b); print(f.name,static(doc))
    totals=Counter();rows=[]
    for f in sorted(D.glob("RUNS-*.jsonl")):
        rows.extend(json.loads(x)for x in f.read_text().splitlines())
    for row in rows:
        want=oracle(row["input"])
        for arm,r in row["runs"].items():
            require(r["group"]==want,"oracle")
            p=r["metrics"];rr=p["rows"]
            require(sum(e["count"]for e in rr.values())==p["paid"],"row count")
            require(sum(e["price"][0]for e in rr.values())==p["W"] and sum(e["price"][1]for e in rr.values())==p["C"],"row totals")
            totals[arm]+=1
        if row["label"].startswith("group:"):
            n=len(row["input"][0]);g=len(row["input"][1]);require(want,"group rep")
            require(row["runs"]["hint"]["metrics"]["triples"]==n*n*g,"hint count")
            require(row["runs"]["full"]["metrics"]["triples"]==n**3,"full count")
    print("PASS independent Latin/full-triples oracle",len(rows),dict(totals),"and exact row sum audit")
if __name__=="__main__":main()
