import subprocess,sys,json
prog,name,obs=sys.argv[1:4]
raw=open("new-documents/%s.json"%name,"rb").read()[:-1]
p=subprocess.run([prog,"v/1",obs,"program-stdin",str(len(raw))],input=raw,capture_output=True)
print(p.returncode,p.stderr.decode()[:300])
for l in p.stdout.decode().splitlines():
    r=json.loads(l); r.pop("start_context",0); print(json.dumps(r,ensure_ascii=False,separators=(",",":"))[:int(sys.argv[4]) if len(sys.argv)>4 else 300])
