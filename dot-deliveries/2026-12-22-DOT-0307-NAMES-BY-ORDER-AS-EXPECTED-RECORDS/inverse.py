"""Independent old content-key reconstruction from fresh record + start document."""
import sys,json
from names import *
def inverse(raw,doc):
 rows=readwhole(raw,doc)
 if rows[0]["kind"]=="pre-entry":return raw
 durable,aliases,_=seeds(doc);next_old=1;next_fresh=1;out=[]
 for row in rows:
  s,p=stage(row);r=clone(row)
  # Every successful constructing row has a fresh name at its Stage/publication.
  # Crucially length/select may reuse an existing fresh name, so recognize event+route, not shape alone.
  constructing=bool(s and p and commit_id(row) and (
    row.get("event") in ("tuple","case") or
    row.get("event") in ("add","sub") and "natural" in s or
    row.get("event")=="compare" and s.get("header",{}).get("kind")=="case" or
    row.get("event")=="length" and s.get("route")=="tuple" and "arity" in s))
  hit=None
  if constructing:
   if s["reference"]!=form(next_fresh) or p["reference"]!=s["reference"]:raise ValueError("nonconsecutive formation")
   old_stage=clone(s)
   for path,n in list(namepaths(s)):
    if path==("reference",):continue
    if key(n) in aliases:put(old_stage,path,aliases[key(n)])
   k=fkey(old_stage)
   hit=k in durable
   if not hit:durable[k]=form(next_old);next_old+=1
   aliases[key(s["reference"])]=durable[k];next_fresh+=1
  for path,n in list(namepaths(row)):
   if key(n) not in aliases:raise ValueError("fresh reference not yet introduced "+key(n))
   put(r,path,aliases[key(n)])
  if constructing:
   ss,pp=stage(r);ss["interned"]=hit;pp["interned"]=hit
  out.append(r)
 return canonical_bytes(out)
if __name__=="__main__":
 raw=open(sys.argv[1],"rb").read();doc=json.load(open(sys.argv[2]));sys.stdout.buffer.write(inverse(raw,doc))
