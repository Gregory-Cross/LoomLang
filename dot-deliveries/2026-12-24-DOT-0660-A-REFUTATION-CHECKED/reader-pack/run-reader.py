import sys,subprocess,hashlib,json,resource,time,threading
from pathlib import Path
exe=Path(sys.argv[1]); start=Path(sys.argv[2]); data=start.read_bytes()
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8'
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
starttime=time.monotonic();p=subprocess.Popen([str(exe),'rup660/reader-0660-two-vars','ordinary','program-stdin',str(len(data))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap)
p.stdin.write(data);p.stdin.close()
caps=[];digest=hashlib.sha256();bytes_=rows=0;paid=[0,0];result=None
def kill(msg):
 if p.poll() is None:caps.append(msg);p.kill()
timer=threading.Timer(30,kill,args=('time30s',));timer.start()
for line in p.stdout:
 bytes_+=len(line);rows+=1;digest.update(line)
 if bytes_>64*1024*1024:kill('stream64MiB');break
 x=json.loads(line)
 if x['kind']=='private-event':paid=[a+b for a,b in zip(paid,x['event_debit'])]
 if x['kind']=='public-projection':result=x['projection']
err=p.stderr.read(1024*1024);code=p.wait();timer.cancel()
out={'expected':1,'public':result,'paid':paid,'exit':code,'caps':caps,'rows':rows,'bytes':bytes_,'stream_sha256':digest.hexdigest(),'start_sha256':hashlib.sha256(data).hexdigest(),'seconds':round(time.monotonic()-starttime,3),'stderr_bytes':len(err)}
print(json.dumps(out,separators=(',',':')))
