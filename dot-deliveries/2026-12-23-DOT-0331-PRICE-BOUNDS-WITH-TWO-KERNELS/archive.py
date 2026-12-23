"""Deterministic gzip+base64 text chunks. Each line of source is preserved exactly."""
import pathlib,gzip,base64,json,hashlib
P=pathlib.Path
def h(b):return hashlib.sha256(b).hexdigest()
def pack(name):
 p=P(name);raw=p.read_bytes();lines=raw.splitlines(keepends=True);d=P("archives");d.mkdir(exist_ok=True)
 files=[]
 for start in range(0,len(lines),500):
  z=b"".join(lines[start:start+500]);b=base64.b64encode(gzip.compress(z,mtime=0))+b"\n"
  assert len(b)<=120000
  path=d/(p.stem+f"-{start//500:03d}.gz.b64");path.write_bytes(b)
  files.append(dict(path=path.as_posix(),sha256=h(b),decoded_sha256=h(z),decoded_bytes=len(z),rows=len(lines[start:start+500])))
 return dict(name=name,sha256=h(raw),bytes=len(raw),rows=len(lines),chunks=files)
def verify(m,write=False):
 for k in m:
  z=b""
  for p in k["chunks"]:
   b=P(p["path"]).read_bytes();assert h(b)==p["sha256"]
   a=gzip.decompress(base64.b64decode(b));assert len(a)==p["decoded_bytes"] and h(a)==p["decoded_sha256"] and len(a.splitlines())==p["rows"]
   z+=a
  assert len(z)==k["bytes"] and len(z.splitlines())==k["rows"] and h(z)==k["sha256"]
  if write:P(k["name"]).open("xb").write(z)
  print(k["name"],k["rows"],k["bytes"],k["sha256"])
if __name__=="__main__":
 import sys
 if sys.argv[1]=="pack":
  m=[pack("MODEL.jsonl"),pack("NATIVE.jsonl")];P("ARCHIVES.json").write_text(json.dumps(m,indent=2)+"\n");verify(m)
 else:verify(json.loads(P("ARCHIVES.json").read_bytes()),sys.argv[1]=="unpack")
