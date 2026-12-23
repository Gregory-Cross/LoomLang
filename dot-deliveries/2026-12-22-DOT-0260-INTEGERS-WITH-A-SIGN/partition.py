from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
p=D/'RUNS.csv'
b=p.read_bytes()
h,*rows=b.splitlines(keepends=True)
names=[]
for r in rows:
    n=r.split(b',',1)[0].decode('ascii')
    assert n in ['zadd','zsub','zmul','zcmp','neg','abs','zdiv']
    if not names or n!=names[-1]:names.append(n)
assert len(names)==len(set(names))==7
manifest=[]
join=[]
for i,n in enumerate(names,1):
    sel=[r for r in rows if r.startswith((n+',').encode())]
    f=D/f'RUNS-{i:02d}-{n}.csv'
    x=h+b''.join(sel);assert len(x)<250*1024
    f.write_bytes(x)
    manifest.append({'path':f.name,'rows':len(sel),'bytes':len(x),'sha256':hashlib.sha256(x).hexdigest()})
    join+=sel
assert join==rows
reconstructed=h+b''.join(join)
assert reconstructed==b
(D/'RUN-LEDGER.json').write_text(json.dumps({'rows':len(rows),'unsplit_sha256':hashlib.sha256(b).hexdigest(),'files':manifest},indent=2)+'\n')
# Remove only our disposable cloud-generated concatenation, after byte verification.
assert p.resolve().parent==D and p.name=='RUNS.csv' and not p.is_symlink()
p.unlink()
print('Exact original ledger partition verified',len(rows),[x['bytes'] for x in manifest])
