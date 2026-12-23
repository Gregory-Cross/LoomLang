"""Independent finite scoring + candidate-start shape and symbolic expectation.
No imports from educational_model; no installed evaluator."""
from pathlib import Path
import collections,csv,json,random,hashlib,math
from fractions import Fraction
D=Path(__file__).resolve().parent
P=D.parent
inputs=json.loads((P/'public-inputs.json').read_text())
for e in inputs['files']:
    assert hashlib.sha256((P/'inputs'/e['path']).read_bytes()).hexdigest()==e['sha256']
print('PUBLIC INPUT HASHES',len(inputs['files']),'PASS')

# Different count: subset mask DP with one removed vertex; require it is
# adjacent to every bit remaining. n<=17 hard bound.
def oracle(n,edges):
    assert 0<=n<=17
    adj=[0]*n
    for a,b in edges:
        adj[a]|=1<<b;adj[b]|=1<<a
    ok=bytearray(1<<n);ok[0]=1;counts=collections.Counter({0:1})
    for m in range(1,1<<n):
        bit=m&-m; v=bit.bit_length()-1; r=m-bit
        if ok[r] and r&adj[v]==r:
            ok[m]=1;counts[m.bit_count()]+=1
    return sum(counts.values()),max(counts),dict(sorted(counts.items()))
rows=list(csv.DictReader((D/'model-runs.csv').open()))
by=collections.defaultdict(list)
for r in rows: by[r['graph']].append(r)
rng=random.Random(264)
rs={}
for j in range(200):
    n=rng.randrange(1,11); b=[rng.randrange(2) for i in range(n*(n-1)//2)];rs['random-'+str(j)]=(n,b)
def pairs(n):
    return [(a,b) for a in range(n) for b in range(a+1,n)]
maxdepth=collections.Counter(); total=collections.Counter(); colour_less=0; raw_less=0; ties=0
for name,g in by.items():
    n=int(g[0]['n'])
    if name.startswith('all'):
        _,nn,raw=name.split('-'); assert n==int(nn)
        b=[(int(raw)>>i)&1 for i in range(n*(n-1)//2)]
        e=[uv for uv,k in zip(pairs(n),b) if k]
    elif name.startswith('random'):
        r,b=rs[name]; assert r==n; e=[uv for uv,k in zip(pairs(n),b) if k]
    else:
        assert name=='paley-'+str(n)
        e=[(i,j) for i,j in pairs(n) if any((j-i)%n==z*z%n for z in range(1,n))]
    count,best,hist=oracle(n,e)
    assert len(g)==2 and {x['arm'] for x in g}=={'raw','colour'}
    for r in g:
        assert int(r['oracle_cliques'])==count and int(r['oracle_max'])==best and int(r['answer'])==best
        assert int(r['edges'])==len(e)
        if r['arm']=='raw': assert int(r['visits'])==count
        else: assert int(r['visits'])<=count
        arm=r['arm']; maxdepth[arm]=max(maxdepth[arm],int(r['max_open_activations']))
        for k in ('paid_events','W','C','visits','edge_looks','prunes'):
            total[arm,k]+=int(r[k])
        if name.startswith('paley'):
            histrows=json.loads((D/(name+'-'+arm+'-tariffs.json')).read_text())
            assert int(r['W'])==sum(x['W']*x['count'] for x in histrows)
            assert int(r['C'])==sum(x['C']*x['count'] for x in histrows)
            assert int(r['paid_events'])==sum(x['count'] for x in histrows)
    # Compare fixed arm outcomes by work, not optimized by graph or labels.
    raw,colour=sorted(g,key=lambda x:x['arm'],reverse=True)
    assert raw['arm']=='raw'
    x=int(raw['W']); y=int(colour['W']); colour_less+=y<x; raw_less+=x<y; ties+=x==y
    if name.startswith('paley'):
        print(name,'independent clique histogram',hist)
assert len(by)==1303 and len(rows)==2606
print('PANEL PASS 1303 instances, 2606 model runs; maximum open activation',dict(maxdepth))
print('TOTAL',dict(total),'colour cheaper/raw cheaper/tied',colour_less,raw_less,ties)

# Candidate documents: check all pool contents resolved unique, choices,
# scope/child tree/positive arity, complete analysis. B14: no direct analysis
# in live primitive selector operands after peeling lets. Do not claim
# admission gate complete: descriptor and installed runner not supplied.
for arm in ['raw','colour']:
    path=D/('paley13-'+arm+'.json'); b=path.read_bytes()
    assert b.endswith(b'\n') and b.count(b'\n')==1 and len(b)<8000000
    doc=json.loads(b)
    assert doc['context']['descriptors']['profile']=='a3b-pair'
    pool=doc['pool'];memo={};stack=set()
    def expand(lab):
        if lab in memo:return memo[lab]
        assert lab not in stack; stack.add(lab); v=pool[lab]
        if isinstance(v,int): ans=('n',v);assert v>=0
        elif v[0]=='tuple': ans=('t',tuple(map(expand,v[1])))
        else:
            assert v[0]=='case' and v[1] in ('list','option') and v[2]==2 and 0<=v[3]<v[2]
            ans=('c',v[1],v[3],expand(v[4]))
        stack.remove(lab); memo[lab]=ans;return ans
    assert len(set(map(expand,pool)))==len(pool)
    val=expand(doc['admissions']['input']);assert val[0]=='t' and len(val[1])==13
    for i,row in enumerate(val[1]):
        assert row[0]=='t' and len(row[1])==13
        for j,x in enumerate(row[1]):
            assert x==('n',int(any((j-i)%13==k*k%13 for k in range(1,13))))
    for f,d in doc['program']['definitions'].items():
        ns=d['sites']; seen=set(); params=d['parameters']
        assert len(params)==len(set(params)) and params and 'entry' not in params
        def peel(s):
            while ns[s][0]=='let':s=ns[s][2]
            return ns[s][0]
        def walk(s,scope):
            assert s not in seen and s!='entry';seen.add(s);z=ns[s];t=z[0]
            if t=='local':assert z[1] in scope
            elif t=='literal':assert z[1] in pool
            elif t=='let':walk(z[1],scope);walk(z[2],scope|{f+'.'+s})
            elif t=='case_of':
                walk(z[1],scope); n=2 if z[2]=='list' else 3; assert z[2] in ('list','order')
                assert sorted(k for k,_ in z[3])==list(range(n)) and z[4] is None
                for i,(_,b) in enumerate(z[3]):walk(b,scope|{f+'.'+s+'.b'+str(i)})
            elif t=='call':
                assert len(z[2])==len(doc['program']['definitions'][z[1]]['parameters'])
                for c in z[2]:walk(c,scope)
            elif t=='case':assert z[1]=='list' and z[2]==1;walk(z[3],scope)
            elif t in ('prim','tuple','get','length'):
                ch=z[2] if t=='prim' else z[1] if t=='tuple' else z[1:]
                if t in ('prim','get','length'):assert all(peel(c)!='case_of' for c in ch)
                for c in ch:walk(c,scope)
            else:raise AssertionError(t)
        walk(d['root'],{f+'.'+x for x in params});assert seen==set(ns)
    print('Candidate static checks PASS',path.name,'bytes',len(b),'SHA256',hashlib.sha256(b).hexdigest())

# Hypothetical G(n,1/2) calculation only. No graph generated at this n.
n=134
q=sum((Fraction(math.comb(n,k),2**(k*(k-1)//2)) for k in range(n+1)),Fraction())
x=q-1;s=x-n;l=2*s
counts={'top.entry':1,'length.tuple':1,'compare':n+q+l+2,'sub.natural':n,'add.natural':x,
    'tuple.form':x,'case.form':x,'get.list':2*l+3*x+s,'get.graph':2*l,
    'call.ordinary':n+1+3*q+2*x+2*l,'literal.read':5+2*n+5*x+3*l+s,
    'local.read':6+5*n+10*q+12*x+10*l+s}
# Bounds using bit widths 1..8 and E3-b tariff table. Case payload tuple h=1.
lo={'top.entry':1,'length.tuple':9,'compare':23,'sub.natural':23,'add.natural':24,'tuple.form':5,
    'case.form':3,'get.list':3,'get.graph':3,'call.ordinary':1,'literal.read':1,'local.read':1}
hi={**lo,'compare':60,'sub.natural':55,'add.natural':56,'tuple.form':12,'get.graph':10}
clo={k:0 for k in lo};clo.update({'length.tuple':8,'compare':2,'sub.natural':1,'add.natural':1,'tuple.form':3,'case.form':2})
chi={**clo,'sub.natural':8,'add.natural':8}
paid=sum(counts.values())
analyses=n+2*q+2*x+2*l+2; lets=1+n+x
wlo=sum(counts[k]*lo[k] for k in counts);whi=sum(counts[k]*hi[k] for k in counts)
cmin=sum(counts[k]*clo[k] for k in counts);cmax=sum(counts[k]*chi[k] for k in counts)
def rounded(v):
    # exact nearest nonnegative integer, not a sampled estimate.
    z=Fraction(v);return (2*z.numerator+z.denominator)//(2*z.denominator)
result={'n':n,'assumption':'G(n,1/2) independent Bernoulli edges, HYPOTHETICAL uncapped normal success; not generated or executed',
    'expected_cliques_including_empty_rounded':rounded(q),'expected_edge_looks_rounded':rounded(l),
    'paid_steps_rounded':rounded(paid),'site_reaches_rounded':rounded(paid-1+analyses+lets),
    'core_records_rounded':rounded(paid+2*analyses+lets+1),
    'work_lower_bound_on_expectation':rounded(wlo),'work_upper_bound_on_expectation':rounded(whi),
    'construction_lower_bound_on_expectation':rounded(cmin),'construction_upper_bound_on_expectation':rounded(cmax),
    'clique_count_exact_fraction_sha256':hashlib.sha256((str(q.numerator)+'/'+str(q.denominator)).encode()).hexdigest(),
    'expected_row_counts_rounded':{k:rounded(v) for k,v in counts.items()}}
(D/'symbolic-134.json').write_text(json.dumps(result,indent=2)+'\n')
print('SYMBOLIC',json.dumps(result))
