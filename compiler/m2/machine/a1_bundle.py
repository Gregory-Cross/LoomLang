"""Emit the seven translation units for the checked G2 recipe, before compilation."""
from pathlib import Path
from a1_emit import ROOT,emit,digest,encode,require,prepare,edition,SELECTOR
import argparse

UNITS={"m1_nat":"m1_nat.c","m1_admission":"a1_nat.c","m1_runtime":"a1_runtime.c",
       "m1_records":"a1_records.c","child":"../integration/child.c","live":"live.c"}
HEADERS=("a1.h","a1_nat.h","m1_internal.h","m1_nat.h","m1_runtime.h","live.h")
def bundle(raw,mode,plant,fill):
    generated,meta=emit(raw,mode,plant)
    directory=ROOT/"runtime"
    prefix=b"#define LOOM_A1 1\n"
    for flag in meta["flags"][2:]:
        key,_,value=flag[2:].partition("=")
        prefix+=("#define "+key+" "+(value or "1")+"\n").encode()
    require(isinstance(fill,int) and 0<=fill<=2**63-1 and (mode=="development")==bool(fill),"stack fill")
    prefix+=("#define A1_FILL "+str(fill)+"\n").encode()
    result={name:(directory/name).read_bytes() for name in HEADERS}
    # Specialize just the guard definition. No mode switch in a generated unit.
    guard=("#if "+SELECTOR).encode()
    require(result["a1.h"].count(guard)==1,"guard definition")
    result["a1.h"]=result["a1.h"].replace(guard,b"#if "+(b"1" if mode=="development" else b"0"))
    result.update({stem+".c":prefix+(directory/src).read_bytes() for stem,src in UNITS.items()})
    result["program.c"]=prefix+generated
    meta.update(fill_bytes=fill,sources={name:digest(b) for name,b in result.items()},
                edition="M2-live-2",control=plant,arm=None,fault_twin=None)
    return result,meta

# Full frame bytes for the pinned Windows recipe, including saved registers
# and return address. Sizing is provisional. Check both measured frames
# before emitting a final image, independently of the site count.
PROBE_BOUNDARY=4000

def finish(raw,mode,plant,frame,fill_frame):
    require(type(frame) is int and 0<frame<2**63 and type(fill_frame) is int,"frame measurements")
    require(frame<PROBE_BOUNDARY,"root frame reaches stack probe boundary")
    require(fill_frame<PROBE_BOUNDARY,"fill frame reaches stack probe boundary")
    fill=frame if mode=="development" else 0
    require((fill_frame>=fill and fill_frame>0) if fill else fill_frame==0,"fill measurement")
    units,meta=bundle(raw,mode,plant,fill)
    meta.update(B=frame,root_frame=frame,S_fill=fill_frame)
    return units,meta

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("mode",choices=("production","development"))
    p.add_argument("--plant")
    p.add_argument("--frame",type=int)
    p.add_argument("--fill-frame",type=int)
    args=p.parse_args()
    raw=args.source.read_bytes()
    if args.frame is None or args.fill_frame is None:
        units,meta=bundle(raw,args.mode,args.plant,(args.frame or 1) if args.mode=="development" else 0)
        meta["sizing_only"]=True
    else:
        units,meta=finish(raw,args.mode,args.plant,args.frame,args.fill_frame)
    args.out.mkdir()
    for name,b in units.items():
        (args.out/name).write_bytes(b)
    (args.out/"manifest.json").write_bytes(encode(meta))
    (args.out/"subject.json").write_bytes(prepare(raw,"ordinary")[0])
if __name__=="__main__":
    main()
