import itertools,json,random,sys
from pathlib import Path
from program import *
from model import Model,Capped

ROOT=Path(__file__).parent
def tab(items,mul):
    el=list(items);idx={x:i for i,x in enumerate(el)}
    return tuple(tuple(idx[mul(a,b)] for b in el) for a in el)
def cyclic(n):return tab(range(n),lambda x,y:(x+y)%n)
def product(*ns):
    return tab(itertools.product(*(range(n) for n in ns)),lambda x,y:tuple((a+b)%n for a,b,n in zip(x,y,ns)))
def s3():
    return tab(itertools.permutations(range(3)),lambda x,y:tuple(x[y[i]] for i in range(3)))
def d8():
    return tab(itertools.product(range(2),range(4)),lambda x,y:((x[0]+y[0])%2,(x[1]+(-1)**x[0]*y[1])%4))
def q8():
    return tab(itertools.product(range(2),range(4)),lambda x,y:((x[0]+y[0])%2,(x[1]+(-1)**x[0]*y[1]+2*x[0]*y[0])%4))
def groups():
    return [(f"C{n}",cyclic(n)) for n in range(1,9)]+[("V4",product(2,2)),("S3",s3()),("C4xC2",product(4,2)),("C2^3",product(2,2,2)),("D8",d8()),("Q8",q8())]
# Independent hint producer: breadth-first shortest words; greedy least unknown generator.
def bfs(T,e,G):
    out={e:()};todo=[e]
    for x in todo:
        for j,a in enumerate(G):
            y=T[x][a]
            if y not in out:out[y]=out[x]+(j,);todo.append(y)
    return out
def hints(T):
    n=len(T)
    e=next((x for x in range(n) if all(T[x][i]==T[i][x]==i for i in range(n))),None)
    if e is None:return (),()
    G=()
    while True:
        M=bfs(T,e,G)
        if len(M)==n:return G,tuple(M[i] for i in range(n))
        G+= (next(i for i in range(n) if i not in M),)
def mutate(T,i,j,k):
    rows=[list(r) for r in T]; rows[i][j]=k
    return tuple(map(tuple,rows))
def relabel(T,perm):
    n=len(T);inv={x:i for i,x in enumerate(perm)}
    return tuple(tuple(inv[T[perm[i]][perm[j]]] for j in range(n)) for i in range(n))

def plain(inp):
    """Textbook check without shortcut, implemented independently of AST execution."""
    if not isinstance(inp,tuple) or len(inp)!=3:return False
    T=inp[0]
    if not isinstance(T,tuple) or not T:return False
    n=len(T)
    if not all(isinstance(r,tuple) and len(r)==n and all(type(x)is int and 0<=x<n for x in r) for r in T):return False
    for a in range(n):
        for b in range(n):
            for c in range(n):
                if T[T[a][b]][c]!=T[a][T[b][c]]:return False
    for e in range(n):
        if all(T[e][a]==T[a][e]==a for a in range(n)):
            return all(any(T[a][b]==T[b][a]==e for b in range(n)) for a in range(n))
    return False
def unlist(xs):
    vals=[]
    while xs!=Case("list",0,()):
        assert isinstance(xs,Case) and xs.name=="list" and xs.tag==1 and len(xs.payload)==2
        x,xs=xs.payload;vals.append(x)
    return vals
def length(x):return len(x) if isinstance(x,tuple) else N
def witness(inp,w):
    assert isinstance(w,Case) and w.name=="answer"
    tag=w.tag;p=w.payload
    if tag==1:
        code=p[0]
        if code==0:assert p[1]==length(inp) and length(inp)!=3
        else:
            T=inp[0]
            if code==1:assert p[1]==length(T) and (not isinstance(T,tuple) or len(T)==0)
            elif code==2:assert p[2]==length(T[p[1]]) and p[2]!=len(T)
            else:
                assert code==3 and p[3]==T[p[1]][p[2]] and (type(p[3])is not int or p[3]>=len(T))
        return False
    T=inp[0];n=len(T)
    if tag==0:
        e,xs=p;rhs=list(reversed(unlist(xs)))
        assert len(rhs)==n and all(T[e][i]==T[i][e]==i and T[i][rhs[i]]==T[rhs[i]][i]==e for i in range(n))
        assert plain(inp);return True
    if tag==2:
        bad=unlist(p[0]);assert sorted(e for e,x,side in bad)==list(range(n))
        assert all((T[e][x] if side==0 else T[x][e])!=x for e,x,side in bad)
    elif tag==3:
        x=p[0]; e=next(e for e in range(n) if all(T[e][i]==T[i][e]==i for i in range(n)))
        assert all(T[x][y]!=e or T[y][x]!=e for y in range(n))
    else:
        assert tag==4
        i,m,h,L,R=p;assert L==T[T[i][m]][h] and R==T[i][T[m][h]] and L!=R
    assert not plain(inp);return False
def jsonvalue(x):
    if isinstance(x,Case):return [x.name,x.tag,jsonvalue(x.payload)]
    if isinstance(x,tuple):return [jsonvalue(z) for z in x]
    return x
def cases():
    group_list=groups();r=random.Random(274)
    for name,T in group_list:
        G,P=hints(T);yield "group:"+name,(T,G,P)
    for j in range(100):
        n=r.randrange(1,9);T=tuple(tuple(r.randrange(n) for _ in range(n)) for _ in range(n))
        G,P=hints(T);yield f"random:{j:03}",(T,G,P)
    eligible=[(a,T)for a,T in group_list if len(T)>=2]
    for j in range(20):
        label,T=eligible[j%len(eligible)];n=len(T);perm=list(range(n));r.shuffle(perm)
        T=relabel(T,perm);G,P=hints(T);i,k=r.randrange(n),r.randrange(n)
        v=(T[i][k]+1+r.randrange(n-1))%n
        yield f"changed:{j:02}:{label}",(mutate(T,i,k,v),G,P)
    S=s3();G,W=hints(S)
    yield "control:empty",((),(),())
    yield "control:ragged",(((0,1),(1,)),(),())
    yield "control:range",(((0,1),(1,2)),(),())
    yield "control:table-kind",(5,(),())
    yield "control:cell-kind",(((0,()),(1,0)),(),())
    yield "control:row-kind",(((0,1),1),(),())
    yield "control:outer-kind",2
    Q=list(W);Q[0]=(len(G),)
    yield "control:bad-word",(S,G,tuple(Q))
    yield "control:bad-generator-kind",(cyclic(4),2,())
def main():
    results=[];examples={};capped=0
    for label,inp in cases():
        baseinp=(inp[0],(),()) if isinstance(inp,tuple) and len(inp)==3 else inp
        vals={}
        for arm,offer in (("hint",inp),("full",baseinp)):
            doc=document(offer,label+":"+arm);m=Model(doc)
            try:
                result=m.run();accepted=witness(offer,result)
            except Capped:
                capped+=1;vals[arm]={"status":"CAPPED","metrics":m.metrics()};continue
            assert accepted==plain(inp)
            vals[arm]={"status":"return","group":accepted,"answer":jsonvalue(result),"metrics":m.metrics()}
            if arm=="hint" and label in ("group:S3","changed:00:"+label.rsplit(":",1)[-1]):pass
            if arm=="hint" and label=="group:S3" or arm=="hint" and label.startswith("changed:00:"):
                doc["grant"]={"W":m.W,"C":m.C}
                # Explicit good and bad S3 files made below, this is retained for normal runs.
        results.append({"label":label,"input":jsonvalue(inp),"runs":vals})
    assert len(results)==143 and capped==0
    for label,mut in (("S3",False),("S3-ONE-ENTRY",True)):
        T=s3();G,P=hints(T)
        if mut:T=mutate(T,1,1,(T[1][1]+1)%len(T))
        inp=(T,G,P);doc=document(inp,label);m=Model(doc);r=m.run();witness(inp,r)
        assert plain(inp)==(not mut)
        doc["grant"]={"W":m.W,"C":m.C}
        (ROOT/("START-"+label+".json")).write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n")
        examples[label]={"answer":jsonvalue(r),"metrics":m.metrics(),"selected":{"debit":[1,0],"available":[m.W-1,m.C]}}
    # 4 predictable chunks avoid oversized single file; rows have exact source-staged input and costs.
    for j in range(0,len(results),36):
        (ROOT/f"RUNS-{j//36+1:02}.jsonl").write_text("".join(json.dumps(x,separators=(",",":"))+"\n" for x in results[j:j+36]))
    (ROOT/"START-ANSWERS.json").write_text(json.dumps(examples,indent=2)+"\n")
    print("cases",len(results),"runs",2*len(results),"examples",len(examples),"capped",capped)
    for subset in ("group","random","changed","control"):
        rs=[r for r in results if r["label"].startswith(subset+":")]
        print(subset,len(rs),"groups",sum(r["runs"]["hint"]["group"] for r in rs))
        for arm in ("hint","full"):
            print(" ",arm,[(field,sum(r["runs"][arm]["metrics"][field]for r in rs))for field in ("W","C","paid","triples")])
    print("examples",json.dumps({k:{"answer":v["answer"],"W":v["metrics"]["W"],"C":v["metrics"]["C"],"paid":v["metrics"]["paid"],"triples":v["metrics"]["triples"]}for k,v in examples.items()}))
if __name__=="__main__":main()
