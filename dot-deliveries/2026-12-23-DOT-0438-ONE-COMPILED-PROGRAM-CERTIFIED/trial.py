"""Writer is isolated from the independent checker. Conditional edition lookup only."""
import pathlib,sys,json,hashlib,importlib.util,collections
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parent/"inputs"
sys.path.insert(0,str(ROOT/"compiler/m2/machine"))
import a1_emit,calls
# This replaces only a missing external precondition; not actual edition validation.
def edition_assumption(profile=None):
 assert profile in (None,"a3a-pair")
 return "2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17"
a1_emit.edition=calls.edition=edition_assumption
import checker
def raw(d):return(json.dumps(d,separators=(",",":"))+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 rows=[];outdir=HERE/"EXAMPLES";outdir.mkdir(exist_ok=True)
 for row in (HERE/"DOCS.jsonl").read_bytes().splitlines():
  d=json.loads(row);key=d["start"]
  try:c,meta=a1_emit.emit(raw(d),"production");ok,why=checker.check(d,c)
  except (ValueError,AssertionError,KeyError,TypeError,IndexError)as ex:
   rows.append({"id":key,"emit":"ERROR","reason":type(ex).__name__+": "+str(ex)});continue
  rows.append(dict(id=key,emit="OK",accepted=ok,why=why,bytes=len(c),sha256=sha(c),subject=meta["subject"]))
  if not key.startswith("draw"):
   (outdir/(key+".json")).write_bytes(raw(d));(outdir/(key+".c")).write_bytes(c)
   (outdir/(key+".meta.json")).write_text(json.dumps(meta,indent=2)+"\n")
 (HERE/"TRIAL.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n"for r in rows))
 print("rows",len(rows),"emit",collections.Counter(r['emit']for r in rows),"accepted",sum(r.get('accepted',False)for r in rows))
 print("fail samples",[r for r in rows if not r.get('accepted',False)][:6])
if __name__=="__main__":main()
