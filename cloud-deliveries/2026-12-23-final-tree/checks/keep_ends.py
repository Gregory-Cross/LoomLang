# makes a4_ends.json from the EVALUATOR's stream: the first N whole lines, N = lines before the event that the build can't do
import sys,os,json,hashlib,subprocess,threading
sys.path.insert(0,os.environ["LOOM_TREE"]+"/compiler/m2/development")
(open(os.environ["LOOM_TREE"]+"/compiler/m2/development/a4_ends.json","x").write("{}") if not os.path.exists(os.environ["LOOM_TREE"]+"/compiler/m2/development/a4_ends.json") else None)
import a4_ends as A
# how many lines must come first: those before the first line that shows the site of the limit
out={}
from concurrent.futures import ThreadPoolExecutor
def work(s):
    d,limit=s
    raw=A.a1_offer.raw(d); out[d["start"]]={}
    for o in ("ordinary","linked-exact"):
        p=subprocess.Popen([os.environ["LOOM_EVALUATOR"],"ENDS/"+d["start"],o,"program-stdin",str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        p.stdin.write(raw); p.stdin.close(); lines=[]; timer=threading.Timer(12,p.kill); timer.start()
        for l in p.stdout:
            if limit:
                r=json.loads(l); site,visit=limit.split(" at ")[1].split(" visit ")
                if r.get("kind")=="private-event" and r.get("site")==site and str(r.get("visit"))==visit: p.kill(); break
            lines.append(l)
        p.wait(); timer.cancel(); err=p.stderr.read()[:90]
        code=(2 if d["start"] in("account-compare","account-add","account-sub","account-get","account-tuple") else 3) if limit else p.returncode
        out[d["start"]][o]=[code,len(lines),hashlib.sha256(b"".join(lines)).hexdigest()]
        print(d["start"],o,p.returncode,len(lines),err)
list(ThreadPoolExecutor(3).map(work,A.STARTS)); out={s[0]["start"]:out[s[0]["start"]] for s in A.STARTS}
open(os.environ["LOOM_TREE"]+"/compiler/m2/development/a4_ends.json","w").write("{\n"+",\n".join(json.dumps(k)+":"+json.dumps(v,separators=(",",":")) for k,v in out.items())+"\n}\n")
