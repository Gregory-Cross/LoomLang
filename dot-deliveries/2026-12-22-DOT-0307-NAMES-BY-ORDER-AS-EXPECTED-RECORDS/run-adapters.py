"""Replay actual records through both adapters; count, never repair raw bytes."""
import argparse,collections,hashlib,json,pathlib,sys
from forward import forward
from inverse import inverse
from names import readwhole,enc
P=pathlib.Path; sha=lambda b:hashlib.sha256(b).hexdigest()
args=argparse.ArgumentParser();args.add_argument("q");args.add_argument("out");args.add_argument("--provisional",action="store_true");a=args.parse_args()
q=P(a.q);out=P(a.out);out.mkdir(exist_ok=True)
summary=collections.Counter();errors=collections.Counter()
with (out/"results.jsonl").open("w") as w:
 for l in (q/"capture-index.jsonl").open():
  r=json.loads(l);name=r["id"];raw=(q/"raw"/(name+".stdout")).read_bytes();diag=(q/"raw"/(name+".stderr")).read_bytes();document=(q/"raw"/(name[:4]+".input")).read_bytes()
  assert sha(raw)==r["stdout_sha256"] and sha(diag)==r["stderr_sha256"] and sha(document)==r["input_sha256"]
  d=json.loads(document);z=dict(r)
  try:
   if r["incomplete"] or r["exit"]!=0:
    z.update(status="diagnostic",diagnostic=diag.decode(errors="replace")[:500])
   else:
    b,stats=forward(raw,d,provisional=a.provisional)
    rebuilt=inverse(b,d)
    z.update(stats,new_sha256=sha(b),inverse_sha256=sha(rebuilt),status=("roundtrip" if rebuilt==raw and not stats["ambiguities"] else "conditional" if rebuilt==raw else "inverse-difference"))
    (out/(name+".new")).write_bytes(b)
    if rebuilt!=raw:(out/(name+".inverse")).write_bytes(rebuilt)
  except Exception as e:
   z.update(status="refused",reason=type(e).__name__+": "+str(e)[:800])
   errors[(r["group"],z["reason"].split(":")[0:2][0],str(e).split(" at ")[0][:160])]+=1
  summary[(r["group"],z["status"])]+=1
  if z.get("formation_count") is not None:summary[(r["group"],"formations")]+=z["formation_count"];summary[(r["group"],"changed-formation-names")]+=z["name_differences"]
  w.write(enc(z)+"\n")
print("COUNTS",sorted(summary.items()));print("ERRORS",errors.most_common(30))
