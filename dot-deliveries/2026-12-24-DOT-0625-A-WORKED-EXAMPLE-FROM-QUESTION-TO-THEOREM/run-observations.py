# Run the exact regular reference evaluator on one trusted own start at a time.
# Do not retain or print private event data. Only digest/byte count, cumulative pair,
# public scalar outcome class/value and comparison with frozen hand forecast.
import json,hashlib,subprocess,sys,pathlib,time,os
from pathlib import Path
q=Path(sys.argv[1]); exe=Path(sys.argv[2]); lock=Path(sys.argv[3])
forecast=json.loads((q/'FORECAST.json').read_text())
def run(p,observer):
 raw=p.read_bytes(); doc=json.loads(raw); key=doc['batch']+'/'+doc['start']
 argv=['flock','-w','180',str(lock),'bash','-c','ulimit -v 4194304; exec timeout 60 "$@"','_',str(exe),key,observer,'program-stdin',str(len(raw))]
 t=time.monotonic()
 # This tiny panel has a <=8MiB explicit stream cap. Read with a bounded capture.
 with subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as child:
  child.stdin.write(raw); child.stdin.close(); dig=hashlib.sha256(); count=bytecount=0; pair=[0,0]; last=None; capped=False
  while True:
   line=child.stdout.readline(8*1024*1024+1)
   if not line:break
   bytecount+=len(line)
   if bytecount>8*1024*1024 or not line.endswith(b'\n'):
    capped=True;child.stdout.close();break
   dig.update(line); count+=1
   row=json.loads(line)
   if 'committed_pair' in row:pair=row['committed_pair']
   last=row
  stderr=child.stderr.read(8192); rc=child.wait(); elapsed=time.monotonic()-t
 obj={'start':p.stem,'observer':observer,'source_sha256':hashlib.sha256(raw).hexdigest(),'record_sha256':dig.hexdigest(),'lines':count,'bytes':bytecount,'paid':pair,'exit':rc,'seconds_including_slot':round(elapsed,6),'capped':capped,'stderr_sha256':hashlib.sha256(stderr).hexdigest()}
 if rc!=0 or capped or last is None:
  obj['ending']='incomplete_or_refused'
  if stderr:obj['diagnostic']=stderr.decode(errors='replace').strip()[:300] # public refusal only
 else:
  pr=last.get('projection',{})
  if 'result' in pr:
   result=pr['result'];obj['ending']='return';obj['result']=result
  elif 'stop' in pr:obj['ending']='logical_stop'
  else:obj['ending']='other_public_ending'
 exp=forecast[p.stem]; want=exp['answer']
 if exp['ending']=='return':
  # Public printed values may be tag strings.
  rval=obj.get('result')
  if isinstance(rval,str): got='none' if rval.startswith('option.0') else rval.split('(')[0]
  else:got=str(rval)
  obj['matches']=obj.get('ending')=='return' and got==want and pair==exp['paid']
 else: obj['matches']=obj.get('ending')=='logical_stop' and pair==exp['paid']
 return obj
for path in sorted((q/'starts').glob('*.json')):
 for obs in ['ordinary','linked-exact']:
  print(json.dumps(run(path,obs),ensure_ascii=False),flush=True)
