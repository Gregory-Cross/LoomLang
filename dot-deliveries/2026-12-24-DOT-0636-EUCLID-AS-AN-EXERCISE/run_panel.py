import csv,hashlib,json,pathlib,re,subprocess,sys
from price import exact
root=pathlib.Path(sys.argv[1]); quick=root/'reference/ocaml/linux-quickstart.py'; out=root.parent/'loom-linux'
cases=[('euclid',15,6),('euclid-large',1071,462),('euclid-zero',0,0),('euclid-right-zero',5,0),('euclid-left-zero',0,5),('euclid-reverse',6,15),('euclid-short',15,6),('euclid-construction',15,6)]
for name,a,b in cases:
    start=root/'docs/start/prove'/f'{name}.json'
    v,w,c=exact(a,b); data=json.loads(start.read_bytes())
    W,C=data['grant']['W'],data['grant']['C']
    for observer in ('ordinary','linked-exact'):
        p=subprocess.run([sys.executable,str(quick),str(out),'run',str(start),observer],cwd=root,capture_output=True,text=True,timeout=20)
        if p.returncode:
            print(name,observer,'nonzero exit',p.returncode,flush=True); raise SystemExit(1)
        debit=re.search(r'Paid in all: (\d+) work and (\d+) construction\.',p.stdout)
        assert debit
        dw,dc=map(int,debit.groups())
        record=(out/'record.jsonl').read_bytes(); sz=len(record); lines=record.count(b'\n')
        # No trace members or identifiers from the private record leave this check.
        if W>=w and C>=c:
            assert f'Result: {v}\n' in p.stdout and (dw,dc)==(w,c),(name,observer,dw,dc)
            status=f'result {v}'
        else:
            want='work' if W<w else 'construction'
            assert 'Stopped: '+want+' ran out' in p.stdout and 'Result:' not in p.stdout
            assert dw<=W and dc<=C
            status=want+' stop'
        print(json.dumps(dict(start=name,observer=observer,status=status,W=dw,C=dc,record_bytes=sz,lines=lines,sha256=hashlib.sha256(record).hexdigest())),flush=True)
print("16/16 native public outcomes, aggregate exact debit on 12 returns, primary axis on 4 cuts")
