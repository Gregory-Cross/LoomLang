import pathlib,hashlib,json,base64,lzma,tarfile,io,resource,zlib,importlib.util
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
Q=pathlib.Path(__file__).resolve().parent.parent
A=next((Q/'inputs/dot-deliveries').glob('*0426*'));B=next((Q/'inputs/dot-deliveries').glob('*0447*'));m=json.loads((A/'SAMPLE-ARCHIVE.json').read_bytes())
spec=importlib.util.spec_from_file_location('prior_delta',B/'delta.py');delta=importlib.util.module_from_spec(spec);spec.loader.exec_module(delta)
sha=lambda b:hashlib.sha256(b).hexdigest()
xz=base64.b64decode(b''.join((A/p['path']).read_bytes() for p in m['parts']));assert sha(xz)==m['xz_sha256']
tar=lzma.decompress(xz);assert sha(tar)==m['tar_sha256']
with tarfile.open(fileobj=io.BytesIO(tar)) as t,(Q/'delivery/REFERENCE-COMPARE.jsonl').open('w') as o:
 for r in m['members']:
  if not r['key'].startswith('larger-'):continue
  b=t.extractfile(r['path']).read();assert sha(b)==r['sha256']
  rr=dict(key=r['key'],position=r['position'],raw=len(b))
  for mode in ('D1','P1'):
   try:
    x=io.BytesIO();delta.convert(io.BytesIO(b),x,mode);short=x.getvalue()
    out=io.BytesIO();delta.convert(io.BytesIO(short),out,mode,True);assert out.getvalue()==b
    c=zlib.compressobj(6,zlib.DEFLATED,31);rr[mode]={'bytes':len(short),'gzip':len(c.compress(short)+c.flush()),'exact':True}
   except ValueError as e:rr[mode]={'status':'REFUSED','reason':str(e)}
  o.write(json.dumps(rr)+'\n')
