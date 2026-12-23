import pathlib,sys,hashlib,json,lzma,base64
q=pathlib.Path(sys.argv[1]);d=q/'delivery';m=[]
def pack(p,name):
 raw=p.read_bytes();z=base64.b64encode(lzma.compress(raw,preset=6));parts=[]
 for i in range(0,len(z),96000):
  n=f'{name}-{i//96000:03}.xz.b64';(d/n).write_bytes(z[i:i+96000]);parts.append(n)
 m.append(dict(name=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),parts=parts,base64_bytes=len(z)))
for f in ('panel','families','branches'):pack(q/'draw'/(f+'.jsonl'),'input-'+f)
for f in ('draw-runs','draw-lexical','draw-continuation','timing','branch-controls'):pack(q/(f+'.jsonl'),f)
# independent reader exact suite result ledgers compressed separately as an aggregate stream
r=q.parent/'q0378-reader';p=q/'reader-ledger.jsonl'
with p.open('wb')as f:
 for n in sorted(r.glob('*-runs.jsonl')):
  for line in n.read_bytes().splitlines():f.write(json.dumps({'suite_file':n.name,'record':json.loads(line)},ensure_ascii=False,separators=(',',':')).encode()+b'\n')
pack(p,'reader-ledger')
(d/'ARCHIVES.json').write_text(json.dumps(m,indent=2)+'\n')
