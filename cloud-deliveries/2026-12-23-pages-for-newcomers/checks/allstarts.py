import json,glob,subprocess,sys,collections,concurrent.futures as cf,os
R="/home/visitor/w/LoomLang/"; ev=sys.argv[1]
fs=[f for f in glob.glob(R+"compiler/m2/editions/E3/**/*.json",recursive=True)]
c=collections.Counter(); bad=[]
def one(a):
    f,obs=a
    try: d=json.load(open(f)); key=d["batch"]+"/"+d["start"]; b=open(f,"rb").read()
    except Exception: return f,"notstart",""
    p=subprocess.run([ev,key,obs,"program-stdin",str(len(b))],input=b,capture_output=True)
    if p.returncode: return f,"exit2",""
    t=f"/tmp/r{abs(hash((f,obs)))}.jsonl"; open(t,"wb").write(p.stdout)
    q=subprocess.run(["python3",R+"docs/start/read_record.py",t],capture_output=True,text=True); os.unlink(t)
    return f,q.returncode,(q.stdout+q.stderr).splitlines()[-1]
with cf.ThreadPoolExecutor(8) as ex:
    for f,r,m in ex.map(one,[(f,o) for f in fs for o in("ordinary","linked-exact")]):
        c[(r,m if r in(0,1) and "agree" in m or "nothing" in m else "?")]+=1
        if r==1 and "nothing" not in m: bad.append((f,m))
print(c); print(bad[:8])
