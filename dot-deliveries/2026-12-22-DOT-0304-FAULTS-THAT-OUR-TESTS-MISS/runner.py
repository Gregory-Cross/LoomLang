"""Bounded local mutation campaign. All inputs are explicit public byte bindings."""
import argparse, collections, contextlib, fcntl, hashlib, json, os, pathlib, resource, shutil, subprocess, tempfile, time
from pathlib import Path
OBS=("ordinary","linked-exact")
CAP=8_000_000
TIME=2
MEM=1024*1024*1024
MODULES="compat nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
BROKEN={"U","B"}

def sha(b):return hashlib.sha256(b).hexdigest()
def jd(o):return json.dumps(o,ensure_ascii=False,separators=(",",":"),sort_keys=True)
def unpack(path):return json.loads(path.read_bytes())
def dump(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
def bind(path,expected=None):
    raw=path.read_bytes()
    if expected is not None:assert sha(raw)==expected,(path.name,expected,sha(raw))
    return raw

@contextlib.contextmanager
def lock(path):
    with path.open("a") as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        try:yield
        finally:fcntl.flock(f,fcntl.LOCK_UN)

def stat_capture(exe,b,key,observer):
    start=time.monotonic()
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        exitcode=None;problem=None
        try:
            p=subprocess.run([str(exe),key,observer,"program-stdin",str(len(b))],input=b,stdout=out,stderr=err,timeout=TIME,check=False)
            exitcode=p.returncode
        except subprocess.TimeoutExpired:problem="timeout"
        except OSError as e:problem="launch-error:"+str(e.errno)
        out.seek(0);err.seek(0);a,e=out.read(CAP+1),err.read(CAP+1)
    if len(a)>CAP or len(e)>CAP:problem="byte-cap"
    if exitcode == -25:problem="file-size-cap"
    # A memory cap is unknown, not a detected semantic fault.
    if b"Out of memory" in e or b"out of memory" in e or b"Cannot allocate memory" in e:
        problem="memory-cap-or-allocation"
    stat=dict(exit=exitcode,problem=problem,bytes=len(a),sha=sha(a),stderr_sha=sha(e),stderr_bytes=len(e),wall=round(time.monotonic()-start,4))
    try:
        rows=[json.loads(l) for l in a.splitlines()]
        events=[r for r in rows if r.get("kind")=="private-event"]
        terminal=[r["projection"] for r in rows if r.get("kind")=="public-projection"]
        pre=[r.get("report") for r in rows if r.get("kind")=="pre-entry"]
        total=[sum(r["event_debit"][i] for r in events) for i in (0,1)]
        count=sum(r["committed_prefix_after"]-r["committed_prefix_before"] for r in events)
        prices=[(next((f.get("requested") for f in r.get("fragments",[]) if f.get("phase")=="Quote"),None),
                 r.get("event_debit"),r.get("deficits")) for r in events]
        if len(terminal)==1:
            t=terminal[0]
            if "result" in t:ending="return";result=t["result"]
            elif "failure" in t:ending="failure";result=dict(held=t["failure"]["held"],**t["failure"]["payload"])
            elif "stop" in t:ending=t["stop"].get("axis","host");result=None
            else:ending="unknown";result=None
            linked=[t["selected_debit"],t["available"]] if "selected_debit" in t else None
        elif len(pre)==1:ending="pre-entry";result=None;linked=None
        elif exitcode==2 and not rows:ending="tool-error";result=None;linked=None
        else:ending="unknown";result=None;linked=None
        obs=dict(outcome=ending,result=result,paid=total,paid_events=count,linked=linked)
        stat.update(obs=obs,pub=sha(jd([terminal,pre,total,count]).encode()),
                    price=sha(jd(prices).encode()))
    except (ValueError,KeyError,TypeError):
        stat.update(obs=None,pub=None,price=None,parse_error=True)
    return stat

def compare(base,other):
    if base["problem"] or other["problem"]:return "U"
    if other["exit"]!=base["exit"]:
        return "F" if other["exit"] is not None and other["exit"]<0 else "E"
    if other["sha"]==base["sha"]:
        return "=" if other["stderr_sha"]==base["stderr_sha"] else "D"
    if base["pub"]!=other["pub"] or base["price"]!=other["price"]:return "P"
    return "R"

def start_key(raw):
    d=json.loads(raw)
    return d.get("fixture_key",d["batch"]+"/"+d["start"])+("/"+d["reading"] if "reading" in d else "")

def bank(prepared,delivery):
    r=prepared/"public/compiler/m2/editions/E3";c=unpack(r/"checks.json")
    entries=[]
    for derived,rows in [(False,c["examples"]),(True,c["derived_predictions"])]:
        for name,exp in rows.items():
            p=r/("derived/"+name+".json" if derived else exp["file"])
            b=bind(p,None if derived else exp["sha256"])
            entries.append(dict(id="E3-"+name,bank="E3",path=p,raw=b,key=start_key(b),sha=sha(b),bytes=len(b)))
    for exp in unpack(delivery/"NEW-PREDICTIONS.json"):
        p=delivery/"new-docs"/(exp["id"]+".json");b=bind(p,exp["sha256"])
        entries.append(dict(id=exp["id"],bank="new",path=p,raw=b,key=start_key(b),sha=sha(b),bytes=len(b),expected=exp))
    return entries

def baseline(args,entries):
    output=args.work/"baseline.jsonl"
    if output.exists():
        data=[json.loads(l) for l in output.read_bytes().splitlines()]
        assert len(data)==len(entries)*2
        for key,item in zip(((x["id"],o,x["sha"]) for x in entries for o in OBS),data,strict=True):
            assert key==(item["id"],item["observer"],item["input_sha256"])
        return {(x["id"],x["observer"]):x["capture"] for x in data}
    results={}
    with lock(args.lock),output.open("x") as f:
        for item in entries:
            for obs in OBS:
                stat=stat_capture(args.base/"evaluator",item["raw"],item["key"],obs)
                results[item["id"],obs]=stat
                f.write(jd(dict(id=item["id"],observer=obs,input_sha256=item["sha"],capture=stat))+"\n")
    return results

def new_check(entries,baselines,out):
    rows=[]
    for item in entries:
        if item["bank"]!="new":continue
        exp=item["expected"]
        for obs in OBS:
            stat=baselines[item["id"],obs]
            expected={k:exp[k] for k in ("outcome","result","paid","paid_events")}
            if obs=="ordinary" and exp["ordinary"] is not None:expected.update(exp["ordinary"])
            if obs=="linked-exact" and exp["linked"] is not None:expected["linked"]=exp["linked"]
            mismatch={k:dict(expected=v,actual=(stat["obs"] or {}).get(k)) for k,v in expected.items() if (stat["obs"] or {}).get(k)!=v}
            if stat["problem"] is not None:mismatch["cap"]=stat["problem"]
            if stat["exit"]!=(2 if expected["outcome"]=="tool-error" else 0):mismatch["exit"]=stat["exit"]
            rows.append(dict(id=item["id"],observer=obs,compare=mismatch,capture=stat))
    dump(out,rows)
    return {x["id"] for x in rows if x["compare"]}

def compile_one(args,row,base_text):
    work=args.work/"build-current"
    if not work.exists():
        work.mkdir()
        for p in args.base.iterdir():
            if p.suffix in (".ml",".mli",".o",".cmx",".cmi"):
                shutil.copyfile(p,work/p.name)
    variants=args.work/"variants";variants.mkdir(exist_ok=True)
    binary=variants/(row["id"]+".exe")
    source=base_text.splitlines(keepends=True)
    for edit in row["edits"]:
        n=edit["line"]-1
        assert source[n].count(edit["old"])==1
        source[n]=source[n].replace(edit["old"],edit["new"],1)
    image="".join(source).encode()
    assert sha(image)==row["source_sha256"]
    (work/"program.ml").write_bytes(image)
    opt=args.prefix/"bin/ocamlopt"
    commands=[[str(opt),"-open","Compat","-c","program.ml"],
              [str(opt),"-open","Compat","-c","driver.ml"],
              [str(opt),"-o",str(binary),*[x+".cmx" for x in MODULES]]]
    start=time.monotonic()
    logs=[]
    status="built"
    for command in commands:
        try:
            p=subprocess.run(command,cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30,check=False)
            logs.append(p.stdout.decode("utf-8","replace"))
            if p.returncode!=0:status="build-failed";break
        except subprocess.TimeoutExpired:status="build-timeout";break
    result=dict(status=status,wall=round(time.monotonic()-start,4),source_sha256=sha(image))
    if status=="built":result.update(binary_sha256=sha(binary.read_bytes()),binary_bytes=binary.stat().st_size)
    if any(logs):(args.work/(row["id"]+".build.log")).write_text("".join(logs))
    return result,binary

def evaluate_entries(binary,entries,baselines,keep_first=False):
    matrix=[]
    examples=[]
    for item in entries:
        pair=[]
        for obs in OBS:
            stat=stat_capture(binary,item["raw"],item["key"],obs)
            base=baselines[item["id"],obs];cat=compare(base,stat)
            pair.append(cat)
            if cat not in ("=","U"):
                examples.append(dict(id=item["id"],observer=obs,category=cat,actual=stat,baseline=base))
        matrix.append(dict(id=item["id"],codes="".join(pair)))
        if keep_first and any(x not in ("=","U") for x in pair):break
    return matrix,examples

def prior_bank(args):
    idx=unpack(args.prior/"index.json")
    data=[json.loads(line) for line in (args.prior/"baseline.jsonl").read_bytes().splitlines()]
    assert len(data)==len(idx)*2
    by={(x["id"],x["observer"]):x for x in data}
    entries=[];baselines={}
    for item in idx:
        b=bind(args.prior/"starts"/(item["id"]+".json"),item["sha256"])
        entries.append(dict(id=item["id"],bank="prior",raw=b,key=item["key"],sha=item["sha256"],bytes=len(b)))
        for obs in OBS:
            r=by[item["id"],obs]
            # Reconstruct same public/price signatures from frozen capture bytes.
            p=args.prior/"raw"/(item["id"]+"-"+obs+".jsonl");raw=bind(p,r["canonical_sha256"])
            rows=[json.loads(l) for l in raw.splitlines()]
            events=[x for x in rows if x.get("kind")=="private-event"]
            total=[sum(x["event_debit"][i] for x in events) for i in (0,1)]
            count=sum(x["committed_prefix_after"]-x["committed_prefix_before"] for x in events)
            terminal=[x["projection"] for x in rows if x.get("kind")=="public-projection"]
            pre=[x.get("report") for x in rows if x.get("kind")=="pre-entry"]
            prices=[(next((f.get("requested") for f in x.get("fragments",[]) if f.get("phase")=="Quote"),None),x.get("event_debit"),x.get("deficits")) for x in events]
            baselines[item["id"],obs]=dict(exit=r["exit"],problem=r["incomplete"],bytes=r["canonical_bytes"],sha=r["canonical_sha256"],stderr_sha=r["diagnostic_sha256"],
                                         stderr_bytes=r["diagnostic_bytes"],obs=r["observation"],pub=sha(jd([terminal,pre,total,count]).encode()),price=sha(jd(prices).encode()))
    return sorted(entries,key=lambda item:(item["bytes"],item["id"])),baselines

def campaign(args):
    entries=bank(args.prepared,args.delivery)
    baselines=baseline(args,entries)
    invalid_new=new_check(entries,baselines,args.work/"new-validation.json")
    print("baseline ready",len(entries),"new suspect", sorted(invalid_new),flush=True)
    source=(args.prepared/"staged/program.ml").read_text()
    mutants=unpack(args.delivery/"MUTATIONS.json")
    out=args.work/"matrix";out.mkdir(exist_ok=True)
    for row in mutants:
        output=out/(row["id"]+".json")
        if output.exists():continue
        with lock(args.lock):
            compiled,exe=compile_one(args,row,source)
            if compiled["status"]=="built":
                matrix,examples=evaluate_entries(exe,entries,baselines)
                # Keep one shortest distinguishing witness per bank and category; the complete
                # matrix records every comparison without publishing many repeated records.
                size={x["id"]:x["bytes"] for x in entries}
                best={}
                for sample in examples:
                    item=next(x for x in entries if x["id"]==sample["id"])
                    group=(item["bank"],sample["category"])
                    if group not in best or (size[sample["id"]],sample["id"])<(size[best[group]["id"]],best[group]["id"]):
                        best[group]=sample
                result=dict(id=row["id"],compile=compiled,matrix=matrix,witnesses=list(best.values()))
            else:result=dict(id=row["id"],compile=compiled,matrix=[],witnesses=[])
        dump(output,result)
        e3kill=any(x["id"].startswith("E3-") and any(c not in ("=","U") for c in x["codes"]) for x in result["matrix"])
        print(row["id"],compiled["status"],"E3-noticed" if e3kill else "no E3 difference",flush=True)

def prior_search(args):
    entries=bank(args.prepared,args.delivery)
    prior,pbase=prior_bank(args)
    out=args.work/"prior-matrix";out.mkdir(exist_ok=True)
    for row in unpack(args.delivery/"MUTATIONS.json"):
        result=unpack(args.work/"matrix"/(row["id"]+".json"))
        if result["compile"]["status"]!="built":continue
        if any(x["id"].startswith("E3-") and any(c not in ("=","U") for c in x["codes"]) for x in result["matrix"]):continue
        output=out/(row["id"]+".json")
        if output.exists():continue
        exe=args.work/"variants"/(row["id"]+".exe")
        with lock(args.lock):matrix,examples=evaluate_entries(exe,prior,pbase,True)
        dump(output,dict(id=row["id"],matrix=matrix,witnesses=examples))
        print(row["id"],"prior",len(matrix),[x["id"] for x in examples],flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["campaign","prior"])
    for name in ("prepared","base","prefix","delivery","work","lock"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--prior",type=Path)
    a=p.parse_args()
    for name in ("prepared","base","prefix","delivery","work","lock","prior"):
        v=getattr(a,name)
        if v is not None:setattr(a,name,v.resolve())
    a.work.mkdir(exist_ok=True)
    resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM))
    resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
    if a.mode=="campaign":campaign(a)
    else:prior_search(a)

if __name__=="__main__":main()
