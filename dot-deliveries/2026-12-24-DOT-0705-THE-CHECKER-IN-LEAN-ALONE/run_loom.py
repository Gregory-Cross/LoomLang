"""Read exact bound adapter and source-built evaluator; run six ordinary mathematical offers. No raw record storage or publication."""
import pathlib,json,hashlib,runpy,sys,time,fcntl
adapter,graph,exe,offers,lock,private=map(pathlib.Path,sys.argv[1:7])
sha=lambda b:hashlib.sha256(b).hexdigest()
r=runpy.run_path(str(adapter));T=json.loads(graph.read_bytes());digest=sha(exe.read_bytes())
rows=json.loads((offers/'PANEL.json').read_text())
for row in rows:
    b=(offers/(row['name']+'.json')).read_bytes();assert sha(b)==row['input_sha256']
    doc,raw,claim=r['make_start'](T,'refutation',json.loads(b),'a4-pair')
    with lock.open('a') as f:
        deadline=time.monotonic()+180
        while True:
            try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);break
            except BlockingIOError:
                if time.monotonic()>deadline:raise TimeoutError('shared lock deferred')
                time.sleep(.1)
        out,err,rc,caps,sec=r['acquire'](exe,digest,private,doc,raw)
    info=dict(name=row['name'],input_sha256=sha(b),exe_sha256=digest,adapter_sha256=sha(adapter.read_bytes()),graph_sha256=sha(graph.read_bytes()),seconds=sec,stdout_bytes=len(out),stdout_sha256=sha(out),stderr_bytes=len(err),stderr_sha256=sha(err),rc=rc,caps=caps)
    if rc or caps or err:
        print(json.dumps(info|dict(status='INCOMPLETE')),flush=True);continue
    end,paid,_=r['observe'](out,doc)
    expected=1 if row['expected']=='yes' else '⟨'+row['expected'].split()[1]+'⟩'
    assert end=={'result':expected},(row['name'],end)
    assert paid[0]<=row['grant']['W'] and paid[1]<=row['grant']['C']
    print(json.dumps(info|dict(status='EXACT',result=expected,paid=paid,grant=row['grant']),ensure_ascii=False),flush=True)
