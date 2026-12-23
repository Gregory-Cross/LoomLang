from harness import *
import signal
# Only own fresh children; no other process inspected. Linux cleanup surface.
s=S.Session(.3,2**26,2**20);s.grace=1;s.patience=1
code='import sys,time;sys.stdout.buffer.write(b"{}\\n");sys.stdout.flush();time.sleep(30)'
children=[subprocess.Popen([sys.executable,'-c',code],stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0) for _ in range(2)]
r,i=children;s.children['image']=i
workers={'reference stdout':s.reader(r.stdout,0)}
for t in workers.values():t.start()
other=s.reader(i.stdout,1);other.start()
def launch():
 i.wait();other.join(3)
workers['image launch']=threading.Thread(target=launch,daemon=True);workers['image launch'].start()
# Empty records would be malformed first; consume initial equal lines then wait on next.
t=time.monotonic()
try:
 streams=[s.records(0),s.records(1)]
 next(streams[0]);next(streams[1]);next(streams[0])
 outcome='unexpected'
except S.End as e:outcome=str(e)
class Launcher:
 @staticmethod
 def process_identity(c):return {'pid':c.pid}
result={};clean=S.clean_up(s,Launcher,r,None,workers,result)
print(json.dumps(dict(deadline_result=outcome,elapsed=time.monotonic()-t,cleanup_complete=clean,remaining_threads=[k for k,v in workers.items() if v.is_alive()],extra_reader_alive=other.is_alive(),exits=[c.poll() for c in children],grace=s.grace,patience=s.patience)))
for c in children:
 if c.poll() is None:c.kill();c.wait()
