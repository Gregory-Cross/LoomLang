"""Frozen finite coverage and representative AST checks; no native claim."""
import pratt as H, programs as A, random, bisect, csv, pathlib,json,hashlib,sys,resource,time
q=pathlib.Path(__file__).resolve().parent.parent;out=q/'delivery';starts=q/'starts';starts.mkdir(exist_ok=True)
sys.setrecursionlimit(40000)
rng=random.Random(4662026);v=H.sieve(10200)
primes=[n for n in range(2,10200) if v[n]]
cert={n:H.make(n) for n in primes}
p=A.make()
def want_result(n,rs):
    code,row=H.verify(rs,n)
    return ('named',H.REASON[code],0,n if code==0 else (n,row))
def ast(n,rs,cap=100000,secs=10):
    doc,r=A.model_case(p,n,rs,cap,secs)
    assert r['status']=='RETURN' and r['result']==want_result(n,rs),(n,rs,r)
    return doc,r
def record(label,n,rs,key=None):
    d,r=ast(n,rs,2000000,60)
    if key:
        d['start']=key
        raw=A.S.enc(d)
        (starts/(key+'.json')).write_bytes(raw)
        r['start_sha256']=hashlib.sha256(raw).hexdigest()
        r['start_bytes']=len(raw)
    r.update(label=label,target=n,rows=len(rs),factor_refs=sum(len(x[2]) for x in rs))
    return r

def cases(n):
    ix=bisect.bisect_left(primes,n)
    lo=primes[ix-1];hi=primes[ix]
    yield cert[lo];yield cert[hi]
    # 9 substitutions in a neighbouring certificate's final row, 9 random shaped certificates.
    for j in range(9):
        xs=list(cert[lo if j%2==0 else hi])
        if xs:
            _,a,refs=xs[-1]
            if j%3==0:a=rng.randrange(0,n+1)
            if j%3==1:refs=tuple(sorted((*refs,rng.randrange(0,len(xs)+2))))
            xs[-1]=(n,a,refs)
        else:xs=[(n,rng.randrange(n+1),(0,))]
        yield xs
    for j in range(9):
        k=rng.randrange(1,4);rows=[]
        for i in range(k):
            m=n if i==k-1 else rng.randrange(2,n+2)
            rows.append((m,rng.randrange(0,m+1),tuple(sorted(rng.randrange(0,i+3) for _ in range(rng.randrange(0,6))))))
        yield rows

def digest_update(h,x):
    h.update((json.dumps(x,separators=(',',':'))+'\n').encode())
hashes={k:hashlib.sha256() for k in ('positive','negative','ast')}
reasons={}; rows=[]
with (out/'PRIMES-BELOW-1000.tsv').open('w') as tsv, (out/'POSITIVE-MODEL.jsonl').open('w') as pm:
    tsv.write('prime\tfactors_n_minus_1\trows\tfactor_refs\told_chain\tmax_index_depth\n')
    for n in primes:
        if n>=10000:break
        rs=cert[n];assert H.verify(rs,n)==(0,n)
        # Compare with trial division independently of sieve (and independent of criterion)
        assert all(n%d for d in range(2,__import__('math').isqrt(n)+1))
        digest_update(hashes['positive'],[n,rs])
        d,r=ast(n,rs)
        row=dict(n=n,rows=len(rs),factor_refs=sum(len(x[2]) for x in rs),W=r['W'],C=r['C'],E=r['events'],digest=r['compact_sha256'])
        pm.write(json.dumps(row,separators=(',',':'))+'\n')
        digest_update(hashes['ast'],[n,r['result'],r['W'],r['C'],r['events'],r['compact_sha256']])
        if n<1000:
            depths=[0]
            for _,_,refs in rs:depths.append(1+max(depths[j] for j in refs))
            old=H.old_chain(n)
            tsv.write(f'{n}\t{",".join(map(str,H.factors(n-1)))}\t{len(rs)}\t{row["factor_refs"]}\t{old is not None}\t{depths[-1]}\n')
        rows.append(row)
        if n in (2,3,5,29,97,997,9973):
            d['start']=f'prime-{n}'
            (starts/(d['start']+'.json')).write_bytes(A.S.enc(d))
print('all positive AST models finished',len(rows),flush=True)
neg=astneg=0;represent={4,9,15,25,35,49,341,561,1105,1729,9998,9999}
seen={}
with (out/'NEGATIVE-REPRESENTATIVES.jsonl').open('w') as nf:
    for n in range(4,10000):
        if v[n]:continue
        assert any(n%d==0 for d in range(2,__import__('math').isqrt(n)+1))
        for j,rs in enumerate(cases(n)):
            got=H.verify(rs,n);assert got[0]>0,(n,j,rs)
            reasons[got[0]]=1+reasons.get(got[0],0);neg+=1
            digest_update(hashes['negative'],[n,j,rs,got])
            if n in represent:
                d,r=ast(n,rs);astneg+=1
                z=dict(n=n,trial=j,rows=rs,result=r['result'],W=r['W'],C=r['C'],E=r['events'],digest=r['compact_sha256'])
                nf.write(json.dumps(z,separators=(',',':'))+'\n')
                if n in (35,561) and j in (0,5,11):
                    d['start']=f'bad-{n}-{j}';(starts/(d['start']+'.json')).write_bytes(A.S.enc(d))
print('all negative translation checks finished',neg,'AST reps',astneg,'reasons',reasons,flush=True)
assert neg==20*sum(1 for n in range(4,10000) if not v[n])
for n in (0,1):
    ast(n,[])
for name,n,rs in [('prime2',2,[]),('prime5',5,cert[5]),('prime29',29,cert[29])]:
    assert H.verify(rs,n)==(0,n)
summary=dict(primes=len(rows),negative=neg,composites=neg//20,negative_ast=astneg,reasons=reasons,
             digest={k:h.hexdigest() for k,h in hashes.items()})
(out/'PANEL.json').write_text(json.dumps(summary,indent=2)+'\n')
# old price rows comparing same target but different proof representation.
with (out/'PRICES.jsonl').open('w') as op:
    for n in primes:
        if n>=1000:break
        old=H.old_chain(n)
        if old is None:continue
        oldp=A.S.Program('a4-pair');oldp.prime()
        d=oldp.document([old,n],f'old-{n}')
        r=A.S.Model(d,cap=200000,secs=10).run()
        assert r['status']=='RETURN' and r['result']==1
        rr=next(x for x in rows if x['n']==n)
        op.write(json.dumps(dict(n=n,old={x:r[x] for x in ('W','C','events')},new={x:rr[x] for x in ('W','C','E')},old_rows=len(old),new_rows=rr['rows']),separators=(',',':'))+'\n')
# Large inputs have known complete factorization. Mark generation separately.
for digits in (50,100,200):
    n,rs,meta=H.make_large(digits)
    (out/f'CERTIFICATE-{digits}.json').write_text(json.dumps(dict(target=n,rows=rs,construction=meta),separators=(',',':'))+'\n')
    z=record(f'constructed{digits}',n,rs,f'large-{digits}')
    (out/f'MODEL-{digits}.json').write_text(json.dumps(z,indent=2)+'\n')
    print('large',digits,meta['attempts'],z['events'],z['W'],z['C'],flush=True)
print('done',summary,flush=True)
