"""Does the record fix the system? 0x=6 and 0x=7 under the same pool label "rhs". usage: record_label.py DELIVERY EVALUATOR"""
import sys,json,subprocess,hashlib
D,exe=sys.argv[1:]; h=[]
for b in (6,7):
    d=json.load(open(D+"/starts/scalar-contradiction.json")); p=d["pool"]; top=d["admissions"]["H0"]; f=p[top][1]
    p["rhs"]=b; p[top]=["tuple",[f[0],"rhs",f[2]]]; d["grant"]={"W":500,"C":50}
    raw=json.dumps(d,ensure_ascii=False,separators=(",",":")).encode()
    o=subprocess.run([exe,d["batch"]+"/"+d["start"],"linked-exact","program-stdin",str(len(raw))],input=raw,capture_output=True); assert not o.stderr,o.stderr
    h.append(o.stdout); print(f"system 0x={b}:",json.loads(o.stdout.splitlines()[-1])["projection"]["result"],len(o.stdout),"bytes",hashlib.sha256(o.stdout).hexdigest())
print("records identical:",h[0]==h[1])
