"""Compare obtained witness streams supplied by the independent reference run."""
import hashlib
import json
from pathlib import Path
import subprocess

def need(ok,label):
    if not ok:
        raise ValueError(label)

def attempt(exe,event,grant,prior,descriptor):
    w,c=grant
    op=event["op"]
    add=op=="Add"
    x,y=event["left"],event["right"]
    a,b=[max(1,int(v).bit_length()) for v in (x,y)]
    result=subprocess.run([exe,op,str(a),str(b),str(w),x,y],capture_output=True,check=True,timeout=10)
    need(not result.stderr,"adapter stderr")
    work,lo,hi,interval,size,reads=map(int,result.stdout.split())
    need(reads==(0 if w<work else a+b),"size read count")
    operands=["nat:"+v for v in (x,y)]
    ev=dict(row=op,operands=operands,widths=[a,b],work_invoice=work,final_hold=[0,0])
    if not add:
        ev.update(pre=grant)
    if w<work:
        def domain(l,h):
            values=[l] if l==h else [l,h]
            return values if add else {"interval" if interval and l!=h else "set":values}
        low,high=max(0,lo-c),max(0,hi-c)
        expression=dict(formula="max(0,bits(x+y)-C)" if add else "max(0,bits(max(x-y,0))-C)",
                        descriptor=descriptor,row=op,operands=operands,effective_c=c,
                        event=dict(definition="pilot" if add else "trial",occurrence=event["site"],visit=1))
        if not add:
            expression.update(boundary="b",scope="root",phase="WorkCheck")
            ev.update(phase="WorkCheck",primary="work",requested_work=work,
                      requested_construction=lo if lo==hi else dict(expression,formula="bits(max(x-y,0))"))
        ev.update(reached="WorkRefusalBeforeSize" if add else "WorkCheck",expression=expression,
                  work_deficit=work-w,possible_widths=domain(lo,hi),deficit_image=domain(low,high),
                  minimum_deficit=low,status="sufficient" if not high else "short" if low else "undetermined")
        return ev,[0,0],"work"
    full=[work,size]
    ev.update(work_hold=[work,0],measured_c=size,requested=full)
    if not add:
        ev.update(free_during_size=[w-work,c])
    if size>c:
        ev.update(reached="ConstructionRefusalAfterSize" if add else "ConstructionCheck",
                  released=[work,0],construction_deficit=size-c)
        if not add:
            ev.update(primary="construction",phase="ConstructionCheck",requested_work=work,
                      requested_construction=size,work_deficit=0)
        return ev,[0,0],"construction"
    value=int(x)+int(y) if add else max(0,int(x)-int(y))
    ev.update(full_hold=full,staged="nat:"+str(value))
    if event["interrupt"]:
        ev.update(reached="StagedBeforeCommit",phase="StagedBeforeCommit",staging="discarded",
                  released=full,outstanding=full,prior_committed=prior,free_at_interrupt=[w-work,c-size])
        return ev,[0,0],"fixture-interrupt"
    ev.update(reached="Committed" if add else "Commit")
    return ev,full,None

def compare(exe,table,observer,captures,expected_sha):
    """captures maps cases to exact reference stdout, each pinned separately."""
    seen=set()
    count=0
    for start in table:
        case=start["case"]
        raw=captures[case]
        need(case not in seen and len(raw)<8000000 and hashlib.sha256(raw).hexdigest()==expected_sha[case],case)
        seen.add(case)
        rows=[json.loads(l) for l in raw.splitlines()]
        header=rows[0]
        need(header["kind"]=="start" and header["observer"]==observer and header["grant"]==start["grant"],case)
        records=[r for r in rows if r["kind"]=="witness"]
        balance=start["grant"]
        prior=[0,0]
        latest=[0,0]
        prefix=[]
        for event,r in zip(start["events"],records,strict=True):
            ev,debit,stop=attempt(exe,event,balance,prior,header["descriptor"])
            spent=[a+b for a,b in zip(prior,debit)]
            free=[a-b for a,b in zip(balance,debit)]
            after=prefix+([] if stop else [event["site"]])
            need(r["site"]==event["site"] and r["visit"]==1 and r["run"]==header["run"],case)
            for k,v in dict(evidence=ev,pre=balance,prior_committed=prior,latest_before=latest,
                            prefix_before=prefix,prefix_after=after,debit=debit,settled=free,
                            committed=spent,hold_after=[0,0]).items():
                need(r[k]==v,(case,event["site"],k,r[k],v))
            need((r.get("stop")==stop and "return" not in r) if stop else
                 ("stop" not in r and r["return"]==int(ev["staged"][4:])),case)
            prior,balance,prefix,latest=spent,free,after,debit
            count+=1
    need(set(captures)==seen==set(expected_sha),"capture selection")
    return count

def check(exe,root,bindings):
    groups={"add-grid":18,"add-obtained":5,"sub-obtained":28}
    need(set(bindings)==set(groups),"three groups")
    for name,n in groups.items():
        table=json.loads((Path(root)/(name+"-starts.json")).read_bytes())
        need(len(table)==n and set(bindings[name])=={"ordinary","trial-exact"},name)
        for observer,records in bindings[name].items():
            count=compare(exe,table,observer,{k:Path(v["path"]).read_bytes() for k,v in records.items()},
                          {k:v["sha256"] for k,v in records.items()})
            need(count==n+2*(name=="add-obtained"),name)
    return 53
