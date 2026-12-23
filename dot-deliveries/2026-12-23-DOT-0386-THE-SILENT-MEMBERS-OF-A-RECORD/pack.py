"""Lossless evidence packing. No private paths or executable payloads."""
import sys,pathlib,glob,lzma,base64,json,hashlib
D=pathlib.Path(sys.argv[1]);R=pathlib.Path(sys.argv[2]);S=pathlib.Path(sys.argv[3])
groups={'raw':sorted(R.glob('raw-*.xz'),key=lambda p:int(p.stem.split('-')[-1])),
        'v1-rows':sorted(R.glob('rows-*.jsonl'),key=lambda p:int(p.stem.split('-')[-1])),
        'plan':[S/'plan.xz'],'source-candidates':[S/'source-inventory.json']}
out=[]
for k,ps in groups.items():
 t=S/(k+'.pack.xz');n=0;h=hashlib.sha256()
 with lzma.open(t,'wb',preset=6) as z:
  for p in ps:
   f=lzma.open(p,'rb') if p.suffix=='.xz' else p.open('rb')
   with f:
    for b in iter(lambda:f.read(1<<20),b''):h.update(b);n+=len(b);z.write(b)
 a=t.read_bytes();text=base64.b64encode(a).decode();parts=[]
 for i in range(0,len(text),96000):
  name=f'{k}-{i//96000:03d}.xz.b64';(D/name).write_text(text[i:i+96000]);parts.append(name)
 # verify packed expansion without writing raw large files.
 r=hashlib.sha256();l=0
 with lzma.open(t,'rb') as z:
  for b in iter(lambda:z.read(1<<20),b''):r.update(b);l+=len(b)
 assert r.hexdigest()==h.hexdigest() and l==n
 out.append({'kind':k,'raw_bytes':n,'raw_sha256':h.hexdigest(),'xz_bytes':len(a),'xz_sha256':hashlib.sha256(a).hexdigest(),'parts':parts})
(D/'ARCHIVES.json').write_text(json.dumps(out,indent=1)+'\n')
