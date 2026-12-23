import hashlib,json,pathlib,sys,traceback
p=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(pathlib.Path(sys.argv[2]).resolve()))
import a1_emit,calls
def pin(profile=None):return hashlib.sha256(("TEST ONLY "+a1_emit.edition_name(profile)).encode()).hexdigest()
a1_emit.edition=pin;calls.edition=pin
def wire(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def out(f):
 try:
  z=f();return dict(status='OK',parts=[dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()) for b in [*z[:-1],wire(z[-1])]])
 except Exception as e:
  q=traceback.extract_tb(e.__traceback__)[-1]
  return dict(status=type(e).__name__,reason=str(e),place=pathlib.Path(q.filename).name+':'+str(q.lineno))
lo,hi=map(int,sys.argv[3:5])
for i,l in enumerate(p.open()):
 if i<lo:continue
 if i>=hi:break
 x=json.loads(l);raw=bytes.fromhex(x.pop('raw_hex'));assert hashlib.sha256(raw).hexdigest()==x['sha256']
 for obs in ('ordinary','linked-exact'):x['prepare-'+obs]=out(lambda:a1_emit.prepare(raw,obs))
 for mode in ('production','development'):x['emit-'+mode]=out(lambda:a1_emit.emit(raw,mode))
 print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
