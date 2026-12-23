import pathlib,json,hashlib,gzip,base64,sys
s=pathlib.Path(sys.argv[1]);d=pathlib.Path(__file__).parent;h=lambda b:hashlib.sha256(b).hexdigest();ans=[]
files=[s/'documents.jsonl',s/'comparison.log',s/'partial-comparison.log',*sorted((s/'runs').glob('*.jsonl'))]
for p in files:
 n=p.relative_to(s).as_posix();raw=p.read_bytes();raw.decode('utf8');c=gzip.compress(raw,mtime=0);b=base64.b64encode(c).decode();chunks=[]
 for i,q in enumerate(range(0,len(b),96000)):
  f=d/(n.replace('/','-')+f'.{i:02d}.gz.b64');f.write_text(b[q:q+96000]+'\n');chunks.append(f.name)
 rebuilt=base64.b64decode(''.join((d/x).read_text() for x in chunks))
 assert rebuilt==c and gzip.decompress(rebuilt)==raw
 ans.append(dict(file=n,bytes=len(raw),sha256=h(raw),gzip_sha256=h(c),chunks=chunks))
 print(n,len(raw),h(raw),"PASS")
(d/'ARCHIVES.json').write_text(json.dumps(ans,indent=2)+'\n')
