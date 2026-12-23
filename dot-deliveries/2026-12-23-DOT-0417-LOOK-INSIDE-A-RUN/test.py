import base64,gzip,hashlib,io,json,os, pathlib,subprocess,sys,tarfile,time
p=pathlib.Path(__file__).resolve().parent
src=pathlib.Path(sys.argv[1]); a=json.loads((src/'ARCHIVE.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
class Num(str):pass
def pairs(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError("duplicate")
  d[k]=v
 return d
def typed(x):
 if isinstance(x,Num):return ["n",str(x)]
 if x is None:return ["null"]
 if type(x)==bool:return ["boolean",x]
 if type(x)==str:
  x.encode("utf-8")
  return ["string",x]
 if type(x)==list:return ["a",list(map(typed,x))]
 return ["o",[[k,typed(x[k])] for k in sorted(x,key=lambda s:s.encode("utf-16-be"))]]
def expect(line):
 try:
  x=json.loads(line,parse_int=Num,parse_float=Num,object_pairs_hook=pairs,parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
  return sha(json.dumps(typed(x),ensure_ascii=False,separators=(",",":")).encode())
 except (ValueError,UnicodeError):return "REFUSED"
def compare(rows):
 inp=b"\n".join(rows)+b"\n"
 run=subprocess.run(["node","--jitless","--single-threaded","--max-old-space-size=256",str(p/'test-node.js')],input=inp,capture_output=True,timeout=60)
 if run.returncode:raise RuntimeError(run.stderr.decode()[:2000])
 got=run.stdout.decode().splitlines();assert len(got)==len(rows)
 bad=[]
 for i,(row,actual) in enumerate(zip(rows,got)):
  wanted=expect(row)
  if not(actual==wanted or wanted=="REFUSED" and actual.startswith("REFUSED")):bad.append((i,sha(row),wanted,actual))
 return bad
total=0;fails=0
for group in a:
 comp=base64.b64decode(''.join((src/x).read_text() for x in group["chunks"]));assert sha(comp)==group["gzip_sha256"]
 raw=gzip.decompress(comp);assert sha(raw)==group["raw_sha256"]
 t=tarfile.open(fileobj=io.BytesIO(raw))
 for f in group['files']:
  b=t.extractfile(f["path"]).read();assert len(b)==f["bytes"] and sha(b)==f["sha256"]
  if not f["path"].endswith(".jsonl"):continue
  rows=b.splitlines();bad=compare(rows);total+=len(rows);fails+=len(bad)
  print(f["path"],len(rows),len(bad),sha(b),flush=True)
  for x in bad:print("DIFF",x)
print("ACTUAL_TOTAL",total,"DIFFERENCES",fails)
control=[b'{"a":123456789012345678901234567890,"b":1.00e-70}', '{"name":"λ🚀 <b>text</b>"}'.encode(),b'{"name":"'+b'x'*1000000+b'"}',b'{"a":1,"a":2}',b'{"a":',b'{"n":01}',b'{"x":"\\ud800"}',b'{"__proto__":{"name":"data"},"constructor":0}']
bad=compare(control);print("CONTROLS",len(control),"DIFFERENCES",bad)
assert not bad and not fails
