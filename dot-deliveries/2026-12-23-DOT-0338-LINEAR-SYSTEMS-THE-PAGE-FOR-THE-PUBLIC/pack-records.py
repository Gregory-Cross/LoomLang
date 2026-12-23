import pathlib,gzip,base64,hashlib,json,shutil
q=pathlib.Path('q0338');d=q/'delivery';w=q/'work/clean'
out=d/'records';out.mkdir(exist_ok=True)
for f in sorted(w.glob('*.record.jsonl')):
 raw=f.read_bytes();gz=gzip.compress(raw,mtime=0);parts=[]
 for i in range(0,len(gz),75000):
    path=f.name+f'.{i//75000:03d}.gz.b64'
    b=base64.b64encode(gz[i:i+75000])+b'\n';(out/path).write_bytes(b)
    parts.append(dict(path=path,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
 assert gzip.decompress(b''.join(base64.b64decode((out/x['path']).read_bytes()) for x in parts))==raw
 (out/(f.name+'.INDEX.json')).write_text(json.dumps(dict(raw_sha256=hashlib.sha256(raw).hexdigest(),raw_bytes=len(raw),raw_lines=raw.count(b'\n'),gzip_sha256=hashlib.sha256(gz).hexdigest(),chunks=parts),indent=2)+'\n')
 for suf in ('.receipt.json','.stderr'):
    shutil.copy(w/(f.name+suf),out/(f.name+suf))
 print(f.name,len(raw),len(gz),len(parts))
for f in w.glob('*.start.json'):shutil.copy(f,d/f.name)
for f in w.glob('bad-*.json'):shutil.copy(f,d/f.name)
