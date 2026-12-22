"""Meter the paper documents. The 0176 tariff, event order and tail rule stay unchanged."""
from argparse import ArgumentParser
from collections import Counter
import json, resource, sys
from pathlib import Path
from time import perf_counter
from build_ht import ARMS,SIZES,document
import meter0176 as M

# The unchanged original engine has 100,000 reaches / 4,096 formed values.
# Running above those author instrumentation bounds is explicitly a different
# execution of the same tariff semantics, not evidence about installed A3b.
OLD_REACH,OLD_VALUES=M.MAX_EVAL_REACH,M.MAX_VALUES
STREAM_REACH,STREAM_VALUES=8_000_000,180_000
MAX_SEQUENCE=105
STAGES={"pairings":"pairings","timefuel":"clock-setup","matrix":"matrix-walks","eliminate":"rank"}

def seq(v):
    it=[]
    while type(v) is M.Tag and v.choice=="seq" and v.case==1:
        if len(it)==MAX_SEQUENCE: raise ValueError("observed list exceeds small-panel cap")
        x,v=v.payload
        it.append(x)
    assert v==M.Tag("seq",0,())
    return it

def matchings(v,arm,t):
    result=[]
    for raw in seq(v):
        if arm=="scan" or t>8:
            perm=[-1]*t
            for a,b in seq(raw):
                assert perm[a]==perm[b]==-1 and a!=b
                perm[a]=b
                perm[b]=a
        elif arm=="index":
            assert len(raw)==8
            perm=list(raw[:t])
        else:
            assert len(raw)==2 and len(raw[0])==8 and len(raw[1])==8
            perm=list(raw[0][:t])
            for x,tg in zip(perm,raw[1]):
                assert tg==M.Tag("landing",0,()) if not x else tg==M.Tag("landing",1,x)
        assert len(perm)==t and all(type(a) is int and 0<=a<t and perm[a]==i!=a for i,a in enumerate(perm))
        result.append(perm)
    assert len({tuple(p) for p in result})==len(result)
    return result

def table(v):
    output=[]
    for row in seq(v):
        bits=[]
        for a in seq(row):
            assert a in (M.Tag("bit",0,()),M.Tag("bit",1,()))
            bits.append(a.case)
        output.append(bits)
    n=len(output)
    assert all(len(row)==n for row in output)
    return output

class Capture(M.Engine):
    """Add observations only. On the original path no interpreter methods are replaced."""
    def __init__(self,d):
        self.snapshots={}
        self.returns={}
        self.record_bytes=Counter()
        self.record_counts=Counter()
        super().__init__(d)

    def snap(self):
        return self.ordinal,self.account.copy(),self.form_counter,self.dispatches,self.paid.copy()

    def invoke(self,d,args,act,frames):
        phase=STAGES.get(d) if frames==2 else None
        if phase:
            if phase in self.snapshots: raise AssertionError("unexpected repeated outer phase")
            before=self.snap()
            try:
                out=super().invoke(d,args,act,frames)
            finally:
                self.snapshots[phase]=(before,self.snap())
            if d in ("pairings","matrix"):
                self.returns[d]=out.value
            return out
        return super().invoke(d,args,act,frames)

    def record(self,item):
        # Exact byte-for-byte encoding of the 0176 bounded model's logical
        # records, but stream into a digest rather than persist the output.
        line=json.dumps(item,separators=(",",":"),sort_keys=True).encode("ascii")+b"\n"
        self.digest.update(line)
        if len(self.first)<3: self.first.append(item)
        self.last=(self.last+[item])[-3:]
        op=item["op"]
        self.record_counts[op]+=1
        self.record_bytes[op]+=len(line)

class InternedCapture(Capture):
    """Accelerate only the author's value-key bookkeeping; no Loom change."""
    def __init__(self,d):
        super().__init__(d)
        self.content={}
        self.by_object={}
        for value,ref in self.intern.items():
            k=self.ckey(value)
            saved=(len(self.content)+1,ref,value)
            assert k not in self.content
            self.content[k]=saved
            self.by_object[id(value)]=saved
        self.intern=None

    def ckey(self,v):
        if M.is_nat(v): return ("n",v)
        if type(v) is tuple:
            return ("t",tuple(self.by_object[id(x)][0] for x in v))
        if type(v) is M.Tag:
            return ("c",v.choice,v.case,self.by_object[id(v.payload)][0])
        raise TypeError(type(v))

    def form_ref(self,v):
        found=self.by_object.get(id(v))
        if found is None:
            k=self.ckey(v)
            found=self.content.get(k)
            if found is None:
                if self.form_counter>=M.MAX_VALUES:
                    raise M.Cap("formed value limit")
                self.form_counter+=1
                found=(len(self.content)+1,["formed",self.form_counter],v)
                self.content[k]=found
            self.by_object[id(v)]=found
        return found[1]

    def pay(self,*a,**kw):
        p=super().pay(*a,**kw)
        v=p.value
        if v is M.NO_RESULT:
            return p
        cache=self.by_object[id(v)]
        known=cache[2]
        if known is not v:
            del self.by_object[id(v)]
            return M.Produced(known,p.supplying_commit)
        return p

def measure(d,arm,t,fast):
    M.MAX_EVAL_REACH, M.MAX_VALUES=(STREAM_REACH,STREAM_VALUES) if fast else (OLD_REACH,OLD_VALUES)
    engine=(InternedCapture if fast else Capture)(d)
    r=engine.run()
    result={k:r[k] for k in ("status","answer","first_stop","paid_steps","available","debit","greatest_open_frames",
                            "activations","tail_self_reuses","node_reaches","paid_by_operation","debit_by_operation",
                            "structural_by_kind","modeled_event_stream_sha256","formed_misses","witnesses_assigned",
                            "linked_exact_sample")}
    parts={}
    for phase,(i,j) in engine.snapshots.items():
        parts[phase]={"paid_steps":j[0]-i[0],"debit":{k:i[1][k]-j[1][k] for k in ("W","C")},
                      "formed_misses":j[2]-i[2],"descendant_reaches":j[3]-i[3],
                      "paid_by_operation":dict(sorted((j[4]-i[4]).items()))}
    others=result["paid_by_operation"].copy()
    for p in parts.values():
        for k,n in p["paid_by_operation"].items(): others[k]-=n
    parts["entry-and-outer-work"]={
        "paid_steps":r["paid_steps"]-sum(a["paid_steps"] for a in parts.values()),
        "debit":{k:r["debit"][k]-sum(a["debit"][k] for a in parts.values()) for k in ("W","C")},
        "formed_misses":r["formed_misses"]-sum(a["formed_misses"] for a in parts.values()),
        "descendant_reaches":r["node_reaches"]-sum(a["descendant_reaches"] for a in parts.values()),
        "paid_by_operation":{k:n for k,n in sorted(others.items()) if n}}
    assert sum(a["paid_steps"] for a in parts.values())==r["paid_steps"]
    if r["status"]=="returned":
        # Matrix routine prepends both rows and columns.
        result["compatibility_table"]=table(engine.returns["matrix"])
        result["matrix_order_mates"]=matchings(engine.returns["pairings"],arm,t)[::-1]
    result.update(t=t,arm=arm,stages=parts,records_by_kind=dict(sorted(engine.record_counts.items())),
                  compact_model_bytes_by_kind=dict(sorted(engine.record_bytes.items())),
                  modeled_records=sum(engine.record_counts.values()),
                  compact_model_bytes=sum(engine.record_bytes.values()))
    return result

def strong_equal(doc):
    # Untouched original engine on the exact delivered grant, not just the
    # subclass carrying measurement counters or the accelerated cap.
    M.MAX_EVAL_REACH,M.MAX_VALUES=OLD_REACH,OLD_VALUES
    original=M.evaluate(doc)
    for kind in ("status","answer","available","debit","paid_steps","paid_by_operation",
                "debit_by_operation","greatest_open_frames","activations","tail_self_reuses",
                "node_reaches","structural_by_kind","formed_misses","witnesses_assigned",
                "linked_exact_sample","modeled_event_stream_sha256"):
        yield kind, original[kind]

def first_stats(rows):
    print("arm t status rank paid W C frames bytes reaches seconds peak_rss_kib",flush=True)
    for r in rows:
        print(r["arm"],r["t"],r["status"],r["answer"],r["paid_steps"],r["debit"]["W"],r["debit"]["C"],
              r["greatest_open_frames"],r["compact_model_bytes"],r["node_reaches"],
              r["seconds"],r["peak_rss_kib"],flush=True)

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--t",type=int,choices=SIZES,nargs="+",default=SIZES)
    p.add_argument("--arms",choices=ARMS,nargs="+",default=ARMS)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    runs=[]
    for t in a.t:
        for arm in a.arms:
            now=perf_counter()
            d=document(t,arm)
            r=measure(d,arm,t,fast=t==8)
            r.update(seconds=round(perf_counter()-now,3),
                     peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            if r["status"]=="returned":
                assert r["answer"]=={4:2,6:4,8:8}[t]
                exact=document(t,arm,r["debit"])
                replay=measure(exact,arm,t,fast=t==8)
                assert replay["available"]=={"W":0,"C":0}
                for k in ("answer","debit","stages","compatibility_table","matrix_order_mates",
                          "greatest_open_frames","paid_steps","paid_by_operation","formed_misses"):
                    assert replay[k]==r[k],(arm,t,k)
                if t<8:
                    # Cross-check both extended and unextended author paths on
                    # every event (digest) at the *same* exact grant.
                    streamed=measure(exact,arm,t,fast=True)
                    for kind,value in strong_equal(exact):
                        assert value==replay[kind]==streamed[kind],(arm,t,kind)
                    r["original_0176_engine_exact_check"]="15 fields plus full compact modeled event digest agreed"
                else:
                    r["original_0176_engine_exact_check"]="NOT RUN on unchanged 0176 ceiling; capped streaming variant ran"
                r["exact_grant_replay"]={k:replay[k] for k in
                    ("status","answer","available","linked_exact_sample","compact_model_bytes",
                     "compact_model_bytes_by_kind","modeled_event_stream_sha256")}
            runs.append(r)
            first_stats([r])
    winners={t:min((r for r in runs if r["t"]==t and r["status"]=="returned"),
                   key=lambda r:r["debit"]["W"],default=None) for t in a.t}
    selected=winners[max(a.t)]
    output={"winner":None if selected is None else selected["arm"],
            "limits":{"old_dynamic_reaches":OLD_REACH,"old_formed_values":OLD_VALUES,
                      "streamed_dynamic_reaches":STREAM_REACH,"streamed_formed_values":STREAM_VALUES,
                      "simultaneous_frames":M.MAX_FRAMES,"program_document_bytes":M.MAX_BYTES,
                      "written_sites":M.MAX_SITES,"observed_small_list":MAX_SEQUENCE,
                      "grant_staging":d["grant"],"virtual_memory_kib":1048576},
            "runs":runs}
    a.out.write_text(json.dumps(output,indent=2)+"\n")

if __name__=="__main__": main()
