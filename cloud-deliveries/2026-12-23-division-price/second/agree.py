"""python3 agree.py VARIANT FILE.jsonl [part parts] : both programs on every start and observer, byte for byte."""
import sys, os, json, hashlib, collections, time
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+"/writer"]
V,F=sys.argv[1:3]; i,n=map(int,sys.argv[3:5]) if len(sys.argv)>3 else (0,1)
import ev4, writer
CH=dict(writer.CHOICES,variant=V); ev4.use(V); t0=time.time(); c=collections.Counter(); bad=[]
want={}
if V=="draft" and "data/starts" in F: want={(a,b):(int(e),h) for a,b,e,_,h in (l.rstrip("\n").split("\t") for l in list(open(H+"/data/expected.tsv"))[1:])}
for k,l in enumerate(open(F,encoding="utf8",newline="\n")):
    if k%n!=i: continue
    nm=json.loads(l)["start"]
    for o in ("ordinary","linked-exact"):
        a=writer.write(l,o,CH)[:2]
        b=ev4.judge(l,o); c["runs"]+=1; c["exit %s"%a[0]]+=1
        for f in writer.write(l,o,CH)[2] if o=="ordinary" else ():
            if f["event"] in ("mul","divmod"): c[f["row"]+" "+f["phase"]]+=1
        if a!=b: bad.append((nm,o,a[0],b[0],b[1][:100] if b[0] is None else "")) 
        if want:
            for who,z in (("A",a),("B",b)):
                ok=(z[0],hashlib.sha256((z[1] or "").encode()).hexdigest())==want[nm,o]; c[who+(" = stored" if ok else " differs from stored")]+=1
                if not ok: bad.append((who,nm,o))
print(V,os.path.basename(F),i,n,dict(sorted(c.items())),"DIFFER",len(bad),bad[:6],"%.0fs"%(time.time()-t0))
