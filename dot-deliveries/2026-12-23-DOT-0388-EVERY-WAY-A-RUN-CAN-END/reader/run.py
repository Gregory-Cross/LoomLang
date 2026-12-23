import json,pathlib,subprocess,time,resource,fcntl,sys,os
root=pathlib.Path.cwd(); p=root/'q0388-reader'; exe=root/'workshop-base356/build/evaluator'
pred=json.loads((p/'predictions.json').read_text())
def cap():
    resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
    resource.setrlimit(resource.RLIMIT_FSIZE,(8<<20,8<<20))
def command(d,obs,body):
    return [str(exe),*[arg.format(obs=obs, key='mine/'+d['start'],size=len(body),start=d['start']) for arg in sys.argv[1:]]]
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30)); resource.setrlimit(resource.RLIMIT_FSIZE,(8<<20,8<<20))
rows=[]
with open(root/'loom-workshop-r5/build.lock','a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    for d in pred:
        body=(p/(d['start']+'.json')).read_bytes()
        for obs in d['observers']:
            t=time.monotonic()
            try:
                cp=subprocess.run(command(d,obs,body),input=body,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=12,preexec_fn=cap)
                row=dict(start=d['start'],observer=obs,command=command(d,obs,body),returncode=cp.returncode,elapsed_s=time.monotonic()-t,stdout=cp.stdout.decode(errors='replace'),stderr=cp.stderr.decode(errors='replace'))
            except subprocess.TimeoutExpired as e:
                row=dict(start=d['start'],observer=obs,command=command(d,obs,body),returncode='timeout',elapsed_s=time.monotonic()-t,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'))
            rows.append(row)
            (p/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
