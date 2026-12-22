"""Three alternatives built *after* FIRST-FREEZE.sha256 was sealed.

Only the read model below claims observations: no physical REF access is
invented when a cached tag or collected path is used by the logical matcher.
"""
from reference import Values, MAX_DEPTH, require, test


def ordered_with(read, heads, args, choices, accesses):
    """Separate iterative ordered interpreter over an indicated fact provider."""
    attempts=[]
    found=None
    subst={}
    for i, row in enumerate(heads):
        tests=[]
        captures={}
        fail=None
        for pos, pat in enumerate(row,1):
            depth=0
            val=args[pos-1]
            while True:
                require(depth <= MAX_DEPTH, "CAPPED planned depth")
                if pat[0]=="var":
                    captures[pat[1]]=val
                    tests.append(["bind",pos,depth,pat[1],val])
                    break
                expected=(pat[1],choices[pat[1]],pat[2])
                got=read("case-header",i,pos,depth,val)
                why=test(got,expected)
                tests.append(["tag",pos,depth,expected,got,why])
                if why!="agree":
                    fail=pos
                    break
                val=read("payload-slot",i,pos,depth,val)
                tests.append(["slot",pos,depth,0,val])
                depth+=1
                if not pat[3]:
                    got=read("empty-header",i,pos,depth,val)
                    ok=got==("tuple",0)
                    tests.append(["empty",pos,depth,got,ok])
                    if not ok:
                        fail=pos
                    break
                pat=pat[3][0]
            if fail is not None:
                break
        obs={"rule":i,"failed_position":fail,"tests":tests}
        if fail is not None:
            obs["discarded"]=captures
            attempts.append(obs)
        else:
            attempts.append(obs)
            found,subst=i,captures
            break
    return {"rule":found,"bindings":subst,"attempts":attempts,"accesses":accesses}


def lazy_tag(heads, args, choices):
    """On first demand for a tag at a position/path, read and cache it."""
    actual=Values(args)
    tags={}
    def get(op,rule,pos,depth,v):
        if op!="case-header":
            return actual.read(op,rule,pos,depth,v)
        key=pos,depth
        if key not in tags:
            tags[key]=actual.read(op,rule,pos,depth,v)
        return tags[key]
    return ordered_with(get,heads,args,choices,actual.events)


def eager_tree(heads,args,choices):
    """Interpret the once-per-part decision tree without materializing copies.

    At each position inspect relevant pattern prefixes independent of
    matches/failures at other positions. Walk matching tag branches, reading
    each needed payload at most once. Store values of observations taken in
    classification phase, and *only* use these facts to recover the ordered
    logical matcher. Nullary or variable leaves terminate their own prefix.
    """
    actual=Values(args)
    headers={}
    slots={}
    for pos,start in enumerate(args,1):
        active=[head[pos-1] for head in heads if head[pos-1][0]=="con"]
        path=0
        value=start
        while active:
            require(path<=MAX_DEPTH,"CAPPED planned tree")
            # A general header may serve both case dispatch and empty tests.
            kind="case-header" if any(p is not None for p in active) else "empty-header"
            h=actual.read(kind,None,pos,path,value)
            headers[pos,path]=h
            match=[p for p in active if p is not None and
                   h[0]=="case" and h[1:]==(p[1],choices[p[1]],p[2])]
            if not match:
                break
            value=actual.read("payload-slot",None,pos,path,value)
            slots[pos,path]=value
            active=[(p[3][0] if p[3] else None) for p in match
                    if not p[3] or p[3][0][0]=="con"]
            path+=1
    def replay(op,rule,pos,depth,v):
        return (slots if op=="payload-slot" else headers)[pos,depth]
    return ordered_with(replay,heads,args,choices,actual.events)


def compile_segment(head, choices):
    """Emit contiguous head instructions, with a common fail continuation."""
    code=[]
    for pos,p in enumerate(head,1):
        d=0
        while p[0]=="con":
            code.append(("tag",pos,d,(p[1],choices[p[1]],p[2])))
            code.append(("slot",pos,d,None))
            d+=1
            if not p[3]:
                code.append(("empty",pos,d,None))
                break
            p=p[3][0]
        else:
            code.append(("bind",pos,d,p[1]))
    return code


def bytecode(heads,args,choices):
    """Source-order bytecode with a shared failure dispatcher.

    Sharing is control-code only. Every field access is still executed at
    its source attempt under the live match activation.
    """
    actual=Values(args)
    attempts=[]
    for i,head in enumerate(heads):
        code=compile_segment(head,choices)
        outcome=[]
        locals_={}
        failed=None
        v=None
        oldpos=0
        for op,pos,d,im in code:
            if pos!=oldpos:
                v=args[pos-1]
                oldpos=pos
            if op=="bind":
                locals_[im]=v
                outcome.append(["bind",pos,d,im,v])
            elif op=="tag":
                h=actual.read("case-header",i,pos,d,v)
                status=test(h,im)
                outcome.append(["tag",pos,d,im,h,status])
                if status!="agree":
                    failed=pos
                    break
            elif op=="slot":
                v=actual.read("payload-slot",i,pos,d,v)
                outcome.append(["slot",pos,d,0,v])
            elif op=="empty":
                h=actual.read("empty-header",i,pos,d,v)
                ok=h==("tuple",0)
                outcome.append(["empty",pos,d,h,ok])
                if not ok:
                    failed=pos
                    break
            else:
                raise AssertionError(op)
        row={"rule":i,"failed_position":failed,"tests":outcome}
        if failed is None:
            attempts.append(row)
            return {"rule":i,"bindings":locals_,"attempts":attempts,"accesses":actual.events}
        row["discarded"]=locals_
        attempts.append(row)
    return {"rule":None,"bindings":{},"attempts":attempts,"accesses":actual.events}


PLANS={"lazy-tag":lazy_tag,"once-tree":eager_tree,"ordered-bytecode":bytecode}
