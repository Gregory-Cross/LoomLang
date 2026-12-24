import os,pathlib,sys,tempfile,threading,time,shutil,json
import run_sheet as r
P=pathlib.Path;r.LEAD[:]=[sys.executable,'-B'];root=P(sys.argv[1]).resolve()
PLAYER='''import os,sys,time,pathlib,json,subprocess
p=pathlib.Path(os.environ['D']);mode=os.environ['MODE'];sys.stdin.buffer.read()
if mode in ('exchange','rename'):
 (p/'ready').write_text('ready');time.sleep(.5)
if mode=='flood':
 f=sys.stderr.buffer
 for j in range(64):f.write(b'x'*1000000)
 f.write(b'x');f.flush()
if mode=='child':subprocess.Popen([sys.executable,'-c',"import time,pathlib,sys;time.sleep(1.5);pathlib.Path(sys.argv[1]).write_text('alive')",str(p/'late')])
print(json.dumps(dict(batch='b',start='s',observer=sys.argv[2],kind='public-projection',projection={'result':7})))
'''
with tempfile.TemporaryDirectory(dir=root) as t:
 p=P(t);os.environ['D']=str(p);player=p/'player.py';player.write_text(PLAYER);start=p/'start.json';start.write_text(json.dumps({'batch':'b','start':'s','grant':{'W':1,'C':1},'context':{'schedule':'no-external-interruption'}}))
 def go(mode,runner=None):
  os.environ['MODE']=mode;(p/'ready').unlink(missing_ok=True);th=None
  if runner:
   def act():
    deadline=time.monotonic()+3
    while not (p/'ready').exists() and time.monotonic()<deadline:time.sleep(.01)
    if (p/'ready').exists():runner()
   th=threading.Thread(target=act);th.start()
  try:s,_,_=r.run(start,p/mode,player);return s['ended'],s['stderr']['bytes']
  except (OSError,ValueError) as e:return 'No',0
  finally:
   if th:th.join()
 # Confirm exact file path exchange by external thread after child started.
 def exchange():
  (p/'replacement.py').write_text(PLAYER+'# alternate\n');os.replace(p/'replacement.py',player)
 print('program exchange',go('exchange',exchange));player.write_text(PLAYER)
 def rename():
  # A directory appears at the destination while capture is running. Rename it
  # aside, then put an actor-owned replacement at the requested name.
  x=p/'rename';x.mkdir();x.rename(p/'moved');x.mkdir();(x/'record.jsonl').write_bytes(b'sentinel')
 print('destination rename/race',go('rename',rename),'sentinel unchanged',(p/'rename/record.jsonl').read_bytes()==b'sentinel')
 print('child parent',go('child'));time.sleep(1.7);print('inherited child late marker', (p/'late').exists())
 if shutil.disk_usage(p).free>=180_000_000:
  print('actual stderr flood',go('flood'));shutil.rmtree(p/'flood')
 else:print('actual stderr flood NOT RUN: <180MB free')
