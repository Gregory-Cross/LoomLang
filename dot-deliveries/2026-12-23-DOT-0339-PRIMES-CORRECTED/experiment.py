"""Independent mathematical certificate predicates; no alteration of Loom source."""
import json,sys,pathlib,hashlib,fcntl,resource,math
from checker import Case,make_start,PriceModel,Cut,PRIME,COMP,UNK,out
from panel import fromjson
from replay import capture
P=pathlib.Path
def read_cases():
    return [json.loads(l) for l in P('CERTIFICATES-01.jsonl').read_text().splitlines()]
def verdict(inp,variant='healthy'):
    # Mathematical model, deliberately alternate claims rather than executable program faults.
    def prime(n,c):
        if type(n)!=int or n<2 or not isinstance(c,list) or len(c)!=3 or c[0]!='pcert':return False
        if c[1]==0:return (n==2 or variant=='all_leaves') and c[2]==[]
        if c[1]!=1 or n<3 or not isinstance(c[2],list) or len(c[2])!=2:return False
        g,rs=c[2]
        if type(g)!=int or not 1<g<n or not isinstance(rs,list) or not rs:return False
        product=1;prev=1
        for row in rs:
            if not isinstance(row,list) or len(row)!=4:return False
            q,k,t,child=row
            if not all(type(v)==int for v in (q,k,t)) or not prev<q<n or not 1<=k<n or not 1<=t<n:return False
            if variant!='wrong_quotient' and q*t!=n-1:return False
            if variant!='trust_child' and not prime(q,child):return False
            if variant!='fermat_only' and pow(g,t,n)==1:return False
            product*=q**k
            if product>n-1:return False
            prev=q
        return (variant=='partial_product' or product==n-1) and (variant=='order_only' or pow(g,n-1,n)==1)
    if not isinstance(inp,list) or len(inp)!=2 or type(inp[0])!=int or not isinstance(inp[1],list) or len(inp[1])!=3 or inp[1][0]!='claim':return 'refused'
    n,(_,j,c)=inp
    if j==0:return 'prime' if prime(n,c) else 'refused'
    if j==1:
        if not isinstance(c,list) or len(c)!=2 or not all(type(v)==int for v in c):return 'refused'
        d,e=c
        return 'composite' if 1<d<n and 1<e<n and (variant=='unchecked_factor_product' or d*e==n) else 'refused'
    if j==2 and c==[]:return 'prime' if variant=='unknown_is_prime' else 'unknown'
    return 'refused'
def cases(review):
    old=read_cases(); extra=[]
    for i,line in enumerate(P(review).read_text().splitlines()[:8]):
        s=line.index('['); extra.append(dict(id=f'review{i+1}',input=json.loads(line[s:]),expected='refused',group='review'))
    for name,inp,want in [
        ('one-leaf',[1,['claim',0,['pcert',0,[]]]],'refused'),
        ('composite4',[4,['claim',1,[2,2]]],'composite'),
        ('composite9',[9,['claim',1,[3,3]]],'composite'),
        ('malformed',[5,['claim',0,['pcert',0,[1]]]],'refused'),
        ('unknown4',[4,['claim',2,[]]],'unknown')]:
        extra.append(dict(id=name,input=inp,expected=want,group='new'))
    return old+extra
def main():
    review,exe,lock=sys.argv[1:]
    rr=cases(review)
    variants=['all_leaves','wrong_quotient','trust_child','fermat_only','partial_product','order_only','unchecked_factor_product','unknown_is_prime']
    # old and added diagnosis separate.
    tally={}
    for v in ['healthy']+variants:
        wrong=[r['id'] for r in rr if verdict(r['input'],v)!=r['expected']]
        tally[v]={'old': [x for x in wrong if x in {r['id'] for r in rr[:307]}], 'new':[x for x in wrong if x not in {r['id'] for r in rr[:307]}]}
    assert not any(tally['healthy'].values())
    P('TESTS.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rr))
    P('MATH-MODELS.json').write_text(json.dumps(tally,indent=2)+'\n')
    chosen={'p2','p3','p5','p7','p17','p257','p65537'} | {r['id'] for r in rr if r.get('group')=='frontier'}
    actual={'p2','p3','p7','p17','composite15','unknown1','unknown17','prime0','prime15'}|{f'review{i}' for i in range(1,9)}
    for r in rr:
        if r['id'] not in chosen|actual:continue
        for ed in (3,4):
            d=make_start(fromjson(r['input']),r['id'],ed)
            m=PriceModel(d);st='complete'
            try: val=m.run();result=out(val)
            except (Cut,RecursionError) as e:st='NOT RUN '+repr(e);result=None
            row=dict(id=r['id'],edition=ed,n=r['input'][0],status=st,work=m.W,construction=m.C,events=m.E,result=result)
            with P('MODEL.jsonl').open('a') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
            if ed==3 and r['id'] in actual:
                raw=(json.dumps(d,separators=(',',':'))+'\n').encode()
                with open(lock,'a+b') as lk:
                    fcntl.flock(lk,fcntl.LOCK_EX)
                    real,small=capture([exe,d['batch']+'/'+r['id'],'ordinary','program-stdin',str(len(raw))],raw,4)
                real.update(id=r['id'],expected=r['expected'],input_sha256=hashlib.sha256(raw).hexdigest(),matches=real.get('status')==r['expected'] and real.get('paid')==[m.W,m.C] and real.get('events')==m.E and real.get('result')==result)
                with P('ACTUAL.jsonl').open('a') as f:f.write(json.dumps(real,ensure_ascii=False)+'\n')
                if small is not None and r['id'] in ('p2','composite15','unknown1','review7'):
                    import gzip
                    with gzip.GzipFile('capture-'+r['id']+'.jsonl.gz','wb',mtime=0) as f:f.write(small)
                print(r['id'],real['status'],real['matches'],flush=True)
if __name__=='__main__':main()
