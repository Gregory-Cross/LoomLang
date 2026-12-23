import pathlib,hashlib,gzip,base64,json
d=pathlib.Path(__file__).resolve().parent
rows=[]
for n in ('STARTS.jsonl','PLANT.jsonl'):
 f=d/n;b=f.read_bytes();g=gzip.compress(b,mtime=0);s=base64.b64encode(g)+b'\n';out=d/(n+'.gz.b64');out.write_bytes(s);assert gzip.decompress(base64.b64decode(out.read_bytes()))==b
 rows.append(dict(path=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),packed=out.name,packed_bytes=len(s),packed_sha256=hashlib.sha256(s).hexdigest()))
(d/'ARCHIVES.json').write_text(json.dumps(rows,indent=2)+'\n')
