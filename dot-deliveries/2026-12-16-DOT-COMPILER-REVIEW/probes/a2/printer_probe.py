"""Post-intake unit control only. No production case, checker receipt, output folder or build."""
import json, hashlib, sys
from pathlib import Path
from unittest.mock import patch
repo=Path(sys.argv[1]).resolve()
base=repo/"compiler/m1"
sys.path.insert(0,str(base/"printer"))
import m1_inputs, m1_print, m1_emit
subject=hashlib.sha256(b"synthetic d0(x)=d1(x,x); d1(y,z)=y").hexdigest()
form={"format":"M1-form-1","subject":subject,"entry":0,"constants":[],
      "origins":[[0,None,"entry",[]],[0,0,"call",[]],[0,1,"local",[[0,0,1,1]]],[0,2,"local",[[0,0,2,2]]],[1,0,"local",[]]],
      "defs":[[0,1,[["enter",0],["local",0,2,0],["local",1,3,0],["call",2,1,1,[0,1]]],["return",2]],
              [1,2,[["local",0,4,0]],["return",0]]]}
labels={"format":"M1-labels-1","subject":subject,
        "definitions":[{"id":0,"label":"d0","parameters":["d0.x"],"entry_site":"d0.entry","sites":["n0","n1","n2"]},
                       {"id":1,"label":"d1","parameters":["d1.y","d1.z"],"entry_site":None,"sites":["n0"]}],
        "origins":[[0,0,None,"entry","d0.entry"],[1,0,0,"n0","d0.n0"],[2,0,1,"n1","d0.n1"],
                   [3,0,2,"n2","d0.n2"],[4,1,0,"n0","d1.n0"]],"constants":[]}
header=(base/"runtime/m1_runtime.h").read_bytes()
names="m1_open m1_admit m1_enter m1_arguments m1_local m1_call m1_return_value m1_leave m1_release m1_project m1_diagnostic m1_close".split()
rows=[m1_inputs.prototype(header,name,i) for i,name in enumerate(names)]
members={str(f.relative_to(repo)):m1_inputs.identity(f.read_bytes()) for f in (base/"runtime").glob("m1_*.c")}
c=m1_inputs.Checked("synthetic",form,labels,"synthetic",header,rows,{},{"runtime":"synthetic"},{"required_runtime_patch":"synthetic"},members)

def trial(label,old=None,new=None):
    def emit(*args):
        cs,mapping=m1_emit.emit(*args)
        if old:
            assert len(old)==len(new) and cs.count(old)==1,old
            cs=cs.replace(old,new)
        return cs,mapping
    with patch.object(m1_print,"emit",emit):
        try:
            out,receipt=m1_print.publication(c)
        except m1_inputs.Refusal as ex:
            return {"control":label,"refused":ex.detail}
    cs=out["program.c"]
    m=json.loads(out["source-map.json"])
    rr=m["owner_cells"]["d0_t1"]["release_range"]
    row=next(q for q in m["instructions"] if q["definition"]==0 and q["opcode"]=="return")
    return {"control":label, "status":receipt["status"],"release_order":row["continuations"]["release_order"],
            "mapped_d0_t1":cs[rr["start"]:rr["end"]].decode().strip(),
            "actual":[x.strip() for x in cs.decode().splitlines() if 'printed_release(flow, &cells->d0_' in x]}
a=b"m1_local(flow->run, frame, ((size_t)2ULL), ((size_t)0ULL), &cells->d0_t0);"
b=b"printed_release(flow, &cells->d0_t1);"
print(json.dumps([trial("nominal"),trial("wrong slot",a,a.replace(b"0ULL",b"1ULL")),
                  trial("wrong cleanup",b,b.replace(b"_t1",b"_t0"))],indent=2))
