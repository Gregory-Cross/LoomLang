import sys,panel,pathlib,json,hashlib,time,statistics
q=panel.q;ed,rev=sys.argv[1:3];sys.path.insert(0,str(q/(ed+'-fixed' if rev=='after' else ed)/'compiler/m2/machine'));import a1_emit
before={r['id']:r for r in map(json.loads,(q/'delivery'/f'BEFORE-{ed}-healthy.jsonl').read_text().splitlines())}
after={r['id']:r for r in map(json.loads,(q/'delivery'/f'AFTER-{ed}-healthy.jsonl').read_text().splitlines())}
docs=panel.docs(ed) if ed=='e3' else [(str(i),r+b'\n') for i,r in enumerate((q/ed/'compiler/m2/editions/E4/tests/starts.jsonl').read_bytes().split(b'\n')[:-1])]
name,raw=max(((n,b) for n,b in docs if before[n]['writer']==after[n]['writer']=='EMIT'),key=lambda a:len(a[1]))
a=[]
for _ in range(20):
 t=time.perf_counter();code,_=a1_emit.emit(raw,'production');a1_emit.prepare(raw,'ordinary');a.append(time.perf_counter()-t)
print(json.dumps(dict(edition=ed,revision=rev,name=name,document_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),generated_sha256=hashlib.sha256(code).hexdigest(),seconds=a,median=statistics.median(a),max=max(a))))
