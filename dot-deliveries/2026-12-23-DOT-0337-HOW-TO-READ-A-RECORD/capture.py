import json,hashlib,subprocess,resource,pathlib,sys,fcntl
q=pathlib.Path('q0337');d=q/'delivery';exe=pathlib.Path('workshop-base3332/build/evaluator')
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30));resource.setrlimit(resource.RLIMIT_FSIZE,(2**21,2**21))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
for name in ('tuple','cut'):
    raw=(d/(name+'.json')).read_bytes()
    for obs in ('ordinary','linked-exact'):
        stem=d/(name+'-'+obs+'-old')
        with open('loom-workshop-r5/build.lock','a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            with open(str(stem)+'.jsonl','wb') as out,open(str(stem)+'.stderr','wb') as err:
                p=subprocess.run([str(exe),'record/'+name,obs,'program-stdin',str(len(raw))],input=raw,stdout=out,stderr=err,timeout=5,preexec_fn=limits)
        b=pathlib.Path(str(stem)+'.jsonl').read_bytes();e=pathlib.Path(str(stem)+'.stderr').read_bytes()
        print(name,obs,p.returncode,len(b),len(e),hashlib.sha256(b).hexdigest(),b.count(b'\n'))
        assert p.returncode==0 and len(b)<2**21 and len(e)==0
