import sys,json,re,hashlib,subprocess
S=sys.argv[1]; T=S+"/tree/compiler/m2/development/"; sys.path.insert(0,S+"/mk"); sys.argv=["x"]
import build; from writer import write,CHOICES
sys.path.insert(0,S+"/tree/compiler/m2/machine"); import a1_emit
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
def ev(doc,o):
    raw=a1_emit.written(doc); p=subprocess.run([S+"/ev-new/evaluator",doc["batch"]+"/"+doc["start"],o,"program-stdin",str(len(raw))],input=raw,capture_output=True); assert p.returncode==0,p.stderr; return p.stdout.decode()
rows=open(T+"a4_compared.json",encoding="utf-8").read().split("\n"); out=[]; ch=[]; same=0
for l in rows:
    if not l.startswith("{"): out.append(l); continue
    r=json.loads(l.rstrip(",")); d=r["start"]; new=json.loads(build.fit(json.dumps(d)))["grant"]["W"]; o=l
    if new!=d["grant"]["W"]:
        a='"grant":{"W":%d,'%d["grant"]["W"]; assert l.count(a)==1; o=o.replace(a,'"grant":{"W":%d,'%new); d["grant"]["W"]=new; 
    for ob,s in r["streams"].items():
        c,t,_=write(json.dumps(d),ob,CHOICES); assert c==0 and t==ev(d,ob),r["name"]; h=sha(t); same+=h==s["sha256"]; o=o.replace(s["sha256"],h)
    if o!=l: ch.append((r["name"],new))
    out.append(o)
open(T+"a4_compared.json","w",encoding="utf-8",newline="\n").write("\n".join(out)); print("a4_compared:",same,"streams of the writer equal the stored ones; changed:",ch)
raw=open(T+"stream_compare_test.json",encoding="utf-8").read(); J=json.loads(raw)
for k,v in enumerate(J):
    if "divmod.short" in json.dumps(v): print(k,v["name"],v["start"],v["observer"],v["ends"],json.dumps(v["context"])[:200],len(v["records"]),type(v["records"][0]))
