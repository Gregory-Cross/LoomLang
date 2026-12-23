"""Pack or unpack lossless prior captured JSONL streams; no absolute paths."""
import pathlib,sys,lzma,base64,json,hashlib,glob
D=pathlib.Path(sys.argv[2]);mode=sys.argv[1]
if mode=='pack':
    R=pathlib.Path(sys.argv[3]);tmp=pathlib.Path(sys.argv[4])
    rows=[]
    for kind in ('raw','counts','plan'):
        dst=tmp/(kind+'.jsonl.xz')
        size=0;dig=hashlib.sha256()
        files=sorted(R.glob(kind+'-*.xz' if kind=='raw' else kind+'-*.jsonl' if kind=='counts' else 'plan.jsonl.xz'),key=lambda p:int(p.stem.split('-')[-1]) if kind!='plan' else 0)
        with lzma.open(dst,'wb',preset=6) as out:
            for file in files:
                o=lzma.open(file,'rb') if file.suffix=='.xz' else file.open('rb')
                with o:
                    for chunk in iter(lambda:o.read(1<<20),b''):size+=len(chunk);dig.update(chunk);out.write(chunk)
        data=dst.read_bytes();b64=base64.b64encode(data).decode();parts=[]
        for i in range(0,len(b64),96000):
            name=f'{kind}-{i//96000:03d}.xz.b64';(D/name).write_text(b64[i:i+96000]);parts.append(name)
        rows.append(dict(kind=kind,bytes=size,sha256=dig.hexdigest(),compressed_bytes=len(data),compressed_sha256=hashlib.sha256(data).hexdigest(),parts=parts))
    (D/'ARCHIVES.json').write_text(json.dumps(rows,indent=2)+'\n')
elif mode=='unpack':
    O=pathlib.Path(sys.argv[3]);O.mkdir(exist_ok=True)
    for a in json.loads((D/'ARCHIVES.json').read_text()):
        b=base64.b64decode(''.join((D/p).read_text() for p in a['parts']));assert len(b)==a['compressed_bytes'] and hashlib.sha256(b).hexdigest()==a['compressed_sha256']
        # Stream replay: raw may be hundreds of MB. Do not expand in RAM.
        import io
        h=hashlib.sha256();n=0
        with lzma.LZMAFile(io.BytesIO(b),'rb') as f,(O/(a['kind']+'.jsonl')).open('wb') as g:
            for x in iter(lambda:f.read(1<<20),b''):h.update(x);n+=len(x);g.write(x)
        assert n==a['bytes'] and h.hexdigest()==a['sha256']
else:raise ValueError(mode)
