"""Check every observed committed event against exact forecast, keeping only public aggregates."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import resource
import signal
import subprocess
import time

from cost629 import bound, calculate, paid
from program629 import panel, raw, startup


def verify(exe, lock, doc, plan, name, target):
    b=raw(doc)
    exe_digest=hashlib.sha256(exe.read_bytes()).hexdigest()
    def guard():
        resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
    def alarm(signum,frame):
        raise TimeoutError("shared lock wait")
    with lock.open("rb") as f:
        signal.signal(signal.SIGALRM,alarm)
        signal.alarm(180)
        try:
            fcntl.flock(f,fcntl.LOCK_EX)
        finally:
            signal.alarm(0)
        t=time.monotonic_ns()
        p=subprocess.run([str(exe),doc["batch"]+"/"+doc["start"],"ordinary","program-stdin",str(len(b))],
            input=b,capture_output=True,timeout=30,preexec_fn=guard)
        ns=time.monotonic_ns()-t
    if p.returncode:
        raise ValueError((name,p.returncode,p.stderr.decode(errors="replace")[:240]))
    assert not p.stderr and p.stdout.endswith(b"\n") and len(p.stdout)<8<<20
    committed=[]
    result=None
    stop=None
    stopped=False
    for rawline in p.stdout.splitlines():
        j=json.loads(rawline)
        if j["kind"]=="private-event":
            ts=j["terminal"]
            if "commit" in ts:
                assert not stopped
                committed.append((j["site"],tuple(j["event_debit"])))
                assert tuple(j["committed_pair"]) == tuple(map(sum,zip(*(c for _,c in committed))))
            elif "stop" in ts:
                stopped=True
                stop=j["site"], j["deficits"], j["requested"]
        elif j["kind"]=="public-projection":
            assert result is None
            result=j["projection"]
    w,c=doc["grant"]["W"],doc["grant"]["C"]
    expected=[]
    for site,op,(W,C) in plan:
        if W>w or C>c:
            if stop is None or stop[0]!=site:
                raise ValueError(("wrong predicted stop",name,site,stop))
            if target=="construction":
                assert stop[1]==[0,C-c] and stop[2]==[W,C]
            elif target=="work":
                assert stop[1][0]==W-w
            else:
                raise ValueError("unplanned stop")
            break
        w,c=w-W,c-C
        expected.append((site,(W,C)))
    assert committed==expected, (name, committed, expected)
    if target is None:
        assert len(committed)==len(plan) and stop is None and "result" in result
    else:
        assert len(committed)<len(plan) and stopped and "stop" in result
    return dict(name=name, input_sha256=hashlib.sha256(b).hexdigest(), evaluator_sha256=exe_digest,
                record_sha256=hashlib.sha256(p.stdout).hexdigest(), bytes=len(p.stdout),
                events=len(committed), elapsed_ns=ns, grant=doc["grant"], spent=[doc["grant"]["W"]-w,doc["grant"]["C"]-c],
                result=result.get("result"), stop="insufficient allowance" if stop is not None else None)


def main():
    pa=argparse.ArgumentParser(description=__doc__)
    pa.add_argument("mode",choices=["freeze","run"])
    pa.add_argument("root",type=Path)
    pa.add_argument("--exe", type=Path)
    pa.add_argument("--lock", type=Path)
    arg=pa.parse_args()
    rows=[]
    for kind,name,values,truth in panel():
        full=startup(kind,values,100000,10000,name)
        value,plan=calculate(full)
        assert value==truth
        w,c=paid(plan)
        static=bound(full,max(max(1,x.bit_length()) for x in values)) if kind!="euclid" else None
        if static:
            assert len(plan)<=static[0] and all(x<=y for x,y in zip((w,c),static[1]))
        rows.append((kind,name,values,value,w,c,static,plan,None))
        if name in ("wide","lowest","valid-inverse"):
            rows.append((kind,name+"-work-short",values,value,w-1,c,static,plan,"work"))
            rows.append((kind,name+"-construction-short",values,value,w,c-1,static,plan,"construction"))
    forecasts=[]
    for kind,name,values,value,w,c,static,plan,target in rows:
        doc=startup(kind,values,w,c,name)
        projected=value if target is None else None
        forecasts.append(dict(kind=kind,name=name,values=values,grant=[w,c],model_total=paid(plan),
                              static_bound=static,model_events=len(plan),response=projected,short=target))
    f=arg.root/"EXACT-FORECAST.json"
    if arg.mode=="freeze":
        assert not f.exists()
        f.write_bytes(json.dumps(forecasts,indent=2).encode()+b"\n")
        return
    assert json.loads(f.read_bytes())==json.loads(raw(forecasts))
    for kind,name,values,value,w,c,static,plan,target in rows:
        doc=startup(kind,values,w,c,name)
        row=verify(arg.exe,arg.lock,doc,plan,name,target)
        assert row["result"] == (value if target is None else None), row
        row["model_exact"]=paid(plan)
        print(json.dumps(row,separators=(",",":")),flush=True)


if __name__=="__main__":
    main()
