"""Lossless archive for delivered evidence; verify base64 chunks by hash."""
import pathlib,sys,json,hashlib,lzma,base64
q=pathlib.Path(sys.argv[1]);d=q/'delivery';mode=sys.argv[2]
m=d/'ARCHIVES.json';entries=json.loads(m.read_text()) if m.exists() else []
def pack(p,name):
 raw=p.read_bytes();z=lzma.compress(raw,preset=6);b=base64.b64encode(z);parts=[]
 for i in range(0,len(b),96000):
  n=f'{name}-{i//96000:03}.xz.b64';(d/n).write_bytes(b[i:i+96000]);parts.append(n)
 assert lzma.decompress(base64.b64decode(b''.join((d/n).read_bytes()for n in parts)))==raw
 entries.append({'name':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'parts':parts,'base64_bytes':len(b)})
if mode=='initial':
 for n in ('library','checkers','break-even'):pack(q/(n+'.jsonl'),n)
 for n in ('program.ml','PROGRAM-INPUT.md','run.py'):
  p=q/'build-draft/reference/ocaml'/('src/'+n if n=='program.ml' else n);pack(p,'postimage-'+n)
 for n in ('OLD','NEW'):
  p=q.parent/'q0373-reader'/(n+'-START-native.jsonl');pack(p,'reader-'+n.lower()+'-records.jsonl')
elif mode=='native':
 for p in sorted(q.glob('native-*.jsonl')):pack(p,p.stem)
 for p in sorted(q.glob('primitive*.jsonl')):pack(p,p.stem+'-record-summary')
 for p in sorted((q/'native-samples').glob('*.out')):pack(p,'sample-'+p.stem)
 for p in sorted((q/'native-samples').glob('*.input')):pack(p,'sample-'+p.stem+'-input')
(m).write_text(json.dumps(entries,indent=2)+'\n')
