"""Re-express the 0185 *paper* row contract on the independent interpreter.

The writer's field data are derived from the named prior paper_meter.py
lines 276–349, 363–449 and 464–474 and paper_measure.py 87–96. The old Python
files are neither imported nor run. This excludes the terminal projection,
which the old event digest did not contain, and is not E3 wire framing.
"""
from pathlib import Path
import argparse
import json
import sys
from time import perf_counter
from independent import CAP_RECORDS,Capped,Interpreter,Sink


def pair(w,c):
    return {"W":w,"C":c}


class OldWire(Sink):
    def put(self, source, p, m=None):
        if self.count == CAP_RECORDS:
            raise Capped("paper records")
        if source == "let-extension":
            f,site,a,v,origin,pre = p
            row = dict(op=source,site=[f,site],activation=a,visit=None,binder=f+"."+site,
                       prior_commit=pre,origin=origin)
        elif source.startswith("analysis-"):
            f,site,v,a,*tail = p
            row = dict(op=source,site=[f,site],activation=a,visit=v)
            if source=="analysis-select":
                # tuple carries source-independent observed value identity first.
                mapping={"outside":"bare-none","else":"else","match":tail[2]}
                row["arm"]=mapping[tail[1]]
                row.update(m)
        else:
            refused = source=="refusal"
            if refused:
                op,f,site,visit,a,depth,w,c,W,C,axis = p
            else:
                op = source
                f,site,visit,a,depth,w,c,W,C,*_ = p
            row = dict(op=op,site=[f,"<top-entry>" if source=="entry" else site],
                       visit=visit,activation=a,depth=depth,quote=[w,c],after=pair(W,C))
            row.update(m or {})
            if refused:
                row.update(before=pair(W,C),outcome="refused",axis=axis,deficit=[max(0,w-W),max(0,c-C)])
                if axis=="work":
                    row["sizing"]="unreached"
            else:
                row.update(before=pair(W+w,C+c),outcome="committed")
        b=(json.dumps(row,separators=(",",":"),sort_keys=True)+"\n").encode("ascii")
        self.hash.update(b)
        op=row["op"]
        self.hist[op]+=1
        self.sizes[op]+=len(b)
        self.total+=len(b)
        self.count+=1
        if self.count in self.checkpoints:
            self.deciles[str(self.count)]=self.total
        if len(b)>self.long[0]:
            self.long=[len(b),self.count,op]
        self.end=row

    def finish(self, ignored_projection):
        dec = dict(self.deciles,**{str(self.count):self.total})
        return {
            "profile":"prior 0185 compact private paper rows; same hash for either observer, projection omitted by that convention",
            "records":self.count,
            "records_by_kind":dict(self.hist),
            "bytes_by_kind":dict(self.sizes),
            "bytes":self.total,
            "longest":self.long,
            "sha256":self.hash.hexdigest(),
            "last_private_record":self.end,
            "tenth_bytes_by_record":dec if self.expected == self.count else None,
        }


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("file",type=Path)
    ap.add_argument("--short", choices=["W","C","neither"],default="neither")
    ap.add_argument("--expect-private-records",type=int)
    ns=ap.parse_args()
    start=perf_counter()
    m=Interpreter(json.loads(ns.file.read_bytes()),ns.short,ns.expect_private_records,"branch",sink=OldWire)
    out=m.run()
    if out["status"]!="CAPPED":
        p=out.pop("logical_sizes")
        assert p["ordinary"]==p["linked-exact"]
        out["prior_0185_paper_encoding"]=p["ordinary"]
    print(json.dumps(out,sort_keys=True,indent=2))
    print(f"elapsed_seconds={perf_counter()-start:.3f}",file=sys.stderr)


if __name__=="__main__":
    main()
