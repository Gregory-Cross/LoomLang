"""Deterministic public program archive with exact original and repair inputs."""
from pathlib import Path as P
import tarfile,io,gzip,base64,hashlib,sys
work,out=map(P,sys.argv[1:]);b=io.BytesIO()
with tarfile.open(fileobj=b,mode='w') as t:
    for name in ('panel','panel-r1','panel-select'):
        for p in sorted((work/name).glob('*.json')):
            data=p.read_bytes();i=tarfile.TarInfo(name+'/'+p.name);i.size=len(data);i.mtime=0;i.mode=0o644
            t.addfile(i,io.BytesIO(data))
raw=b.getvalue();z=gzip.compress(raw,mtime=0);e=base64.b64encode(z)
for i in range(0,len(e),120000):
    (out/('PROGRAMS.tar.gz.b64.'+str(i//120000).zfill(3))).write_bytes(e[i:i+120000]+b'\n')
(out/'PROGRAMS-REPLAY.txt').write_text('Concatenate base64 parts lexically, strip newlines, base64 decode then gzip decompress; unpack tar in new scratch. Original, syntax-repaired and execution-only observer panels separate.\nTar SHA256 '+hashlib.sha256(raw).hexdigest()+'\nGzip SHA256 '+hashlib.sha256(z).hexdigest()+'\nTar bytes '+str(len(raw))+'\nGzip bytes '+str(len(z))+'\n')
print(len(raw),len(z),len(e))
