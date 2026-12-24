# the same three documents: the image's own stop at that call, made from the evaluator's record of the start with a stop ordered there and room for the work
import sys,json,subprocess; T,EV=sys.argv[1:3]; sys.path.insert(0,T); sys.argv=sys.argv[:1]; sys.dont_write_bytecode=True
import broken_off_test as B, lzma, types
W=b"m1 child: stack guard\r\n"
def load(n):
    B.DOCUMENTS[n]=next(l+b"\n" for l in open(B.SET/"starts.jsonl","rb").read().split(b"\n") if b'"start":"%s"'%n.encode() in l)
    B.RECORDS[n]=next(t.encode() for m,o,t in map(json.loads,lzma.open(B.SET/"records.jsonl.xz","rt",encoding="utf-8",newline="\n")) if (m,o)==(n,"ordinary"))
for n in ("64-open-and-no-work-for-one-more","64-open-and-a-stop-before-one-more","64-open-and-a-hold-at-one-more"):
    load(n); own=json.loads(B.DOCUMENTS[n]); ls=B.RECORDS[n].splitlines(True); last=[x for x in map(json.loads,ls) if x["kind"]=="private-event"][-1]
    d=json.loads(json.dumps(own)); d["context"]["schedule"]=dict(selection=[last["definition"],last["occurrence"],last["visit"]],after="hold",cause="stack guard")
    if "no-work" in n: d["grant"]["W"]+=1
    raw=(json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode(); r=subprocess.run([EV,d["batch"]+"/"+d["start"],"ordinary","program-stdin",str(len(raw))],input=raw,capture_output=True); assert r.returncode==0,r.stderr
    dump=lambda x:json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)
    t=r.stdout.decode().replace(dump(d["context"]["schedule"]),dump(own["context"]["schedule"])).encode().splitlines(True)
    i=max(i for i,x in enumerate(ls) if json.loads(x)["kind"]=="private-event"); out=b"".join(ls[:i])+b"".join(t[i:]); res=[]
    for f in (B.runner,B.streamed):
        try: res.append(f(n,out,3,W))
        except Exception as e: res.append(repr(e)[:100])
    print(n,"| due:",last["phase"],last["terminal"]["stop"].get("axis") or last["terminal"]["stop"]["cause"],"| lines",i,"| runner, stream_compare:",res)
