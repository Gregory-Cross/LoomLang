"""Actual reference on frozen ordinary graphs only; hash public aggregate, discard all raw event bodies."""
import pathlib,json,hashlib,sys,subprocess,time,tempfile
D=pathlib.Path(__file__).parent;T=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(pathlib.Path(sys.argv[2])/'inputs/examples'))
import run
Q=pathlib.Path(sys.argv[2])/'inputs';exe=str(T/'native/ref-build/evaluator');lock=sys.argv[3]
pred={r['id']:r for r in json.loads((D/(sys.argv[5] if len(sys.argv)>5 else 'MODEL.json')).read_text())}
def make(row,grant):
 num=row['number'];base=next((Q/'examples').glob(num+'-*'));p=json.loads((base/'program.json').read_text())
 d,_,_=run.make_start(p,{'08':'prime','10':'pell','12':'polynomial'}[num],dict(data=row['data'],grant=dict(W=grant[0],C=grant[1])))
 # final draft supports ordinary a4-pair; the code uses E3 subset only
 # unchanged base a3b-pair
 return d
def exec_one(row,grant):
 d=make(row,grant);raw=json.dumps(d,separators=(',',':')).encode();h=hashlib.sha256();n=lines=0;paid=[0,0];last=None;t=time.monotonic();reason=None
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err:
  inp.write(raw);inp.seek(0)
  cmd=['flock','-w','180',lock,'bash','-c','ulimit -v 4194304; exec timeout 60 "$@"','_',exe,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))]
  p=subprocess.Popen(cmd,stdin=inp,stdout=subprocess.PIPE,stderr=err)
  while True:
   b=p.stdout.readline((8<<20)+1)
   if not b:break
   n+=len(b);h.update(b);lines+=1
   if n>512<<20 or len(b)>8<<20:reason='cap';p.stdout.close();break
   x=json.loads(b);last=x
   if x.get('kind')=='private-event':
    paid=[a+b for a,b in zip(paid,x['event_debit'])]
    if paid!=x.get('committed_pair'):reason='aggregate mismatch'
  rc=p.wait();err.seek(0);es=err.read(8192)
 out=last.get('projection',{}) if last else {}
 return dict(number=row['number'],id=row['id'],grant=grant,paid=paid,returned=out.get('result'),stop='stop'in out,bytes=n,lines=lines,stream_sha256=h.hexdigest(),start_sha256=hashlib.sha256(raw).hexdigest(),exit=rc,reason=reason,stderr_sha256=hashlib.sha256(es).hexdigest(),seconds=round(time.monotonic()-t,4))
if __name__=='__main__':
 for r in json.loads((D/('PANEL.json' if len(sys.argv)<5 else sys.argv[4])).read_text()):
  x=pred[r['id']];out=exec_one(r,x['grant']);out['model_price']=x['paid'];out['match']=out['exit']==0 and not out['reason'] and not out['stop'] and out['returned'] is not None and out['paid']==x['paid'];print(json.dumps(out),flush=True)
