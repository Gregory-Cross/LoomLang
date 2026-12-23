"""Conditional certificate CLI, hard framed inputs; no compiler or evaluator.
Usage: certify.py make-a|make-b|check-a|check-b document certificate
"""
import sys,resource,pathlib
from guard_io import *
from proposer import build_a,build_b
import checker_a,checker_b,kernel_a,kernel_b,dual,json
def main():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 cmd,doc,cert=sys.argv[1:]; c=None
 try:raw=pathlib.Path(doc).open("rb").read(LIMIT_BYTES+1)
 except OSError as e:print("REFUSED",str(e));return 2
 try:
  if cmd in ("make-a","make-b"):
   method=build_a if cmd=="make-a" else build_b
   checker=checker_a if cmd=="make-a" else checker_b
   c=method(raw)
   st,msg,_=dual.verify(raw,c,"A" if cmd=="make-a" else "B")
   if st=="CONDITIONAL":
    encoded=compact(c)
    with pathlib.Path(cert).open("xb") as out:out.write(encoded)
  elif cmd in ("check-a","check-b"):
   c=loads(pathlib.Path(cert).open("rb").read(LIMIT_BYTES+1));st,msg,_=dual.verify(raw,c,"A" if cmd=="check-a" else "B")
  else:raise Refused("command")
 except (Cap,kernel_a.Unknown,kernel_b.Unknown,MemoryError,RecursionError) as e:st,msg="UNKNOWN",str(e)
 except (Refused,ValueError,TypeError,KeyError,IndexError,OSError) as e:st,msg="REFUSED",str(e)
 print(st,msg)
 if st=="CONDITIONAL":
  print("BOUNDS",json.dumps(c["bounds"],separators=(",",":")))
  print("PREMISE: establish actual reference-reader admission of these exact document bytes and edition execution; normalized subset check is not full admission.")
 return {"CONDITIONAL":0,"REFUSED":2,"UNKNOWN":3}[st]
if __name__=="__main__":raise SystemExit(main())
