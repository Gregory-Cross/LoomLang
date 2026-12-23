"""Independent combinatorial oracle; no AST evaluation and no colour-search recursion."""
import itertools,json,pathlib,hashlib
from generate import controls,document,matrix
N=17
Q=tuple(itertools.combinations(range(N),4))
PAIRS=tuple(tuple(itertools.combinations(q,2)) for q in Q)
def check(g):
    if type(g) is not tuple or len(g)!=N:return False,'SHAPE',None
    if any(type(row) is not tuple or len(row)!=N for row in g):return False,'SHAPE',None
    if any(type(x) is not int or x not in (0,1) for row in g for x in row):return False,'BIT',None
    if any(g[i][i]!=0 for i in range(N)):return False,'DIAGONAL',None
    if any(g[i][j]!=g[j][i] for i in range(N) for j in range(i+1,N)):return False,'SYMMETRY',None
    witnesses=[0,0]
    # independently inspect all six positions of all quads, no degree filter.
    for pairs in PAIRS:
        colours=[g[i][j] for i,j in pairs]
        if all(c==colours[0] for c in colours):witnesses[colours[0]]+=1
    return not any(witnesses),'MONO' if any(witnesses) else 'VALID',tuple(witnesses)
def extra():
    b=matrix()
    lone=tuple(tuple(int(i!=j and i in (13,14,15,16) and j in (13,14,15,16)) for j in range(N)) for i in range(N))
    yield 'lone-red',lone
    yield 'lone-blue',tuple(tuple(int(i!=j)-lone[i][j] for j in range(N)) for i in range(N))
    perm=list(range(N));perm[0],perm[1]=perm[1],perm[0]
    yield 'renamed-positive',tuple(tuple(b[i][j] for j in perm) for i in perm)
    # Search all switch patterns lexicographically until all 3 possible categories
    # are found, or search exhausted. Constraints force distinct vertices.
    found={}
    for a,c in itertools.combinations(range(N),2):
        for d,e in itertools.combinations([j for j in range(N) if j not in (a,c)],2):
            for swap in (0,1):
                j,k=(d,e) if swap==0 else (e,d)
                # Remove red a-j, c-k, add red a-c, j-k.
                old=((a,j),(c,k));new=((a,c),(j,k))
                if not all(b[u][v] for u,v in old) or any(b[u][v] for u,v in new):continue
                g=[list(r) for r in b]
                for v,edges in ((0,old),(1,new)):
                    for u,w in edges:g[u][w]=g[w][u]=v
                g=tuple(map(tuple,g))
                assert all(sum(row)==8 for row in g)
                ok,reason,counts=check(g)
                if ok:continue
                key=(bool(counts[0]),bool(counts[1]))
                if key not in found:found[key]=g
                if len(found)==3:break
            if len(found)==3:break
        if len(found)==3:break
    for k,g in sorted(found.items()):
        yield 'switch-' + ''.join(str(int(v)) for v in k),g

def run(out):
    assert check(matrix())==(True,'VALID',(0,0))
    # Cross-check every matrix entry by testing all independent square candidates.
    for u in range(N):
        for v in range(N): assert matrix()[u][v] == int(u!=v and any((s*s+u-v)%N==0 for s in range(1,N)))
    p=pathlib.Path(out)
    families={}; rows=[]
    for label,g in itertools.chain(controls(),extra()):
        yes,reason,counts=check(g)
        assert yes==(label=='renamed-positive'),(label,yes)
        family=label.split('-')[0]
        families[family]=families.get(family,0)+1
        digest=hashlib.sha256(json.dumps(g,separators=(',',':')).encode()).hexdigest()
        rows.append([label,int(yes),reason,counts,digest])
    # Digests are a compact reproducible ledger; 2,380 quadruples examined for
    # every valid shaped binary symmetric zero-diagonal candidate.
    for i in range(0,len(rows),1000):
        (p/f'oracle-{i//1000}.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows[i:i+1000]))
    print(json.dumps(families,sort_keys=True),'total',len(rows))
    return rows
if __name__=='__main__':run(pathlib.Path(__file__).resolve().parent)
