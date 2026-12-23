"""Frozen dual model/checker panel; no native output read."""
import time,json,pathlib,sys,collections,copy
from guard_io import *
from campaign import offer,pairing,invalid_controls
from proposer import build_a,build_b
import checker_a,checker_b,kernel_a as A,kernel_b as B
def make(fn,raw):
 try:return fn(raw),None
 except (A.Unknown,B.Unknown,Cap,MemoryError,RecursionError) as e:return None,"UNKNOWN:"+str(e)
 except (Refused,KeyError,TypeError,ValueError,IndexError,AttributeError) as e:return None,"REFUSED:"+str(e)
def one(raw,doc):
 c1,e1=make(build_a,raw);c2,e2=make(build_b,raw)
 m=B.run(doc);ans={"model":[m[0],m[1],m[2]]}
 for tag,c,e in (("a",c1,e1),("b",c2,e2)):
  if not c:ans[tag]={"problem":e};continue
  r1=checker_a.verify(raw,c);r2=checker_b.verify(raw,c)
  ans[tag]={"bounds":c["bounds"],"cert_sha":sha(compact(c)),"rows":len(c["table"]),"check_a":r1,"check_b":r2}
 return ans
def main():
 t=time.monotonic()
 with open("MODEL.jsonl","x") as f:
  for i in range(10000):
   if time.monotonic()-t>=180:
    f.write(compact({"i":i,"problem":"model-active-cap"}).decode());continue
   kind,doc,raw=offer(i)
   try:r=one(raw,doc)
   except (A.Unknown,B.Unknown,Cap,MemoryError,RecursionError,OverflowError) as e:r={"problem":type(e).__name__+":"+str(e)}
   r.update(i=i,shape=kind,sha=sha(raw),bytes=len(raw))
   f.write(compact(r).decode())
   if i%500==499:print(i+1, "active seconds",time.monotonic()-t,flush=True);f.flush()
 print("model seconds",time.monotonic()-t,flush=True)
if __name__=="__main__":main()
