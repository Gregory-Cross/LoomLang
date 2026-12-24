"""Independent byte round-trip each line in three designs; streaming gzip counts."""
import sys,json,gzip,zlib,hashlib,resource,io,pathlib,time,collections
from codec import Codec,MAX,RULES,canon
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
class Stats:
 def __init__(self):self.n=0;self.gz=0;self.h=hashlib.sha256();self.z=zlib.compressobj(6,zlib.DEFLATED,31)
 def add(self,b):
  self.n+=len(b);self.h.update(b);self.gz+=len(self.z.compress(b))
 def finish(self):
  self.gz+=len(self.z.flush());return dict(bytes=self.n,gzip_bytes=self.gz,sha256=self.h.hexdigest())
def measure(stream):
 t=time.monotonic();s=[Stats() for _ in range(4)];e=[Codec(i) for i in (1,2,3)];d=[Codec(i) for i in (1,2,3)];n=events=0
 while raw:=stream.readline(MAX+1):
  n+=1;s[0].add(raw)
  # event denominator from original parsed record only, never reconstructed guess
  r=canon(raw);events+=int(isinstance(r,dict) and r.get('kind')=='private-event')
  for i in range(3):
   light=e[i].encode(raw);full=d[i].decode(light)
   if full!=raw:raise AssertionError('roundtrip differs at line '+str(n)+' design '+str(i+1))
   s[i+1].add(light)
 return dict(lines=n,events=events,forms=[x.finish() for x in s],omission_counts=[dict(zip((k for k,_ in RULES),x.omitted)) for x in e],raw_fallback=[x.raw for x in e],seconds=time.monotonic()-t,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':
 with gzip.open(sys.argv[1],'rt') as f:
  for line in f:
   name,obs,record=json.loads(line)
   print(json.dumps(dict(document=name,observer=obs,**measure(io.BytesIO(record.encode())))),flush=True)
