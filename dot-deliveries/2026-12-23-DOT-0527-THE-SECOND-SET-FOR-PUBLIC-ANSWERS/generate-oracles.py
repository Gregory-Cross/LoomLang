import pathlib,sys,json,gzip,hashlib,fcntl,resource
q=pathlib.Path(__file__).resolve().parents[1]; d=q/'delivery'; pub=d/'contrib/second-set-public';sys.path.insert(0,str(pub))
from run import capture,exacteq
from oracle import extract
ref=q.parent/'q0520/build-clean/evaluator'
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
lock=open(q.parent/'loom-workshop-r5/build.lock','a')
sup=next((q/'inputs/dot-deliveries').glob('*0520*'))/'contrib/second-set'
fr=q/'inputs/compiler/m2/editions/E3/tests'
sha=lambda b:hashlib.sha256(b).hexdigest()
def run(doc,observer,name):
    x=json.loads(doc); args=[str(ref),x['batch']+'/'+x['start'],observer,'program-stdin',str(len(doc))]
    fcntl.flock(lock,fcntl.LOCK_EX)
    try:return capture(args,doc,60 if name.startswith('counter-') else 20,128<<20,True)
    finally:fcntl.flock(lock,fcntl.LOCK_UN)
def log(x):
    with (d/'ORACLE-SWEEP.jsonl').open('a') as f:f.write(json.dumps(x,sort_keys=True)+'\n')
def append(row):
    with (pub/'expected-00.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True,ensure_ascii=False)+'\n')
done=set()
if (d/'ORACLE-SWEEP.jsonl').exists():done={(x['suite'],x['name'],x['observer']) for l in (d/'ORACLE-SWEEP.jsonl').read_text().splitlines() for x in [json.loads(l)]}
for f in sorted(sup.glob('answers-*.jsonl')):
 for line in f.read_text().splitlines():
    r=json.loads(line);name=r['name'];p=sup/'documents'/(name+'.json')
    b=p.read_bytes() if p.exists() else b''.join(x.read_bytes() for x in sorted(p.parent.glob(p.name+'.part-*')))
    assert sha(b)==r['document_sha256'] and b.endswith(b'\n')
    for o,w in r['answers'].items():
        if ('second',name,o) in done:continue
        row={'suite':'second','name':name,'observer':o}
        try:
            ans,n,h=run(b[:-1],o,name);assert w['exit']==0
            assert (n,h)==(w['bytes'],w['sha256'])
            missing=[]
            for key,field in [('result','result'),('total_paid','paid')]:
                if key in w:
                    if not exacteq(w[key],ans.get(field)):raise ValueError('stored public field mismatch')
                else:missing.append(field)
            append({'name':name,'observer':o,'document_sha256':r['document_sha256'],'answer':ans})
            row.update(status='MATCH STORED DIGEST AND AVAILABLE FIELDS',missing_stored_fields=missing,bytes=n,sha256=h)
        except Exception as e:row.update(status='INCOMPLETE or DIFFERENT',kind=type(e).__name__)
        log(row)
# stored archive distinct frozen suite: only fully parsable recorded wire records.
frozen={x['name']:x for l in (fr/'expected.jsonl').read_text().splitlines() for x in [json.loads(l)]}
with gzip.open(fr/'records.jsonl.gz','rt') as f:
 for l in f:
    name,o,s=json.loads(l); ifdone=('frozen archive',name,o)
    if ifdone in done:continue
    row={'suite':'frozen archive','name':name,'observer':o}
    try:
        w=frozen[name]['answers'][o];assert sha(s.encode())==w['sha256']
        expected,sz,hh=extract(s.encode().splitlines(keepends=True))
        b=(fr/'documents'/(name+'.json')).read_bytes();assert sha(b)==frozen[name]['document']
        # frozen run.py line 637 strips only final LF
        actual,n,h=run(b[:-1] if b.endswith(b"\n") else b,o,name)
        row.update(status='MATCH PUBLIC' if exacteq(expected,actual) else 'DIFFERENT PUBLIC',wire_equal=(n,h)==(sz,hh))
    except Exception as e:row.update(status='INCOMPLETE or DIFFERENT',kind=type(e).__name__)
    log(row)
