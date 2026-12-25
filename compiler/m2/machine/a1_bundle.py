"""Emit the seven translation units for the checked G2 recipe, before compilation."""
from pathlib import Path
from a1_emit import DEPTH,E3_PROFILES,E4_PROFILES,ROOT,decode,emit,digest,encode,require,prepare,edition,uses_calls,SELECTOR
import argparse

UNITS={"m1_nat":"m1_nat.c","m1_admission":"a1_nat.c","m1_runtime":"a1_runtime.c",
       "m1_records":"a1_records.c","child":"../integration/child.c","live":"live.c"}
HEADERS=("a1.h","a1_nat.h","a1_case.h","a1_analysis.h","a1_rules.h","a1_order.h","a4_nat.h","a4_event.h","a1_note.h","m1_internal.h","m1_nat.h","m1_runtime.h","live.h")
NOTE="-DLOOM_NOTE" # a program that keeps no record and says at its end what it claims (runtime/a1_note.h). Only the argument `note` gives this flag
LATER={"a1_order.h":"-DLOOM_A2","a1_case.h":"-DLOOM_A3","a1_analysis.h":"-DLOOM_A3","a1_rules.h":"-DLOOM_A3","a4_nat.h":"-DLOOM_A4","a4_event.h":"-DLOOM_A4","a1_note.h":NOTE} # no image without this flag includes it, and the reader of the build refuses an unused file
# Text that goes behind a unit's own under a flag. So an image has the same seven units in every edition.
BEHIND={"m1_admission":("a4_nat.c","-DLOOM_A4")}
def bundle(raw,mode,plant,fill,keep=None,depth=DEPTH,note=False):
    generated,meta=emit(raw,mode,plant,keep,depth)
    if note:
        require(meta["profile"] in E3_PROFILES and mode=="production" and not plant,"a program without a record: editions 3 and 4, production")
        meta["flags"].append(NOTE)
    directory=ROOT/"runtime"
    prefix=b"#define LOOM_A1 1\n"
    for flag in meta["flags"][2:]:
        key,_,value=flag[2:].partition("=")
        prefix+=("#define "+key+" "+(value or "1")+"\n").encode()
    require(isinstance(fill,int) and 0<=fill<=2**63-1 and (mode=="development")==bool(fill),"stack fill")
    prefix+=("#define A1_FILL "+str(fill)+"\n#define A1_DEPTH "+str(depth)+"\n").encode()
    result={name:(directory/name).read_bytes() for name in HEADERS if name not in LATER or LATER[name] in meta["flags"]}
    # Specialize just the guard definition. No mode switch in a generated unit.
    guard=("#if "+SELECTOR).encode()
    require(result["a1.h"].count(guard)==1,"guard definition")
    result["a1.h"]=result["a1.h"].replace(guard,b"#if "+(b"1" if mode=="development" else b"0"))
    result.update({stem+".c":prefix+(directory/src).read_bytes() for stem,src in UNITS.items()})
    for stem,(src,flag) in BEHIND.items():
        if flag in meta["flags"]: result[stem+".c"]+=(directory/src).read_bytes()
    result["program.c"]=prefix+generated
    meta.update(fill_bytes=fill,sources={name:digest(b) for name,b in result.items()},
                edition="M2-live-2",control=plant,arm=None,fault_twin=None)
    return result,meta

# Full frame bytes for the pinned Windows recipe, including saved registers
# and return address. Sizing is provisional. Check every measured frame
# before emitting a final image, independently of the site count.
PROBE_BOUNDARY=4000
# What the C runtime, the child and the system may need below the last frame.
# An assumption, so provisional.
STACK_MARGIN=1<<20
# The stack that the linker reserves if nothing else is said. The check of the image takes the real number from its header.
STACK_RESERVE=2<<20

def generated(raw):
    """Each generated function in the image, with its calls of generated functions in code order.

    The compiler keeps every printed function, also one that nothing calls. The
    entry is root, and it is printed again as definition_0 if a definition calls it.
    A self tail call is a jump in its function, so it is not in the list. In E4 neither is
    a call that is handed over: the driver group_N has it, in the frame's place.
    """
    data=decode(raw)
    if not uses_calls(data):
        return {"root":[]}
    import arms
    import calls
    if not (tree:=calls.lowered(raw)): # it only reports
        return {"root":[]}
    definitions,nodes,_=tree
    first=0 if calls.entry_called(definitions,nodes) else 1
    plan=handing(data,definitions,nodes)
    def called(f,top):
        gone=arms.tail_calls(f,definitions[f],nodes)|calls.handed_over(f,definitions[f],nodes,top,plan is not calls.NO_GROUPS)
        return [calls.called_through(nodes[i],plan) for i in definitions[f].sites if nodes[i].op=="call" and i not in gone]
    drivers={"group_"+str(g.number):["definition_"+str(f) for _,f in g.ways] for g in plan[0].values()}
    return {"root":called(0,True),**{"definition_"+str(f):called(f,False) for f in range(first,len(definitions))},**drivers}

def handing(data,definitions,nodes):
    """The groups of definitions that hand calls over (arms.groups). Only E4 has them."""
    import arms
    import calls
    if data["context"]["descriptors"]["profile"] not in E4_PROFILES:
        return calls.NO_GROUPS
    return arms.groups(definitions,nodes,calls.entry_called(definitions,nodes))

def jumping(raw):
    """The generated functions that hold a self tail jump."""
    data=decode(raw)
    if not uses_calls(data):
        return []
    import arms
    import calls
    if not (tree:=calls.lowered(raw)):
        return []
    definitions,nodes,_=tree
    again={f for f,d in enumerate(definitions) if arms.tail_calls(f,d,nodes)}
    name=lambda f:"definition_"+str(f)
    printed=generated(raw)
    return (["root"] if 0 in again else [])+[name(f) for f in sorted(again) if name(f) in printed]

def call_sites(raw):
    """For each generated function: how many parameters its definition has, the sites that jump, each with the cells that it releases first, in order,
    and the sites that call, each with its callee.

    A site is decided by itself: one definition can jump at one site and call at another (S3 B09). The number of a site is the one that the
    printed function gives to the runtime. `match`: the node of a definition by rules, or None.
    `hands`: the sites that hand their call over, which release the same cells. A driver has only calls, each with the site that it is for.
    """
    data=decode(raw)
    if not uses_calls(data):
        return {}
    import arms
    import calls
    if not (tree:=calls.lowered(raw)):
        return {}
    definitions,nodes,_=tree
    plan=handing(data,definitions,nodes)
    rows={}
    for f,name in [(0,"root"),*((f,"definition_"+str(f)) for f in range(len(definitions)))]:
        d=definitions[f]
        jumps=arms.tail_calls(f,d,nodes)
        hands=calls.handed_over(f,d,nodes,name=="root",plan is not calls.NO_GROUPS)
        again=jumps|hands
        # S3 B09: the binders, inner first, then the parameters from the last to the first. From the root down, so not as arms.leaving does it.
        held,left={},[(d.root,tuple(reversed(range(len(d.parameters)))))]
        while left:
            i,cells=left.pop()
            node=nodes[i]
            if i in again:
                held[i]=list(cells)
            elif node.op=="let":
                left.append((node.args[1],(node.binding,*cells)))
            elif node.op==arms.OP:
                left.extend((body,(*node.binders[k:k+1],*cells)) for k,body in enumerate(node.args[1:]))
            elif node.op==arms.RULES:
                # S3 B10: the variables of the head that matches, from the last to the first. A place without one has no cell of its own.
                left.extend((body,(*(p.cell for p in reversed(head) if p.variable is not None),*cells)) for head,body in zip(node.heads,node.args))
        rows[name]=dict(parameters=len(d.parameters),jumps=sorted(jumps),hands=sorted(hands),releases=sorted([i,c] for i,c in held.items()),
            match=d.root if nodes[d.root].op==arms.RULES else None,
            calls=sorted([i,calls.called_through(nodes[i],plan)] for i in d.sites if nodes[i].op=="call" and i not in again))
    for g in plan[0].values():
        rows["group_"+str(g.number)]=dict(parameters=0,jumps=[],hands=[],releases=[],match=None,calls=[[i,"definition_"+str(f)] for i,f in g.ways])
    return {name:rows[name] for name in generated(raw)}

def handed(raw):
    """The calls that are handed over, for the manifest: the generated function, the site's number there, the site's name in the program, and the definition
    that it calls. An entry that a call opens stands here as definition_0; as root it makes its last call like any other."""
    import calls
    rows=call_sites(raw)
    if not any(row["hands"] for row in rows.values()):
        return []
    definitions,nodes,_=calls.lowered(raw)
    return [[name,i,definitions[nodes[i].definition].name+"."+nodes[i].occ,definitions[nodes[i].callee].name] for name,row in rows.items() for i in row["hands"]]

def through(total,frames,called):
    """Add the sums of the drivers to a layer of sums, and say which member each takes.

    A driver is no layer of its own: it stands between a call and the definition
    that has the frame, one member of its group at a time. So its sum is its own
    frame and the largest of the same layer.
    """
    member={g:max(called[g],key=lambda f:total[f]) for g in called if g.startswith("group_")}
    total.update({g:frames[g]+total[f] for g,f in member.items()})
    return member

def deepest(frames,called):
    """How many frames may be open at once: as many as always fit, whichever functions they are of, and DEPTH at least.

    The room is the reserve without the margin and without the largest fill, so both modes get one number. A program
    whose calls form no cycle can have a longest chain. If that fits, no more than its length is ever asked for.
    """
    room=STACK_RESERVE-STACK_MARGIN-PROBE_BOUNDARY
    met={"root"} # and what it can reach. A cycle that nothing enters would grow without end
    waiting=["root"]
    while waiting:
        new=set(called[waiting.pop()])-met
        met|=new
        waiting+=new
    called={f:called[f] for f in met}
    total={f:frames[f] for f in met}
    through(total,frames,called)
    depth=1
    while True:
        longer={f:frames[f]+max((total[g] for g in called[f]),default=0) for f in met}
        through(longer,frames,called)
        if longer==total or longer["root"]>room:
            return max(depth,DEPTH)
        total=longer
        depth+=1

def stack_walk(frames,called,depth=DEPTH):
    """B and one chain that reaches it: the largest sum of frames over at most `depth` calls from root, root included.

    Layer k holds, for each function, the largest sum over chains of at most k
    frames that start there. Each layer uses only the one before, so a cycle of
    calls is counted as often as the depth allows, and no more.
    """
    total=dict(frames)
    last=through(total,frames,called)
    steps=[]
    for _ in range(depth-1):
        step={f:max(c,key=lambda g:total[g]) for f,c in called.items() if c}
        longer={f:frames[f]+(total[step[f]] if f in step else 0) for f in called}
        step.update(through(longer,frames,called))
        for f in called:
            require(longer[f]<2**63,"stack bound overflow at "+f)
        if all(longer[f]==total[f] for f in called):
            break
        steps.append(step)
        total=longer
    walk=["root"]
    for step in [*reversed(steps),last]:
        # The layer of a definition is that of its driver, so this step has both.
        if walk[-1].startswith("group_"):
            walk.append(step[walk[-1]])
        if walk[-1] not in step:
            break
        walk.append(step[walk[-1]])
    require(sum(frames[f] for f in walk)==total["root"],"stack walk")
    return total["root"],walk

def stack_bound(frames,called,depth=DEPTH):
    return stack_walk(frames,called,depth)[0]

def finish(raw,mode,plant,frames,fill_frame,keep=None,note=False):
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
    depth=deepest(frames,called) if decode(raw)["context"]["descriptors"]["profile"] in E3_PROFILES else DEPTH
    units,meta=bundle(raw,mode,plant,fill,keep,depth,note)
    bound,walk=stack_walk(frames,called,depth)
    meta.update(B=bound,calls=called,frames=frames,S_fill=fill_frame,jumps=jumping(raw),
                stack=dict(D=depth,M=STACK_MARGIN,provisional=["D","M"],walk=walk))
    if decode(raw)["context"]["descriptors"]["profile"] in E4_PROFILES:
        meta["hands"]=handed(raw)
    return units,meta

def measured(text):
    name,_,size=text.partition("=")
    return name,int(size)

def measurements(pairs):
    """The --frame pairs as a map. A name given twice is refused, also with equal bytes: a map would keep one."""
    frames={}
    for name,size in pairs:
        require(name not in frames,"more than one frame for "+name)
        frames[name]=size
    return frames

def single(values,option):
    """The value of an option given at most once, or None. A repeat is refused, also an equal one: the last would win."""
    require(len(values)<=1,"more than one "+option)
    return values[0] if values else None

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("mode",choices=("production","development"))
    p.add_argument("--plant",action="append",default=[],help="at most once")
    p.add_argument("--frame",type=measured,action="append",default=[],metavar="FUNCTION=BYTES",
                   help="once for each generated function; a name given twice is refused")
    p.add_argument("--fill-frame",type=int,action="append",default=[],help="at most once")
    args=p.parse_args()
    raw=args.source.read_bytes()
    plant=single(args.plant,"--plant")
    fill_frame=single(args.fill_frame,"--fill-frame")
    frames=measurements(args.frame)
    kept=[]
    if not frames or fill_frame is None:
        units,meta=bundle(raw,args.mode,plant,max(frames.values(),default=1) if args.mode=="development" else 0,kept.append)
        meta["sizing_only"]=True
    else:
        units,meta=finish(raw,args.mode,plant,frames,fill_frame,kept.append)
    args.out.mkdir()
    for name,b in units.items():
        (args.out/name).write_bytes(b)
    (args.out/"manifest.json").write_bytes(encode(meta))
    for record in kept: # the build's own record, with the digest that the manifest has
        (args.out/"export.p2").write_bytes(record)
    (args.out/"subject.json").write_bytes(prepare(raw,"ordinary")[0])
if __name__=="__main__":
    main()
