"""Lossless UTF-8 gzip/base64 transport; archive path entries are relative."""
import pathlib,json,hashlib,gzip,base64,sys
d=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def pack(paths,name):
 entries=[]
 for p in paths:
  raw=p.read_bytes();raw.decode('utf8');entries.append({'path':p.relative_to(d).as_posix(),'bytes':len(raw),'sha256':sha(raw),'data':base64.b64encode(raw).decode()})
 raw=json.dumps(entries,separators=(',',':')).encode();z=gzip.compress(raw,mtime=0);enc=base64.b64encode(z).decode()
 parts=[]
 for i in range(0,len(enc),100000):
  p=d/f'{name}-{i//100000:03}.gz.b64';s=(enc[i:i+100000]+'\n').encode();p.write_bytes(s)
  parts.append({'path':p.name,'bytes':len(s),'sha256':sha(s)})
 m={'raw_bytes':len(raw),'raw_sha256':sha(raw),'gzip_sha256':sha(z),'parts':parts,'entries':[{k:v for k,v in e.items()if k!='data'}for e in entries]}
 (d/f'{name}.json').write_text(json.dumps(m,indent=2)+'\n')
 recovered=unpack(m)
 assert recovered=={p.relative_to(d).as_posix():p.read_bytes() for p in paths}
 for p in paths:p.unlink()
 print(name,len(entries),'raw',len(raw),'shards',len(parts),'exact')
def unpack(m):
 arr=[]
 for p in m['parts']:
  b=(d/p['path']).read_bytes();assert len(b)==p['bytes']and sha(b)==p['sha256'];arr.append(b)
 z=base64.b64decode(b''.join(arr));assert sha(z)==m['gzip_sha256'];raw=gzip.decompress(z);assert len(raw)==m['raw_bytes']and sha(raw)==m['raw_sha256']
 out={}
 es=json.loads(raw);assert len(es)==len(m['entries'])
 for e,f in zip(es,m['entries']):
  assert {k:v for k,v in e.items()if k!='data'}==f
  path=pathlib.PurePosixPath(e['path']);assert not path.is_absolute()and '..' not in path.parts
  b=base64.b64decode(e['data']);assert len(b)==e['bytes']and sha(b)==e['sha256'];b.decode('utf8');out[e['path']]=b
 return out
if __name__=='__main__':
 if len(sys.argv)==2 and sys.argv[1]=='pack':
  pack(sorted((d/'records').glob('*.jsonl')),'RECORDS-ARCHIVE');pack([d/'RUNS.jsonl'],'RUNS-ARCHIVE')
 else:
  target=pathlib.Path(sys.argv[1]);target.mkdir(exist_ok=False)
  for name in ('RECORDS-ARCHIVE','RUNS-ARCHIVE'):
   for p,b in unpack(json.loads((d/(name+'.json')).read_text())).items():
    f=target/p;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
