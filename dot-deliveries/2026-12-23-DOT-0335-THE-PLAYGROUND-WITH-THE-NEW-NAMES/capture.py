import pathlib,sys,json,hashlib,subprocess,fcntl,resource,time,base64,os
q=pathlib.Path(sys.argv[1]); work=q/'work'
p=next((q/'inputs/dot-deliveries').glob('*0307-*')); sys.path.insert(0,str(p))
from forward import forward
def digest(x):return hashlib.sha256(x).hexdigest()
def cut(z):
    b=(p/z['file']).read_bytes()[z['offset']:z['offset']+z['bytes']]
    assert digest(b)==z['sha256'] and len(b)==z['bytes'];return b
def b64(x):return base64.b64encode(x).decode('ascii')
panel=[]
repair=len(sys.argv)>4 and sys.argv[4]=='repair'
for x in json.loads((p/'EXPECTED-INDEX.json').read_text()):
    if repair:break
    b,expected,old=(cut(x[k]) for k in ('start_bytes','expected','old'))
    panel.append((b,expected,old))
for row in (work/('DRAWN-R2.jsonl' if repair else 'DRAWN.jsonl')).read_bytes().splitlines(keepends=True):panel.append((row,None,None))
assert len(panel)==(20 if repair else 340)
exe=pathlib.Path(sys.argv[2]).resolve()
assert digest(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
lock=pathlib.Path(sys.argv[3])
def cap():
    resource.setrlimit(resource.RLIMIT_AS,(1048576*1024,1048576*1024))
    resource.setrlimit(resource.RLIMIT_FSIZE,(2**21,2**21))
out=work/('PANEL-R2.jsonl' if repair else 'PANEL.jsonl')
with out.open('x') as f, lock.open('r') as lk:
    for b,expected,old in panel:
        doc=json.loads(b)
        fcntl.flock(lk,fcntl.LOCK_EX)
        try:
            for obs in ('ordinary','linked-exact'):
                t=time.perf_counter()
                with (work/'capture.out').open('wb') as so,(work/'capture.err').open('wb') as se:
                    try:
                        r=subprocess.run([str(exe),doc['batch']+'/'+doc['start'],obs,'program-stdin',str(len(b))],input=b,stdout=so,stderr=se,timeout=4,preexec_fn=cap);code=r.returncode
                    except subprocess.TimeoutExpired:code='timeout'
                wall=time.perf_counter()-t
                raw=(work/'capture.out').read_bytes(); err=(work/'capture.err').read_bytes()
                row={'start':doc['start'],'observer':obs,'doc':b64(b),'raw':b64(raw),'stderr':b64(err),'exit':code,'wall':wall}
                if code==0 and expected is None:
                    try:
                        trans,counts=forward(raw,doc);row.update(expected=b64(trans),adapt=counts,authority='0307-forward on new old capture',drop_sample=False)
                    except ValueError as e:row['adapter_error']=str(e)
                elif expected is not None:
                    row.update(expected=b64(expected),authority='0307 sealed linked stream',drop_sample=obs=='ordinary',old_byte_match=(raw==old if obs=='linked-exact' else None))
                f.write(json.dumps(row,separators=(',',':'))+'\n');f.flush()
        finally:fcntl.flock(lk,fcntl.LOCK_UN)
