"""Read-only, bounded healthy mathematical sample observations; no fault/host/limit probes."""
import hashlib,json,pathlib,subprocess,tempfile,resource,sys
root=pathlib.Path(sys.argv[1]); exe=pathlib.Path(sys.argv[2])
expected=json.loads((root/'delivery/SAMPLE-EXPECTATIONS-R1.json').read_text())
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
resource.setrlimit(resource.RLIMIT_FSIZE,(2<<20,2<<20))
for name,want in expected.items():
    if len(sys.argv)>3 and name not in sys.argv[3:]:continue
    data=(root/'safe-starts'/f'{name}.json').read_bytes()
    doc=json.loads(data); key=doc['batch']+'/'+doc['start']
    for observer in ('ordinary','linked-exact'):
        with tempfile.TemporaryFile() as f, tempfile.TemporaryFile() as err:
            try:
                p=subprocess.run([str(exe),key,observer,'program-stdin',str(len(data))],input=data,stdout=f,stderr=err,timeout=8)
            except subprocess.TimeoutExpired:
                print(json.dumps({'name':name,'observer':observer,'status':'NOT RUN completed; cap'}),flush=True);sys.exit(1)
            f.seek(0);raw=f.read();err.seek(0);diagnostics=err.read()
        row={'name':name,'observer':observer,'exit':p.returncode,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'diagnostic_bytes':len(diagnostics)}
        if p.returncode!=0 or diagnostics:
            row['status']='INCOMPLETE OR NONMATCH'
            print(json.dumps(row),flush=True);sys.exit(1)
        lines=[json.loads(line) for line in raw.splitlines()]
        end=lines[-1].get('projection',{})
        commits=[r for r in lines if r.get('kind')=='private-event' and 'commit' in r.get('terminal',{})]
        avail=commits[-1].get('settled') if commits else None
        row.update(result=end.get('result'),remaining=avail,lines=len(lines),commits=len(commits))
        if observer=='linked-exact':row['linked_available']=end.get('available')
        ok=(end.get('result')==want['result'] and ('left' not in want or avail==want['left']) and (observer!='linked-exact' or 'linked' not in want or end.get('available')==want['linked']))
        row['status']='matching selected aggregates ONLY' if ok else 'NONMATCH'
        print(json.dumps(row,ensure_ascii=False),flush=True)
        if not ok:sys.exit(1)
