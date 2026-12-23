import pathlib,json,hashlib,gzip,base64,sys
q=pathlib.Path(sys.argv[1]);d=pathlib.Path(__file__).parent;h=lambda b:hashlib.sha256(b).hexdigest();ans=[]
def seal(name,raw):
 raw.decode('utf8');c=gzip.compress(raw,mtime=0);b=base64.b64encode(c).decode();chunks=[]
 for i,j in enumerate(range(0,len(b),96000)):
  f=d/(name.replace('/','-')+f'.{i:02d}.gz.b64');f.write_text(b[j:j+96000]+'\n');chunks.append(f.name)
 rebuilt=base64.b64decode(''.join((d/x).read_text() for x in chunks))
 assert rebuilt==c and gzip.decompress(rebuilt)==raw
 ans.append(dict(file=name,bytes=len(raw),sha256=h(raw),gzip_sha256=h(c),chunks=chunks))
 print(name,len(raw),h(raw),"PASS")
for name in ('table-r1.jsonl','standing-r0.jsonl','standing.jsonl'):
 seal(name,(q/name).read_bytes())
for arm in ('old','new-r0','new'):
 raw=b''.join(f.read_bytes() for f in sorted((q/'writer-runs'/arm).glob('*.jsonl')))
 assert len(raw.splitlines())==8736
 seal('writer-'+arm+'.jsonl',raw)
(d/'ARCHIVES.json').write_text(json.dumps(ans,indent=2)+'\n')
