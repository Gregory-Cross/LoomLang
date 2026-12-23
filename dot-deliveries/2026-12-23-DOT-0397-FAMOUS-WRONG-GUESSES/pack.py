"""Pack large generated graphs/starts and captured streams losslessly, plus split logs."""
import pathlib,hashlib,base64,lzma,json,sys,glob
P=pathlib.Path(sys.argv[1]);Q=pathlib.Path(sys.argv[2]);items=[]
# All are our own generated output; move large originals into scratch archive workspace, retain exact bytes.
for f in [P/'mersenne-E3.json',P/'mersenne-START.json',P/'fermat-native.jsonl.gz',P/'polignac-native.jsonl.gz']:
    b=f.read_bytes();rawsha=hashlib.sha256(b).hexdigest()
    z=lzma.compress(b,preset=6);s=base64.b64encode(z).decode();parts=[]
    for i in range(0,len(s),96000):
        name=f.name+f'.{i//96000:03d}.xz.b64';(P/name).write_text(s[i:i+96000]);parts.append(name)
    assert lzma.decompress(base64.b64decode(''.join((P/p).read_text()for p in parts)))==b
    items.append({'file':f.name,'raw_bytes':len(b),'raw_sha256':rawsha,'xz_bytes':len(z),'xz_sha256':hashlib.sha256(z).hexdigest(),'parts':parts})
    f.rename(Q/f.name)
for file in [Q/'MODEL.jsonl',Q/'MODEL-COMPACT.jsonl']:
    b=file.read_bytes();parts=[];chunk=b''
    for l in b.splitlines(keepends=True):
        if len(chunk)+len(l)>96000:
            name=file.stem+f'-{len(parts):02d}.jsonl';(P/name).write_bytes(chunk);parts.append(name);chunk=b''
        chunk+=l
    if chunk:
        name=file.stem+f'-{len(parts):02d}.jsonl';(P/name).write_bytes(chunk);parts.append(name)
    assert b==b''.join((P/p).read_bytes()for p in parts)
    items.append({'file':file.name,'raw_bytes':len(b),'raw_sha256':hashlib.sha256(b).hexdigest(),'parts':parts,'encoding':'plain concatenation'})
for nm in ('native','native-compact','native-egs'):
    b=b''.join(p.read_bytes()for p in sorted((Q/nm).glob('*.jsonl'),key=lambda p:int(p.stem.split('-')[-1])))
    parts=[];chunk=b''
    for l in b.splitlines(keepends=True):
        if len(chunk)+len(l)>96000:
            name=f'{nm.upper()}-{len(parts):02d}.jsonl';(P/name).write_bytes(chunk);parts.append(name);chunk=b''
        chunk+=l
    if chunk:
        name=f'{nm.upper()}-{len(parts):02d}.jsonl';(P/name).write_bytes(chunk);parts.append(name)
    assert b==b''.join((P/p).read_bytes()for p in parts)
    items.append({'file':nm+'.jsonl','raw_bytes':len(b),'raw_sha256':hashlib.sha256(b).hexdigest(),'parts':parts,'encoding':'plain concatenation'})
(P/'ARCHIVES.json').write_text(json.dumps(items,indent=1)+'\n')
print(len(items))
