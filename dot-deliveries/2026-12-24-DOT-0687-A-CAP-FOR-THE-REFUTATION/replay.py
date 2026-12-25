from pathlib import Path
import argparse,hashlib,json,runpy,sys
p=argparse.ArgumentParser();p.add_argument('input_dir',type=Path);p.add_argument('graph',type=Path);p.add_argument('image',type=Path);p.add_argument('offers',type=Path,nargs='+')
a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest()
patch=(a.input_dir/'cloud-deliveries/2026-12-24-two-certificates/series/2-program-23.patch').read_text()
start=patch.index("+    if kind == 'refutation':")
end=patch.index("\n     raise ValueError('unknown example kind')",start)
lines=patch[start:end].splitlines();assert all(x.startswith('+') for x in lines)
hunk='\n'.join(x[1:] for x in lines)+'\n'
base=(a.input_dir/'examples/run.py').read_text();anchor="    raise ValueError('unknown example kind')";assert base.count(anchor)==1
path=Path('refute-replay-run.py')
with path.open('x') as f:f.write(base.replace(anchor,hunk+anchor,1))
r=runpy.run_path(str(path));T=json.loads(a.graph.read_bytes())
print(json.dumps(dict(base=sha(base.encode()),hunk=sha(hunk.encode()),adapter=sha(path.read_bytes()),graph=sha(a.graph.read_bytes()),image=sha(a.image.read_bytes()))),flush=True)
for offer in a.offers:
    b=offer.read_bytes();doc,raw,claim=r['make_start'](T,'refutation',json.loads(b),'a4-pair')
    out,err,rc,caps,seconds=r['acquire'](a.image,sha(a.image.read_bytes()),Path('own-refute.lock'),doc,raw)
    row=dict(offer=offer.name,offer_sha256=sha(b),start_sha256=sha(raw),grant=doc['grant'],rc=rc,caps=caps,seconds=seconds,stdout_bytes=len(out),stdout_sha256=sha(out),stderr_bytes=len(err),stderr_sha256=sha(err))
    if rc or caps or err:
       print(json.dumps(row|dict(status='NOT COMPLETED'),sort_keys=True),flush=True);sys.exit(1)
    end,paid,events=r['observe'](out,doc)
    print(json.dumps(row|dict(ending=end,paid=paid,events=events),sort_keys=True),flush=True)
