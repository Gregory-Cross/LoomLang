import json,subprocess,sys,importlib.util,re
sys.path.insert(0,sys.argv[2]); import run
for name,obs,*rest in run.SUITES['b3'][0]({}):
    if re.search(r'G(01|02|05|13|14)\b',name):
        p=subprocess.run([sys.argv[1],name,'ordinary',*rest],capture_output=True)
        rows=[json.loads(l) for l in p.stdout.splitlines()]
        print(name,'exit',p.returncode,p.stdout.decode()[:1500])
n=0;import hashlib
b=b''.join(subprocess.run([sys.argv[1],name,o,*rest],capture_output=True).stdout for name,obs,*rest in run.SUITES['b3'][0]({}) for o in obs)
print('b3 digest matches the bound one:',(len(b),hashlib.sha256(b).hexdigest())==run.REFERENCE_RECORDS['b3'][None])
