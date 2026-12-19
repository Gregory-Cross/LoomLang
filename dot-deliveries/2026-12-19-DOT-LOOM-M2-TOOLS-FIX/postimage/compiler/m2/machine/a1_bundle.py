"""Emit the seven translation units for the checked G2 recipe, before compilation."""
from pathlib import Path
from a1_emit import ROOT,decode,emit,digest,encode,require,prepare,edition,SELECTOR
from graphlib import TopologicalSorter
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
# and return address. Sizing is provisional. Check every measured frame
# before emitting a final image, independently of the site count.
PROBE_BOUNDARY=4000

def generated(raw):
    """Each generated function in the image, with its calls of generated functions in code order.

    The compiler keeps every printed function, also one that nothing calls. The
    entry is root, and it is printed again as definition_0 if a definition calls it.
    """
    data=decode(raw)
    if len(data["program"]["definitions"])==1:
        return {"root":[]}  # the emitter refuses a definition that calls itself
    import calls
    definitions,nodes,_=calls.resolve(calls.read(data))
    called=[[nodes[i].callee for i in d.sites if nodes[i].op=="call"] for d in definitions]
    first=0 if any(0 in c for c in called) else 1
    printed={"root":called[0],**{f:called[f] for f in range(first,len(called))}}
    name=lambda f:f if f=="root" else "definition_"+str(f)
    return {name(f):[name(g) for g in c] for f,c in printed.items()}

def stack_bound(frames,called):
    """B: the largest sum of frames over a chain of calls from root, root included."""
    chain={}
    for f in TopologicalSorter({f:set(c) for f,c in called.items()}).static_order():  # callees first, and a cycle raises
        chain[f]=frames[f]+max((chain[g] for g in called[f]),default=0)
        require(chain[f]<2**63,"stack bound overflow at "+f)
    return chain["root"]

def finish(raw,mode,plant,frames,fill_frame):
    called=generated(raw)
    require(type(frames) is dict and type(fill_frame) is int,"frame measurements")
    for f in sorted(called.keys()|frames.keys()):
        require(f in frames,"no frame for generated function "+f)
        require(f in called,"frame for a function that is not generated: "+f)
        require(type(frames[f]) is int and frames[f]>0,"frame measurement of "+f)
        require(frames[f]<PROBE_BOUNDARY,f+" frame reaches stack probe boundary")
    require(fill_frame<PROBE_BOUNDARY,"fill frame reaches stack probe boundary")
    fill=max(frames.values()) if mode=="development" else 0
    require((fill_frame>=fill and fill_frame>0) if fill else fill_frame==0,"fill measurement")
    units,meta=bundle(raw,mode,plant,fill)
    meta.update(B=stack_bound(frames,called),calls=called,frames=frames,S_fill=fill_frame)
    return units,meta

def measured(text):
    name,_,size=text.partition("=")
    return name,int(size)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("mode",choices=("production","development"))
    p.add_argument("--plant")
    p.add_argument("--frame",type=measured,action="append",default=[],metavar="FUNCTION=BYTES",
                   help="once for each generated function")
    p.add_argument("--fill-frame",type=int)
    args=p.parse_args()
    frames={}
    for name,size in args.frame:
        if name in frames:
            p.error("duplicate --frame for "+name)
        frames[name]=size
    raw=args.source.read_bytes()
    if not frames or args.fill_frame is None:
        units,meta=bundle(raw,args.mode,args.plant,max(frames.values(),default=1) if args.mode=="development" else 0)
        meta["sizing_only"]=True
    else:
        units,meta=finish(raw,args.mode,args.plant,frames,args.fill_frame)
    args.out.mkdir()
    for name,b in units.items():
        (args.out/name).write_bytes(b)
    (args.out/"manifest.json").write_bytes(encode(meta))
    (args.out/"subject.json").write_bytes(prepare(raw,"ordinary")[0])
if __name__=="__main__":
    main()
