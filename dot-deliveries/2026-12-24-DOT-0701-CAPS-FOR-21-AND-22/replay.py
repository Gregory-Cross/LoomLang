"""Run only the frozen 60 ordinary mathematical offers via the bound
base run.py value adapter and exact shelf program graphs. No raw event
files kept; store only result, paired payments, byte counts and hashes."""
import hashlib,json,pathlib,runpy,sys
root=pathlib.Path(sys.argv[1]);G=pathlib.Path(sys.argv[2]);image=pathlib.Path(sys.argv[3]);P=pathlib.Path(sys.argv[4])
sha=lambda b:hashlib.sha256(b).hexdigest()
r=runpy.run_path(str(root/'examples/run.py'))
graphs={k:json.loads((G/f).read_bytes()) for k,f in [('colors','21-colours.json'),('circuits','22-circuits.json')]}
panel=json.loads((P.parent/'PANEL-FREEZE.json').read_text())
print(json.dumps(dict(image=sha(image.read_bytes()),run=sha((root/'examples/run.py').read_bytes()),graphs={k:sha((G/f).read_bytes()) for k,f in [('colors','21-colours.json'),('circuits','22-circuits.json')]})),flush=True)
for a in panel:
 p=P/a['file'];b=p.read_bytes();assert sha(b)==a['sha256']
 x=json.loads(b);assert [x['grant']['W'],x['grant']['C']]==a['grant']
 doc,raw,_=r['make_start'](graphs[a['kind']],'value',x,'a4-pair')
 out,err,rc,caps,sec=r['acquire'](image,sha(image.read_bytes()),P.parent/'own-slot.lock',doc,raw)
 row=dict(file=a['file'],kind=a['kind'],grant=a['grant'],rc=rc,caps=caps,seconds=sec,start_sha256=sha(raw),stdout_bytes=len(out),stdout_sha256=sha(out),stderr_bytes=len(err),stderr_sha256=sha(err))
 if rc or caps or err:
  print(json.dumps(row|dict(status='NOT COMPLETED'),sort_keys=True),flush=True);sys.exit(1)
 end,paid,events=r['observe'](out,doc)
 row.update(ending=end,paid=paid,events=events,expected=a['expected'])
 print(json.dumps(row,sort_keys=True),flush=True)
 if end.get('result')!=a['expected']:sys.exit(2)
