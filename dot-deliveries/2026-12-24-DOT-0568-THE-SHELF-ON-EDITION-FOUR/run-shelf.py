"""Run on Linux by Dot. Stream complete records, do not retain event bodies."""
import pathlib,json,sys,hashlib,subprocess,tempfile,time,collections,os,importlib.util
q=pathlib.Path(sys.argv[1]).resolve()
spec=importlib.util.spec_from_file_location('shelf_run',q/'tree/examples/run.py');shelf=importlib.util.module_from_spec(spec);spec.loader.exec_module(shelf)
K={'08':'prime','09':'shortest','10':'pell','12':'polynomial'}
ev=q/'e4build/evaluator'
h=lambda b:hashlib.sha256(b).hexdigest()
def template(k,arm):
 p=next((q/'tree/examples').glob(k+'*/program.json')) if arm=='old' else q/'delivery/programs'/f'{k}.json'
 return json.loads(p.read_bytes())
def start(row,arm):
 d,_,claim=shelf.make_start(template(row['program'],arm),K[row['program']],row['input'])
 if arm=='new':d['context']['descriptors']['profile']='a4-pair'
 return d,shelf.raw(d),claim
def capture(cmd,raw,seconds=30,cap=512*1024*1024,env=None,fds=()):
 dig=hashlib.sha256();count=0;lines=0;last=None;paid=[0,0];prefix=0;event=None;bad=False;reason=None;begin=time.monotonic();hist=collections.Counter()
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err:
  inp.write(raw);inp.seek(0)
  p=subprocess.Popen(['timeout','--signal=TERM','--kill-after=2s',str(seconds),*map(str,cmd)],stdin=inp,stdout=subprocess.PIPE,stderr=err,env=env,pass_fds=fds)
  try:
   for line in iter(p.stdout.readline,b''):
    dig.update(line);count+=len(line);lines+=1
    if count>cap:
     reason='stream cap';p.terminate();break
    try:r=json.loads(line)
    except (ValueError,UnicodeError):bad=True;continue
    if r.get('kind')=='private-event':
     event=r;debit=r.get('event_debit',[0,0]);paid=[a+b for a,b in zip(paid,debit)]
     if r.get('committed_pair')!=paid:bad=True
     c='commit' in r.get('terminal',{})
     prefix+=int(c);hist[r.get('event','?')]+=int(c)
     if r.get('committed_prefix_after')!=prefix:bad=True
    last=r
  finally:
   p.stdout.close();code=p.wait(timeout=5)
  err.seek(0);errb=err.read(1000)
 elapsed=time.monotonic()-begin
 end=last.get('projection') if last and last.get('kind')=='public-projection' else None
 if code==124 or code==137:reason=reason or 'timeout/forced exit'
 if bad:reason=reason or 'record/accounting error'
 if code!=0:reason=reason or 'nonzero exit'
 if not end:reason=reason or 'no complete projection'
 row=dict(exit=code,seconds=round(elapsed,6),bytes=count,sha=dig.hexdigest(),lines=lines,commits=prefix,paid=paid,ending={k:end[k] for k in ('result','stop','failure') if k in end} if end else None,complete=reason is None,reason=reason,stderr_bytes=len(errb),stderr_sha=h(errb),event_counts=dict(hist))
 if event:row['last_event']=event.get('event');row['last_phase']=event.get('phase')
 return row
def evaluate(row,arm,observer='ordinary'):
 d,b,claim=start(row,arm);z=capture([ev,d['batch']+'/'+d['start'],observer,'program-stdin',str(len(b))],b,seconds=35 if row['cohort']=='primary' else 12,cap=(512 if row['cohort']=='primary' else 128)*1024*1024)
 v=z.get('ending')
 z.update(program=row['program'],id=row['id'],cohort=row['cohort'],arm=arm,observer=observer,start_sha=h(b),claim=claim,expected=row['expected'],matches_expected=(z['complete'] and 'result' in (v or {}) and ((v['result']==claim)==(row['expected']=='yes'))))
 return z
def main(lo,hi,cohort):
 rows=[x for x in json.loads((q/'delivery/CASES.json').read_bytes()) if x['cohort']==cohort][lo:hi]
 fn=q/f'{cohort}-{lo}.jsonl'
 with fn.open('w') as stream:
  for row in rows:
   for arm in ('old','new'):
    try:z=evaluate(row,arm)
    except Exception as ex:z=dict(program=row['program'],id=row['id'],cohort=row['cohort'],arm=arm,complete=False,reason=str(ex)[:200].replace(str(q),'q0568'))
    stream.write(json.dumps(z,ensure_ascii=False)+'\n');stream.flush();print(z['program'],z['id'],z['arm'],z.get('paid'),z.get('ending'),z.get('reason'),flush=True)
if __name__=='__main__':main(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
