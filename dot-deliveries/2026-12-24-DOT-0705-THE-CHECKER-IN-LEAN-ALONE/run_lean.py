"""Run the exact native checker on six frozen names, one bounded process under shared lock."""
import pathlib,sys,json,hashlib,subprocess,time,resource,fcntl,os
exe,panel,lock=map(pathlib.Path,sys.argv[1:4]); rows=json.loads(panel.read_text());digest=hashlib.sha256(exe.read_bytes()).hexdigest()
def limit():resource.setrlimit(resource.RLIMIT_AS,(8<<30,8<<30))
for row in rows:
    with lock.open('a') as slot:
        deadline=time.monotonic()+180
        while True:
            try:fcntl.flock(slot,fcntl.LOCK_EX|fcntl.LOCK_NB);break
            except BlockingIOError:
                if time.monotonic()>deadline:raise TimeoutError('shared lock deferred')
                time.sleep(.1)
        t=time.monotonic_ns()
        try:
            p=subprocess.run([str(exe),row['name']],capture_output=True,timeout=30,preexec_fn=limit,env=dict(os.environ,LEAN_NUM_THREADS="1"))
        except subprocess.TimeoutExpired:
            print(json.dumps({'name':row['name'],'status':'TIMEOUT'}),flush=True);continue
        dt=time.monotonic_ns()-t
    s=p.stdout.decode().strip().split('|')
    if p.returncode or len(s)!=5 or p.stderr:
        print(json.dumps({'name':row['name'],'status':'INCOMPLETE','rc':p.returncode,'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest()}),flush=True);continue
    name,ans,paid,cap,inside=s
    assert name==row['name']; assert ans==row['expected']; assert int(paid)<=int(cap)
    print(json.dumps({'name':name,'result':ans,'logical_count':int(paid),'proved_bound':int(cap),'inner_ns':int(inside),'process_ns':dt,'exe_sha256':digest,'input_sha256':row['input_sha256']}),flush=True)
