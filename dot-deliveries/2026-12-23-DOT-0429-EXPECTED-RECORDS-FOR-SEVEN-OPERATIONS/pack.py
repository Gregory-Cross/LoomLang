import gzip,base64,json,hashlib,pathlib,sys,lzma
def canon(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(x):return hashlib.sha256(x).hexdigest()
p=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
d=[json.loads(l) for l in (p/'starts.jsonl').open()];r=[json.loads(l) for l in (p/'records.jsonl').open()]
assert len(d)==2000 and len(r)==8000
mapd={x['start']:sha(canon(x)) for x in d}
assert len(mapd)==2000
keys=set()
for row in r:
 k=(row['start'],row['policy'],row['observer']);assert k not in keys;keys.add(k)
 assert row['document_sha256']==mapd[row['start']]
 b=b''.join(canon(z) for z in row['records'])
 assert sha(b)==row['sha256'] and len(b)==row['bytes']
data=canon(dict(starts=d,records=r,starts_sha256=sha(canon(d)),records_sha256=sha(canon(r))))
z=lzma.compress(data,preset=6)
out.write_text(base64.b64encode(z).decode()+'\n')
print(json.dumps(dict(starts=len(d),records=len(r),raw_bytes=len(data),raw_sha256=sha(data),packed_bytes=out.stat().st_size,packed_sha256=sha(out.read_bytes()))))
