import pathlib,lzma,base64,json,hashlib
rows=[]
for n in ('model','offset'):
 b=pathlib.Path('../'+n+'.jsonl').read_bytes();z=base64.b64encode(lzma.compress(b,preset=6));files=[]
 for i in range(0,len(z),96000):
  p=pathlib.Path(n+'-'+str(i//96000).zfill(3)+'.xz.b64');p.write_bytes(z[i:i+96000]+b'\n');files.append(str(p))
 assert lzma.decompress(base64.b64decode(b''.join(pathlib.Path(p).read_bytes()for p in files)))==b
 rows.append(dict(name=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),parts=files))
pathlib.Path('ARCHIVES.json').write_text(json.dumps(rows,indent=2)+'\n')
