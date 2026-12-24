"""Independent public-answer comparator. Exact wire mode remains in ../second-set."""
import argparse,hashlib,json,pathlib,subprocess,tempfile,sys,threading,queue,time
from oracle import extract
HERE=pathlib.Path(__file__).resolve().parent
FIELDS={"ending","result","paid","stop","failure","report","events","selected_debit","available"}
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate")
        d[k]=v
    return d
def canonical(obj):
    return (json.dumps(obj,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False)+'\n').encode()
def load_line(raw):
    x=json.loads(raw,object_pairs_hook=unique,parse_constant=lambda s: (_ for _ in ()).throw(ValueError("constant")))
    if not isinstance(x,dict) or canonical(x)!=raw:raise ValueError("not one canonical UTF-8 object line")
    return x
def lookup(x,path):
    for k in path.split('.'):x=x[k]
    return x
def normalize(x,fields):
    y={}
    for k,p in fields.items():
        try:y[k]=[lookup(x,a) for a in p] if isinstance(p,list) else lookup(x,p)
        except KeyError:pass
    return y
def exacteq(a,b):return canonical(a)==canonical(b)
def compare(want,got,claimed):
    eq=[];diff=[];not_said=[]
    for k in sorted(set(want)|set(got)):
        if k not in want or k not in got:
            if k in claimed or k in got:diff.append(k)
            else:not_said.append(k)
        elif exacteq(want[k],got[k]):eq.append(k)
        else:diff.append(k)
    return dict(equal=eq,different=diff,not_said=not_said,
     verdict="DIFFERENT" if diff or "ending" not in eq else "PUBLIC MATCH" if not not_said else "PUBLIC MATCH (partial fields)")
def capture(argv,raw,timeout,cap,wire=False):
    # Bounded queue, direct child only; never store private wire records.
    q=queue.Queue(16);stop=threading.Event()
    def put(x):
        while not stop.is_set():
            try:q.put(x,timeout=.1);return
            except queue.Full:pass
    p=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,shell=False)
    def feed():
        try:p.stdin.write(raw)
        except BrokenPipeError:pass
        finally:p.stdin.close()
    def read(pipe,key):
        try:
            while True:
                data=pipe.readline(min(cap+1,16<<20))
                if not data:break
                put((key,data))
        finally:put((key,None));pipe.close()
    threads=[threading.Thread(target=f,args=a,daemon=True) for f,a in [(feed,()),(read,(p.stdout,'out')),(read,(p.stderr,'err'))]]
    for t in threads:t.start()
    end=time.monotonic()+timeout;eof=set();size=err=0;buf=[]
    def lines():
        nonlocal size,err
        while len(eof)<2:
            left=end-time.monotonic()
            if left<=0:raise TimeoutError()
            try:k,b=q.get(timeout=min(left,.1))
            except queue.Empty:continue
            if b is None:eof.add(k);continue
            if k=='err':
                err+=len(b)
                if err>cap:raise OverflowError()
                continue
            size+=len(b)
            if size>cap:raise OverflowError()
            yield b
    try:
        if wire:ans,n,h=extract(lines())
        else:ans=load_line(b''.join(lines()));n=size;h=None
        rc=p.wait(timeout=max(.001,end-time.monotonic()))
        if rc or err:raise ValueError("nonzero exit or stderr")
        return ans,n,h
    finally:
        stop.set()
        if p.poll() is None:p.kill()
        p.wait(timeout=2)
        for t in threads:t.join(.1)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--description",type=pathlib.Path,default=HERE/"rust.json")
    p.add_argument("--case",action="append",default=[])
    p.add_argument("--documents",type=pathlib.Path,default=HERE.parent/"second-set"/"documents")
    p.add_argument("--observer",choices=["ordinary","linked-exact"])
    p.add_argument("--timeout",type=float,default=20)
    p.add_argument("--max-bytes",type=int,default=128<<20)
    p.add_argument("command",nargs=argparse.REMAINDER)
    a=p.parse_args();cmd=a.command[1:] if a.command and a.command[0]=="--" else a.command
    if not cmd or not 0<a.timeout<=3600 or a.max_bytes<=0:p.error("command/limits")
    d=json.loads(a.description.read_text());fields=d["fields"]
    if not set(fields)<=FIELDS or d["protocol"] not in ("file-one-line","program-stdin-wire"):p.error("description")
    rows=[json.loads(l) for f in sorted(HERE.glob("expected-*.jsonl")) for l in f.read_text().splitlines()]
    keys={(r["name"],r["observer"]) for r in rows}
    if len(keys)!=len(rows) or set(a.case)-{k[0] for k in keys}:p.error("duplicate/unknown answer")
    failures=total=0
    for r in rows:
        name,o=r["name"],r["observer"]
        if a.case and name not in a.case or a.observer and o!=a.observer:continue
        total+=1
        try:
            if pathlib.PurePath(name).name!=name or "/" in name or "\\" in name:raise ValueError("unsafe name")
            path=a.documents/(name+".json")
            ps=sorted(path.parent.glob(path.name+".part-*"))
            if path.exists() and ps:raise ValueError("double input")
            raw=path.read_bytes() if path.exists() else b''.join(x.read_bytes() for x in ps)
            if hashlib.sha256(raw).hexdigest()!=r["document_sha256"] or not raw.endswith(b'\n'):raise ValueError("document digest")
            raw=raw[:-1];wire=d["protocol"]=="program-stdin-wire"
            if wire:
                doc=json.loads(raw)
                x,_,_=capture(cmd+d[o]+[doc["batch"]+"/"+doc["start"],o,"program-stdin",str(len(raw))],raw,a.timeout,a.max_bytes,True)
            else:
                # One temporary file in our own scope; no shell; remove after child.
                with tempfile.TemporaryDirectory() as tmp:
                    f=pathlib.Path(tmp)/"start.json";f.write_bytes(raw)
                    x,_,_=capture(cmd+d[o]+[str(f)],b'',a.timeout,a.max_bytes)
            if not wire:
                tops={part.split(".")[0] for p in fields.values() for part in (p if isinstance(p,list) else [p])}
                if set(x)-tops:raise ValueError("unexpected answer member")
            got=normalize(x,fields)
            if o=="ordinary" and ("selected_debit" in got or "available" in got):raise ValueError("ordinary sample")
            if "ending" not in got or got["ending"] not in ("returned","failed","cut","interrupted","pre-entry"):raise ValueError("ending must be returned, failed, cut, interrupted or pre-entry")
            essential={"ending","report"} if got["ending"]=="pre-entry" else {"ending","paid",{"returned":"result","failed":"failure","cut":"stop","interrupted":"stop"}[got["ending"]]}
            if not essential<=got.keys():raise ValueError("missing essential field")
            if o=="linked-exact" and got["ending"]!="pre-entry" and not {"selected_debit","available"}<=got.keys():raise ValueError("missing linked sample")
            out=compare(r["answer"],got,fields)
            # Never print actual private wire lines.
        except (OSError,ValueError,KeyError,TypeError,TimeoutError,OverflowError,subprocess.TimeoutExpired) as exc:
            # Report only our fixed diagnostics, not exception text containing input bytes.
            fixed={"ending must be returned, failed, cut, interrupted or pre-entry","missing essential field","missing linked sample","not one canonical UTF-8 object line","nonzero exit or stderr","ordinary sample","unexpected answer member","document digest","double input","unsafe name"}
            why=str(exc) if str(exc) in fixed else type(exc).__name__
            out={"verdict":"INCOMPLETE or INVALID","reason":why,"equal":[],"different":[],"not_said":list(r["answer"])}
        print(json.dumps({"name":name,"observer":o,**out},sort_keys=True),flush=True)
        failures+=not out["verdict"].startswith("PUBLIC MATCH")
    print(json.dumps({"total":total,"failed":failures}),flush=True)
    return int(not total or failures>0)
if __name__=="__main__":sys.exit(main())
