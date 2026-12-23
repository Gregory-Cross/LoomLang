"""Seal ordinary test result logs losslessly; no private input content."""
import base64,gzip,hashlib,json,pathlib,sys
p=pathlib.Path(sys.argv[1]);d=pathlib.Path(__file__).parent
h=lambda b:hashlib.sha256(b).hexdigest()
entries=[]
for name in ['old.jsonl','new-r0.jsonl','new.jsonl','compare-r0.log','compare.log','reasons.log']:
 raw=(p/name).read_bytes();raw.decode('utf8')
 for bad in [b'/workspace/scratch/',b'/home/agent',b'C:/Users/',b'C:\\Users\\',b'owner-record-']:
  assert bad not in raw
 comp=gzip.compress(raw,mtime=0);enc=base64.b64encode(comp).decode();names=[]
 for i,j in enumerate(range(0,len(enc),96000)):
  out=d/(name+f'.{i:02d}.gz.b64');out.write_text(enc[j:j+96000]+'\n');names.append(out.name)
 rebuilt=base64.b64decode(''.join((d/n).read_text() for n in names))
 assert rebuilt==comp and gzip.decompress(rebuilt)==raw
 entries.append(dict(file=name,bytes=len(raw),sha256=h(raw),gzip_sha256=h(comp),chunks=names))
 print(name,len(raw),len(comp),h(raw),"PASS")
(d/'ARCHIVES.json').write_text(json.dumps(entries,indent=2)+'\n')
