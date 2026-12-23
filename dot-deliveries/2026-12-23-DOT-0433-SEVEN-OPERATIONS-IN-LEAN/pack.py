import pathlib,hashlib,json,base64,lzma
p=pathlib.Path(__file__).resolve().parent;files=[]
for stem in ['actual','actual-r1','starts','starts-r1']:
 raw=(p.parent/'build'/(stem+'.jsonl')).read_bytes();assert len(raw.splitlines())==4000
 assert b'/workspace/'+b'scratch/' not in raw and b'C:'+b'\\Users\\'+b'grego' not in raw
 z=base64.b64encode(lzma.compress(raw,preset=6));parts=[]
 for i in range(0,len(z),80000):
  f=p/f'{stem.upper()}.{i//80000:03}.xz.b64';f.write_bytes(z[i:i+80000]);parts.append(dict(path=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bytes=f.stat().st_size))
 assert lzma.decompress(base64.b64decode(b''.join((p/f['path']).read_bytes() for f in parts)))==raw
 files.append(dict(stem=stem,lines=4000,raw_bytes=len(raw),raw_sha256=hashlib.sha256(raw).hexdigest(),parts=parts))
(p/'ARCHIVES.json').write_text(json.dumps(files,indent=2)+'\n')
for f in files:print(f['stem'],f['raw_bytes'],f['raw_sha256'],len(f['parts']))
