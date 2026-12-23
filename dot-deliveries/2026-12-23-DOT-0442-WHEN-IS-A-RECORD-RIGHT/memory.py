"""Separate process per arm, ten bound starts, no installed/native measurement."""
import pathlib,sys,json,time,resource,hashlib,subprocess,tempfile
from checker import check
root=pathlib.Path(sys.argv[1]);mode=sys.argv[2]
large=next((root/'inputs/dot-deliveries').glob('*0434*'))
src=next((root/'inputs/dot-deliveries').glob('*0406*'))
if mode in ('generate','check'):
    d=json.loads(pathlib.Path(sys.argv[3]).read_text());path=pathlib.Path(sys.argv[4]);o='linked-exact';t=time.perf_counter_ns()
    if mode=='generate':
        sys.path.insert(0,str(src));import corrected
        raw=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
        rc,b=corrected.evaluate(raw,o);assert rc==0
        path.write_bytes(b)
    else:
        b=path.read_bytes();check(d,o,b)
    print(json.dumps(dict(arm=mode,ns=time.perf_counter_ns()-t,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b))))
else:
    with tempfile.TemporaryDirectory() as tmp:
        p=pathlib.Path(tmp)/'record.jsonl'
        for d in sorted(large.glob('large-*.json')):
            for arm in ('generate','check'):
                result=subprocess.run([sys.executable,'-B',__file__,str(root),arm,str(d),str(p)],capture_output=True,timeout=10,check=True)
                print(json.dumps(dict(start=d.name,**json.loads(result.stdout))),flush=True)
