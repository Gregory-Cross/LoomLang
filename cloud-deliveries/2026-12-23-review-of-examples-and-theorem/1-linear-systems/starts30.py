"""The author's 30 start documents: my evaluator (loomlite) against the REAL reference evaluator, both observers.
usage: starts30.py DELIVERY EVALUATOR"""
import sys,json,subprocess,collections
from pathlib import Path
from loomlite import *
D,exe=Path(sys.argv[1]),sys.argv[2]; P={k:json.load(open(D/f"PROGRAM-{k.upper()}.json")) for k in("full","scalar")}
def real(doc,obs,raw=None):
    raw=raw or json.dumps(doc,ensure_ascii=False,separators=(",",":")).encode()
    p=subprocess.run([exe,doc["batch"]+"/"+doc["start"],obs,"program-stdin",str(len(raw))],input=raw,capture_output=True,timeout=60)
    if p.returncode or p.stderr: return ("diagnostic",p.returncode,p.stderr.decode()[:200],"")
    rows=[json.loads(l) for l in p.stdout.splitlines()]
    if rows[-1].get("kind")!="public-projection": return ("report",rows[-1],0,0)
    ev=[r for r in rows if r["kind"]=="private-event"]; w,c=(sum(e["event_debit"][i] for e in ev) for i in(0,1)); q=rows[-1]["projection"]
    r=q["result"] if "result" in q else "stop:"+q["stop"]["axis"]
    return (r,w,c,ev[-1]["committed_prefix_after"])
if __name__=="__main__":
    ok=0; kinds=collections.Counter(); fs=sorted((D/"starts").glob("*.json"))
    for f in fs:
        doc=json.loads(f.read_bytes()); prog=P["scalar" if f.stem.startswith("scalar") else "full"]
        got={k:doc["program"][k] for k in ("entry","definitions")}; same=got==prog
        dec=decode(doc); m=Machine(got,dec); r=m.run(dec(doc["admissions"][doc["offered"][0]]),doc["grant"]["W"],doc["grant"]["C"])
        mine=(r[0] if isinstance(r[0],str) else show(r[0]),)+r[1:]
        for o in("ordinary","linked-exact"):
            x=real(doc,o,f.read_bytes()); good=x==mine and same; ok+=good; kinds[x[0]]+=1
            if o=="ordinary" or not good: print(f.stem,x,"agree" if good else ("DIFF",mine,same))
    print(ok,"of",2*len(fs),"agree (result, work, construction, events; program = the delivered graph)",dict(kinds))
