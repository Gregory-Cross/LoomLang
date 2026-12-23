import pathlib,json,hashlib,base64,tarfile,io,gzip,lzma
P=pathlib.Path(__file__).resolve().parent;R=P.parent;S=R/'samples'
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
# Each sample stores exactly first or last 100 lines; no full large records.
rows=[]
for file in ('RUNS.jsonl','LARGER-RUNS.jsonl'):
 if (P/file).exists():rows.extend(map(json.loads,(P/file).open()))
if (P/'PROFILE-RUN.json').exists():rows.append(json.loads((P/'PROFILE-RUN.json').read_bytes()))
member=[];out=io.BytesIO()
with tarfile.open(fileobj=out,mode='w')as t:
 for r in rows:
  for tag,b in r['sample'].items():
   z=(S/b['name']).read_bytes();raw=gzip.decompress(z)
   assert len(raw)==b['bytes'] and sha(raw)==b['sha256'] and len(raw.splitlines())==b['lines']
   if r.get('status')=='MATCH' and raw:assert raw.endswith(b'\n')
   info=tarfile.TarInfo(b['name'].removesuffix('.gz')+'.jsonl');info.size=len(raw);info.mtime=0;info.mode=0o644;t.addfile(info,io.BytesIO(raw))
   member.append(dict(key=r['key'],position=tag,path=info.name,**b,temporary_gzip_bytes=len(z),temporary_gzip_sha256=sha(z)))
b=out.getvalue();packed=lzma.compress(b,preset=6);c=base64.b64encode(packed);parts=[]
for i in range(0,len(c),80000):
 p=P/f'SAMPLES-{i//80000:03}.tar.xz.b64';p.write_bytes(c[i:i+80000]);parts.append({'path':p.name,'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size})
assert lzma.decompress(base64.b64decode(b''.join((P/x['path']).read_bytes()for x in parts)))==b
(P/'SAMPLE-ARCHIVE.json').write_bytes(enc({'format':'concatenate base64 parts, decode xz, decompress to tar containing raw JSONL members','tar_sha256':sha(b),'tar_bytes':len(b),'xz_sha256':sha(packed),'xz_bytes':len(packed),'members':member,'parts':parts}))
print('runs',len(rows),'members',len(member),'parts',len(parts),'tar bytes',len(b))
