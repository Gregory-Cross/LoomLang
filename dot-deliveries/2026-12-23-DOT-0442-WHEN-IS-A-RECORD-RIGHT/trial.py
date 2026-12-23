import sys,pathlib,json,hashlib,gzip,base64,collections,time,resource,copy
from checker import check,Fault,canon
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);src=next((root/'inputs/dot-deliveries').glob('*0406*'));large=next((root/'inputs/dot-deliveries').glob('*0434*'))
# Producer used solely to make inputs and records after checker freeze.
sys.path.insert(0,str(src));import compare,corrected
def generate(d,o):
    return corrected.evaluate(json.dumps(d,separators=(',',':'),ensure_ascii=False).encode(),o)
def archived(name):
    a=next(x for x in json.loads((src/'ARCHIVE.json').read_text()) if x['raw']==name)
    b=gzip.decompress(base64.b64decode(b''.join((src/c).read_bytes() for c in a['chunks'])))
    assert hashlib.sha256(b).hexdigest()==a['sha256'] and len(b)==a['bytes']
    return [json.loads(x) for x in b.splitlines()]
oracle={(x['start'],x['observer']):x for x in archived('COMPARISON.jsonl') if x['group']=='drawn'}
def runcheck(d,o,b):
    try:check(d,o,b);return 'PASS_LOCAL'
    except Fault as e:return str(e)
def mutants(b):
    rows=[json.loads(x) for x in b.splitlines()]
    def paths(o,p=()):
        if isinstance(o,dict):
            for k,v in o.items():
                yield p+(k,)
                yield from paths(v,p+(k,))
        elif isinstance(o,list):
            for k,v in enumerate(o):
                yield p+(k,)
                yield from paths(v,p+(k,))
    for i,r in enumerate(rows):
        for p in paths(r):
            r2=copy.deepcopy(r);obj=r2
            for k in p[:-1]:obj=obj[k]
            k=p[-1];v=obj[k]
            # Replace with distinct value of same scalar type if possible; otherwise wrong type.
            if type(v) is bool:nv=not v
            elif type(v) is int:nv=v+1
            elif type(v) is str:nv=v+'!'
            elif v is None:nv=0
            elif isinstance(v,list):nv=v+[None]
            else:nv=dict(v,unexpected=True)
            obj[k]=nv
            yield i,p,b''.join(canon(x if j!=i else r2) for j,x in enumerate(rows))
counts=collections.Counter();mcounts=collections.Counter();n=0;mut=0
with open(out/'TRIAL.jsonl','w') as report,open(out/'MUTATIONS.jsonl','w') as mr:
    for d in compare.draws():
        for o in ('ordinary','linked-exact'):
            rc,b=generate(d,o)
            if rc!=0 or not b:counts['silent_or_error']+=1;continue
            if n>=2000:break
            n+=1;old=oracle[(d['start'],o)]
            matched=hashlib.sha256(b).hexdigest()==old['actual_sha256'] and rc==old['actual_rc']
            result=runcheck(d,o,b);counts[result]+=1
            report.write(json.dumps(dict(start=d['start'],observer=o,bytes=len(b),result=result,prior_reference_digest_match=matched))+'\n')
            if result=='PASS_LOCAL' and mut<5000:
                # Fixed 25 edits per record spreads mutations over 200 records; first and deepest paths by deterministic stride.
                ms=list(mutants(b))
                take=min(25,len(ms),5000-mut)
                for j in range(take):
                    i,p,z=ms[j*len(ms)//take];res=runcheck(d,o,z);mut+=1;mcounts[res]+=1
                    mr.write(json.dumps(dict(start=d['start'],observer=o,line=i+1,path=p,result=res,sha256=hashlib.sha256(z).hexdigest()))+'\n')
        if n>=2000:break
print('records',n,dict(counts),'mutations',mut,dict(mcounts),flush=True)
with open(out/'TIMING.jsonl','w') as f:
    for path in sorted(large.glob('large-*.json')):
        d=json.loads(path.read_text());o='linked-exact'
        t=time.perf_counter_ns();rc,b=generate(d,o);g=time.perf_counter_ns()-t
        t=time.perf_counter_ns();r=runcheck(d,o,b);c=time.perf_counter_ns()-t
        f.write(json.dumps(dict(start=path.name,rc=rc,bytes=len(b),generator_ns=g,check_ns=c,result=r,process_maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))+'\n');f.flush()
