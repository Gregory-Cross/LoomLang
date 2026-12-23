import json,pathlib,hashlib
from witness import DATA
from e3 import lower_graph,make_start,patterns,raw
from model import model
P=pathlib.Path('.');work=pathlib.Path('../work')
def independent(kind,v,n,r,l):
    # independent from proposed enumeration; ordered all a,b incl a=b;
    # VdW loops over start AND endpoint, divisibility check.
    if not isinstance(v,list) or len(v)!=n:return (1,[])
    if any(type(x)!=int or not 0<=x<r for x in v):return (2,[])
    bad=set()
    if kind=='schur':
        for a in range(1,n+1):
            for b in range(1,n+1):
                c=a+b
                if c<=n and v[a-1]==v[b-1]==v[c-1]:bad.add((min(a,b),max(a,b),c))
    else:
        for a in range(1,n+1):
            for z in range(a+1,n+1):
                if (z-a)%(l-1)==0:
                    d=(z-a)//(l-1);pat=tuple(range(a,z+1,d))
                    if len(set(v[i-1] for i in pat))==1:bad.add(pat)
    return (3 if bad else 0,sorted(bad))
def controls(v,r,kind,l):
    n=len(v)
    yield 'short',v[:-1],1
    yield 'long',v+[0],1
    yield 'empty',[],1
    yield 'not_tuple',7,1
    for j,i in enumerate((0,n//2,n-1)):
        w=v.copy();w[i]=r+j;yield 'range'+str(j),w,2
    for j,(i,val) in enumerate(zip((0,n//2,n-1),([], 'NONE','TRUE'))):
        w=v.copy();w[i]=val;yield 'kind'+str(j),w,2
    found=0
    # Frozen selection order; near misses single edits.
    for i in range(n):
        for c in range(r):
            if c==v[i]:continue
            w=v.copy();w[i]=c
            code,why=independent(kind,w,n,r,l)
            if code==3:
                yield 'edit'+str(found)+'-i'+str(i+1)+'-c'+str(c),w,3
                found+=1
                if found==10:return
    raise AssertionError('not enough single edits')
def main():
    cases=[]; rows=[]
    for name,kind,r,l,v in DATA:
        n=len(v)
        graph=lower_graph(kind,n,r,l)
        gs=raw(graph)
        # All graph files remain in scratch; deterministic recipe gives graph digest.
        (work/(name+'.program.json')).write_bytes(gs)
        panel=[('valid',v,0)]
        if name in ('S3','W4'):panel+=list(controls(v,r,kind,l))
        for c,val,expected in panel:
            label=name+'-'+c
            oracle,bad=independent(kind,val,n,r,l)
            assert oracle==expected,(label,oracle)
            doc=make_start(graph,val,max(n,r+2),label)
            rs=raw(doc)
            # actual runs selected below, all docs regenerable from this file.
            if name in ('S2','S3','W3','W4') or (name=='S4' and c=='valid'):
                (work/(label+'.start.json')).write_bytes(rs)
            m=model(doc);assert m['output'][:3]==('case','color_result',expected),(label,m)
            rows.append(dict(key=label,n=n,r=r,l=l,kind=kind,expected=expected,reason='valid' if not expected else ('length','color','conflict')[expected-1],witnesses=bad,
                             pattern_count=sum(1 for _ in patterns(kind,n,l)),
                             program_sha256=hashlib.sha256(gs).hexdigest(),start_sha256=hashlib.sha256(rs).hexdigest(),start_bytes=len(rs),model=m))
            cases.append(dict(key=label,kind=kind,n=n,r=r,l=l,values=val,expected=expected))
    (P/'CERTIFICATES.json').write_bytes(raw(cases))
    (P/'LOWER-MODEL.jsonl').write_text(''.join(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n' for row in rows))
    print('cases',len(rows),'valid',sum(r['expected']==0 for r in rows),'refused',sum(r['expected']!=0 for r in rows))
    for r in rows:
        if r['expected']==0: print(r['key'],r['n'],r['pattern_count'],r['model']['W'],r['model']['C'],r['model']['E'],r['start_bytes'])
if __name__=='__main__':main()
