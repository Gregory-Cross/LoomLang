import pathlib,sys,hashlib,json,types
q=pathlib.Path(__file__).resolve().parent.parent
base=next((q/'inputs/dot-deliveries').glob('*0435*'))
sys.path.insert(0,str(base));import checker as S
peerfile=next((q/'inputs/dot-deliveries').glob('*0444*'))/'candidate.py'
peer=types.ModuleType('candidate');peer.__file__=str(peerfile)
src=peerfile.read_text().replace("sys.path.insert(0,str(next((PARENT/'inputs/dot-deliveries').glob('*0435*'))))","# exact checker loaded explicitly above")
exec(compile(src,str(peerfile),'exec'),peer.__dict__)
sys.modules['candidate']=peer
rfile=peerfile.with_name('run.py')
R=types.ModuleType('alt0444');R.__file__=str(rfile)
exec(compile(rfile.read_text(),str(rfile),'exec'),R.__dict__)
d=q/'generated';meta=json.loads((d/'MANIFEST.json').read_text())
for n in (500,1000):
 for kind in ('e','log2','pi','sqrt2','phi'):
  s=1<<(4*(n+12));m=10**n
  lo,hi=R.alt(kind,s);assert R.floor(lo*m)==R.floor(hi*m)
  key=kind+str(n);doc=peer.make(kind).document([s,m],key);doc['batch']='DOT0458';raw=S.enc(doc)
  (d/(key+'.json')).write_bytes(raw);meta.append(dict(name=key,start_sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),expected_floor=str(R.floor(lo*m))))
(d/'MANIFEST.json').write_text(json.dumps(meta,indent=2)+'\n')
