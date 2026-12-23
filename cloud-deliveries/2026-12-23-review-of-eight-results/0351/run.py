"""run.py EVALUATOR STARTS.json : each start at its grant, at W-1, at C-1, both observers. STARTS: {name: start}."""
import json,subprocess,sys,copy
EV=sys.argv[1]; P=json.load(open(sys.argv[2]))
for n,s in P.items():
    for tag,dw,dc in (("",0,0),("-w",-1,0),("-c",0,-1)):
        t=copy.deepcopy(s); t["grant"]["W"]+=dw; t["grant"]["C"]+=dc; t["start"]=n+tag
        if min(t["grant"].values())<0: continue
        b=json.dumps(t,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
        for ob in ("ordinary","linked-exact"):
            r=subprocess.run([EV,"E3/"+n+tag,ob,"program",b.hex()],capture_output=True,timeout=20)
            print("==",n+tag,ob,"exit",r.returncode); print((r.stdout+r.stderr).decode().strip())
