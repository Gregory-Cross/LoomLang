import json,subprocess,resource,sys,pathlib
def cap():
    resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
    resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000))
for file in ['sheet','changed','own-add','refusal']:
    b=pathlib.Path(file+'.json').read_bytes();d=json.loads(b)
    for obs in ('ordinary','linked-exact'):
        cmd=['./loom-linux/evaluator',d['batch']+'/'+d['start'],obs,'program-stdin',str(len(b))]
        p=subprocess.run(cmd,input=b,capture_output=True,timeout=12,preexec_fn=cap)
        print(file,cmd,'exit',p.returncode, 'stderr',p.stderr.decode(), 'stdout',p.stdout.decode(),flush=True)
