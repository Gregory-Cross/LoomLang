"""Ordinary healthy reference panels; retain aggregate numbers and digest only.
Temporary record for selected bound peer checks is anonymous and never published.
No observer selection changes, interruption, limit simulation or fault tests.
"""
import sys,json,hashlib,time,subprocess,resource,threading,tempfile,os,importlib.util,gc
from pathlib import Path
from itertools import product
H=Path(__file__).parent; D=Path(sys.argv[1]);EXE=Path(sys.argv[2]);PEER=Path(sys.argv[3]);OUTPUT=Path(sys.argv[4]);MODE=Path(sys.argv[5]);GROUP=sys.argv[6]
assert hashlib.sha256(EXE.read_bytes()).hexdigest()=='72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8'
assert hashlib.sha256(PEER.read_bytes()).hexdigest()=='3c28af894ceb211a4aa49190755e8d6bf03350d0bdf434ba173092fdfe07bacc'
sp=importlib.util.spec_from_file_location('peer',PEER);peer=importlib.util.module_from_spec(sp);sp.loader.exec_module(peer)
model={r['name']:r for r in map(json.loads,MODE.read_text().splitlines())}
PANEL=json.loads((D/'PANEL.json').read_text())
# Frozen normal reference panel: all own + shelf. Peer checks on 20 own and first size per shelf.
def selected(r):
 n=r['name']
 if GROUP=='shelf-low':return n.startswith('shelf-') and int(n[6:8])<=7
 if GROUP=='shelf-high':return n.startswith('shelf-') and int(n[6:8])>=8
 if GROUP=='own':return n.startswith('own-')
 return False
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def run(r):
 name=r['name'];b=(D/(name+'.json')).read_bytes();assert sha(b)==r['start_sha256']
 if model[name]['status']!='complete':return {'name':name,'status':'not-run-model-nonresult'}
 doc=json.loads(b);t=time.monotonic();p=subprocess.Popen([str(EXE),'hold665/'+name,'ordinary','program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap)
 flags=[];count=0;rows=0;events=0;paid=[0,0];h=hashlib.sha256();final=None
 def kill(msg):
  if p.poll() is None:flags.append(msg);p.kill()
 def write():
  try:p.stdin.write(b);p.stdin.close()
  except BrokenPipeError:pass
 th=threading.Thread(target=write);th.start();timer=threading.Timer(30,kill,args=('time30s',));timer.start()
 peer_selected=name.startswith('own-') or name.endswith('-1')
 spool=tempfile.TemporaryFile(mode='w+b',dir=D.parent) if peer_selected else None
 # For comparison only; large streams are never spooled.
 for line in p.stdout:
  count+=len(line);rows+=1;h.update(line)
  if count>128*1024*1024:kill('stream128MiB');break
  if spool:
   if count<=8*1024*1024:spool.write(line)
   else:spool.close();spool=None
  v=json.loads(line);k=v['kind']
  if k=='private-event':
   events+=1;paid=[a+b for a,b in zip(paid,v['event_debit'])]
  elif k=='public-projection':final=v['projection']
 err=p.stderr.read(1024*1024);code=p.wait();timer.cancel();th.join()
 answer=final.get('result') if final else None
 complete=code==0 and not flags and final is not None and 'result' in final
 digest=sha(raw(answer)) if complete else None
 result={'name':name,'status':'complete' if complete else 'incomplete','exit':code,'caps':flags,'paid':paid,'record_lines':rows,'events':events,'bytes':count,'stream_sha256':h.hexdigest(),'start_sha256':sha(b),'result_sha256':digest,'model_answer_agrees':complete and digest==model[name].get('result_sha256'),'model_event_count_agrees':complete and events==model[name].get('events'),'seconds':round(time.monotonic()-t,3),'stderr_bytes':len(err)}
 if peer_selected and complete and spool:
  spool.flush();path='/proc/self/fd/'+str(spool.fileno())
  try:
   maxima=[]
   for release,last,names in product((0,1),repeat=3):
    w=peer.Walk(doc,peer.lines(path),last='go' if release else 'keep',unread='drop' if last else 'keep',waiting='count' if names else 'free').run()
    maxima.append(max((sum(x[:4]) for x in w.rows if x[6] and x[3]),default=0))
    del w
   result['peer_peaks']=maxima
   result['peer_agreements']=sum(a==b for a,b in zip(maxima,model[name]['peaks']))
  except (ValueError,KeyError,IndexError,StopIteration,peer.Misfit,OSError) as ex:
   result['peer_status']='not-comparable-'+type(ex).__name__
 elif peer_selected:result['peer_status']='not-comparable-spool-or-result'
 if spool:spool.close()
 gc.collect()
 return result
with OUTPUT.open('a') as f:
 for r in PANEL:
  if not selected(r):continue
  a=run(r);f.write(json.dumps(a,separators=(',',':'))+'\n');f.flush()
  print(a['name'],a['status'],a.get('model_answer_agrees'),a.get('peer_agreements'),flush=True)
