import json,sys,subprocess,hashlib,time,tempfile,pathlib,resource
# panel's globals are constructed from sys.argv[1], exact bound path.
from panel import shelf,match_doc,ramsey
case=sys.argv[2];n=int(sys.argv[3]);image=sys.argv[4];wanted=json.loads(sys.argv[5]);modeled_C=int(sys.argv[6])
if case.startswith('shelf'):d=shelf(int(case[-2:]),n)
elif case=='ramsey':d=ramsey(n)
else:d=match_doc(case,n)
data=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();h=hashlib.sha256();b=lines=0;paid=None;ending=None;cap=None;t=time.monotonic()
# Each invocation has one evaluator child; resource usage is a physical process measurement.
with tempfile.TemporaryDirectory(prefix='loom-host-') as tmp:
    stat=pathlib.Path(tmp)/'rss.txt'
    proc=subprocess.Popen([image,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(data))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    proc.stdin.write(data);proc.stdin.close()
    while True:
        r=proc.stdout.readline(8388609)
        if not r:break
        h.update(r);b+=len(r);lines+=1
        if len(r)>8388608 or b>67108864:cap='stream/line limit';break
        if not r.endswith(b'\n'):cap='incomplete line';break
        x=json.loads(r,parse_int=lambda z:int(z) if len(z)<100 else z)
        if 'committed_pair' in x:paid=x['committed_pair']
        if x.get('kind')=='public-projection':ending=x['projection'].get('result')
    if cap:proc.kill();proc.stdout.close()
    rc=proc.wait()
    rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
status='MATCHED RESULT AND C' if rc==0 and cap is None and ending==wanted and type(ending) is type(wanted) and paid is not None and paid[1]==modeled_C else 'INCOMPLETE OR DIFFERENT'
print(json.dumps(dict(case=case,n=n,status=status,exit=rc,cap=cap,bytes=b,lines=lines,paid=paid,model_C=modeled_C,expected_result_match=ending==wanted,seconds=round(time.monotonic()-t,6),peak_evaluator_RSS_KiB=rss,stream_sha256=h.hexdigest(),start_sha256=hashlib.sha256(data).hexdigest()),sort_keys=True),flush=True)
