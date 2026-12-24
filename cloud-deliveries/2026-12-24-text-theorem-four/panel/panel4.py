"""Random programs of several definitions without rules, with calls among them: does `accepts` take the emitter's text? Does the image write the
evaluator's record byte for byte? And what did the runs really reach?
  panel4.py TREE EVALUATOR OUT make PROGRAMS SEED         documents, texts and the list for textcheck; says what was refused or only reports
  panel4.py TREE EVALUATOR OUT check TEXTCHECK FROM TO    textcheck on these programs
  panel4.py TREE EVALUATOR OUT images FROM TO             images of the programs FROM..TO that have a text, appends to starts.jsonl and counts.jsonl
  panel4.py TREE EVALUATOR OUT plant FROM TO N TEXTCHECK  N faults of each kind in the texts of images
  panel4.py TREE EVALUATOR OUT sum                        adds up counts.jsonl"""
import sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"tools3"))
from image import *
import random, copy, collections, subprocess, re, time, calls, arms
from concurrent.futures import ThreadPoolExecutor
C=collections.Counter; OUT=Path(sys.argv[3]); run.LIMIT=200_000_000; run.SECONDS=100; CAP=1500; GUARD=64
# ---- programs
POOL={"zero":0,"one":1,"two":2,"three":3,"big one":2**70,"e":["tuple",[]],"t":["tuple",["three","zero","e"]],"c":["case","mark",5,2,"t"],"c4":["case","mark",5,4,"three"],
 "n0":["case","option",2,0,"e"],"s1":["case","option",2,1,"c"],"seven":7,"o2":["case","order",3,2,"e"]}
INPUT={"four":4,"five":5,"six":6,"seventy":70,"ninety":90}
COUNT={"mark":5,"option":2,"Zed":1,"order":3,"truth":2,"never":0}
DEF=["main","main-2","main_2","Main","entry","f","g","F","Zed","zed","a-1","a b","_","-"," ","0","10","9","root","definition_1","if","x","n","body","stop","n1","A","a","M1_DONE","h"]
ODD=["\u00e9","e\u0301","\U0001d538","\uffee","%s","??/","\u6b63","{","a,b","//","+"]              # the emitter writes them in octal; `read` takes only letters, digits, blank and _ . -
SITE=[f"{a}{b}" for a in "abcxyz_" for b in ("","-1"," 2","_q","33")]+["if","0","10","9","main","f","g","root"]
PARAM=["p","n","acc","Z","0p","p q","p-1","b0","_p","10"]
def program(R,wild,ground,odd=False):
    nd=R.choices([1,2,3,4],[1,3,4,4])[0]; names=R.sample(DEF+ODD*2*odd,nd); entry=names[0]; rest=names[1:]; idle=[]
    if len(rest)>1 and R.random()<.3 or rest and R.random()<.06: idle=[rest.pop()]
    order=[entry]+rest; groups=[]                                          # each calls itself or its group on the way down, and later groups anywhere
    while order: k=R.choices([1,2,3],[5,5,2])[0]; groups.append(order[:k]); order=order[k:]
    groups=[idle]*bool(idle)+groups
    params={d:R.sample(PARAM+ODD[:4]*odd,1 if d==entry else R.randint(1,3)) for d in names}; counter={d:R.randrange(len(params[d])) for d in names}
    used=set(); defs={}
    for gi,group in enumerate(groups):
        later=[d for g in groups[gi+1:] for d in g]
        for me in group:
            free=[x for x in SITE+ODD*odd if x not in params[me]]+[f"n{i}" for i in range(3000)]; R.shuffle(free); sites=[]; base=[f"{me}.{p}" for p in params[me]]; count=base[counter[me]]
            endless=R.random()<.05; ring=group[(group.index(me)+1)%len(group)] if len(group)>1 else None
            def put(item): s=free.pop(); sites.append((s,item)); return s
            def lit(l): used.add(l); return put(["literal",l])
            def leaf(scope): return put(["local",R.choice(scope)]) if R.random()<.6 else lit(R.choice([*POOL,"one","two","three","seven","t"]))
            def split(n,k): n=max(n,0); c=sorted(R.randrange(n+1) for _ in range(k-1)); return [b-a for a,b in zip([0]+c,c+[n])]
            def call(to,scope,n,down,first=None):
                """first: a tree of one argument that isn't the counter, if there is such a place."""
                parts=split(n,len(params[to])); args=[]
                for j,m in enumerate(parts):
                    if j==counter[to] and not wild:
                        if down: args.append(put(["local",count]) if endless else put(["prim","sub",[put(["local",count]),lit("one")]]))
                        else: args.append(put(["local",f"{entry}.{params[entry][0]}"]) if me==entry and R.random()<.6 else lit(R.choice(["one","two","three"])) if R.random()<.9 else tree(1,scope))
                    elif first: args.append(first()); first=None
                    else: args.append(tree(m,scope))
                return put(["call",to,args])
            def tree(n,scope,operand=False):
                if n<=0: return leaf(scope)
                f=R.choice(["let","prim","shared","tuple","get","length","case"]+["case_of"]*3+(["call"]*3 if later or wild else []))
                if operand and f in ("case_of","let") and not (wild and R.random()<.04): f=R.choice(["tuple","call"]) if later else "tuple"     # the screen
                n-=1
                if f=="call": return call(R.choice(names if wild else later),scope,n,False)
                if f=="let": a,b=split(n,2); s=free.pop(); x=tree(a,scope); sites.append((s,["let",x,tree(b,scope+[f"{me}.{s}"])])); return s
                if f=="prim": a,b=split(n,2); return put(["prim",R.choice(["add","sub","compare"]),[tree(a,scope,1),tree(b,scope,1)]])
                if f=="shared": x=tree(n//2,scope,1); return put(["prim",R.choice(["add","sub","compare"]),[x,x]])
                if f=="tuple": k=R.randrange(4); return put(["tuple",[tree(m,scope) for m in split(n,k)] if k else []])
                if f=="get": a,b=split(n,2); return put(["get",tree(a,scope,1),tree(b,scope,1) if R.random()<.5 else lit(R.choice(["zero","one"]))])
                if f=="length": return put(["length",tree(n,scope,1)])
                if f=="case": c=R.choice([c for c in COUNT if COUNT[c]]); return put(["case",c,R.randrange(COUNT[c]),tree(n,scope)])
                return choice(n,scope,tree)
            def choice(n,scope,path):
                s=free.pop(); c=R.choice(list(COUNT)); k=R.randrange(COUNT[c]+1); alts=R.sample(range(COUNT[c]),k); other=k<COUNT[c] or R.random()<.3
                parts=split(n,1+k+other); a=tree(parts[0],scope)
                if COUNT[c] and R.random()<.8: a=put(["case",c,R.choice(alts) if alts and R.random()<.75 else R.randrange(COUNT[c]),a])
                arms=[[j,path(m,scope+[f"{me}.{s}.b{i}"])] for i,(j,m) in enumerate(zip(alts,parts[1:]))]
                sites.append((s,["case_of",a,c,arms,path(parts[-1],scope) if other else None])); return s
            def again(n,scope):
                """The way down. In a group each calls the next one at least once, so that the ring closes."""
                nonlocal ring
                to=ring if ring and R.random()<.6 else R.choice([me]*len(group)+group); ring=None if to==ring else ring
                return call(to,scope,n,True)
            def tail(n,scope):
                f=R.choice(["call"]*4+["let","let","choice"]) if n>0 else "call"
                if f=="call": return again(n,scope)
                if f=="let": a,b=split(n-1,2); s=free.pop(); x=tree(a,scope) if R.random()<.7 or not params[me][1:] else again(0,scope); sites.append((s,["let",x,tail(b,scope+[f"{me}.{s}"])])); return s
                return choice(n-1,scope,tail)
            def wait(n,scope):
                f=R.choice(["prim","prim","shared","init","init","subject","argument","argument","tuple","get","length","case"]); n-=1; go=lambda: again(n//2,scope)
                if f=="prim": x=[go(),tree(n//2,scope,1)]; R.shuffle(x); return put(["prim",R.choice(["add","add","sub","compare"]),x])
                if f=="shared": x=go(); return put(["prim","add",[x,x]])
                if f=="init": s=free.pop(); x=go(); sites.append((s,["let",x,tree(n//2,scope+[f"{me}.{s}"])])); return s
                if f=="subject": s=free.pop(); x=go(); sites.append((s,["case_of",x,"order",[[1,tree(n//3,scope+[f"{me}.{s}.b0"])]],tree(n//3,scope)])); return s
                if f=="argument":
                    fit=[d for d in later+group if len(params[d])>1]
                    if fit: d=R.choice(fit); return call(d,scope,n//2,d in group,go)
                    if later: d=R.choice(later); return put(["call",d,[go()]])        # its counter then is what came back
                    f="tuple"
                if f=="tuple": x=[go()]+[tree(n//3,scope) for _ in range(R.randrange(3))]; R.shuffle(x); return put(["tuple",x])
                if f=="get": return put(["get",go(),lit("zero")])
                if f=="length": return put(["length",go()])
                return put(["case","option",1,go()])
            n=R.randrange(3,22)//(1+(nd>2))
            if wild or R.random()<.2: root=tree(n,base)
            else:
                a,b,c=split(n,3); s=free.pop(); step=tail if R.random()<.5 else wait
                test=put(["prim","compare",[put(["local",count]),lit("zero" if R.random()<.7 else "one")]]); low=lambda m,v=[]: tree(m,base+v)
                form=R.randrange(4)
                if form==0: arms,other=[[2,step(b,base+[f"{me}.{s}.b0"])]],low(c)
                elif form==1: arms,other=[[1,low(a,[f"{me}.{s}.b0"])],[0,low(c)]],step(b,base)
                elif form==2: arms,other=[[0,low(a)],[2,step(b,base)],[1,low(c)]],None
                else: arms,other=[[2,step(b,base)]],lit(R.choice(['zero','three','t']))
                sites.append((s,["case_of",test,"order",arms,other])); root=s
                w=R.random()
                if w<.2: v=free.pop(); x=low(2); sites.append((v,["let",x,root])); root=v
                elif w<.3: root=put(["tuple",[low(1),root]])
            head=next((g[0] for g in groups[gi+1:]),None)                  # the first of a group calls the head of the next group, mostly
            if head and me==group[0] and group is not idle and not any(it[0]=="call" and it[1]==head for _,it in sites) and R.random()<.9:
                v=free.pop(); x=call(head,base,3,False); sites.append((v,["let",x,root])); root=v
            R.shuffle(sites); defs[me]=dict(parameters=params[me],root=root,sites=dict(sites))
    if ground:                                                             # a fault for which the edition has a report: such an image only reports
        d,s=R.choice([(defs[d],x) for d in names for x,it in defs[d]["sites"].items() if it[0] in ("local","literal")]); used.add("one")
        d["sites"][s],d["sites"]["fault"]=["case",*R.choice([["zork",0],["order",3]]),"fault"],d["sites"][s]
    x=R.choices(["zero","one","two","three","four","five","six","seventy","ninety","t","o2"],[1,1,3,3,4,4,3,2,1,.5,.5])[0]; used.add(x)
    if len({"seventy","ninety"}&used)==0 and wild and R.random()<.3: used.add("six")
    def close(l): v=pool_all[l]; return {l}|{y for q in ((v[1] if v[0]=="tuple" else v[-1:]) if isinstance(v,list) else []) for y in close(q)}
    pool_all={**POOL,**INPUT}; pool={l:pool_all[l] for u in used for l in close(u)}; keys=sorted(pool); R.shuffle(keys)
    s=start({},"-",pool={k:pool[k] for k in keys},entry=entry); del s["pool"]["input"]; s["admissions"]=dict(h=x); s["selection"]=[entry,"entry",1]
    s["declarations"]=[["mark",5],["never",0],["Zed",1]]; d=list(names); R.shuffle(d); s["program"]=dict(entry=entry,definitions={k:defs[k] for k in d}); return s
# ---- what stands in a program
def kids(it):
    k=it[0]
    if k in ("local","literal"): return []
    if k=="let": return [("init",it[1]),("let body",it[2])]
    if k=="prim": return [("shared operand" if it[2][0]==it[2][1] else "operand",x) for x in it[2]]
    if k=="call": return [("argument",x) for x in it[2]]
    if k=="tuple": return [("tuple",x) for x in it[1]]
    if k in ("get","length"): return [("operand",x) for x in it[1:]]
    if k=="case": return [("payload",it[3])]
    return [("subject",it[1])]+[("arm",x) for _,x in it[3]]+([("else",it[4])] if it[4] is not None else [])
def places(p):
    """(definition, occurrence) of each call -> its callee, is it a jump, the places in its definition that it stands in"""
    out={}
    for d,q in p["definitions"].items():
        todo=[(q["root"],True,frozenset())]
        while todo:
            o,tail,inside=todo.pop(); it=q["sites"][o]
            if it[0]=="call": out[d,o]=(it[1],tail and it[1]==d,inside)
            for role,x in kids(it): todo.append((x,tail and role in ("let body","arm","else"),inside|{role}))
    return out
def jumps_said(t): return {tuple(m) for m in re.findall(r"a1_jump\(r,&f,(\d+)\)",t)}
def cyclic(p):
    to={d:{it[1] for it in q["sites"].values() if it[0]=="call"} for d,q in p["definitions"].items()}; r={d:set(v) for d,v in to.items()}
    for k in r:
        for i in r:
            if k in r[i]: r[i]|=r[k]
    live={p["entry"]}|r[p["entry"]]; return dict(self=any(d in to[d] for d in to),mutual=any(e!=d and d in r[e] and e in r[d] for d in r for e in r[d]),entry=any(p["entry"] in v for v in to.values()),idle=len(set(to)-live))
# ---- what a run reached, from the evaluator's lines
def reached(s,lines):
    where=places(s["program"]); c=C(); act={1:(1,(s["program"]["entry"],))}; cut=None; jumps=C(); top=1; last=None; per=C(); entered=set()
    for i,l in enumerate(lines):
        if l["kind"]=="private-structure":
            if l["transition"]=="analysis-select": c["path "+{"branch":"arm","else":"else","Q-CaseNone":"none"}[l["selection"]["kind"]]]+=1
            continue
        if l["kind"]!="private-event": continue
        last=l; a=l.get("activation") or 1; level,chain=act[a]
        if l["event"]!="call": continue
        to,jump,inside=where[l["definition"],l["occurrence"]]
        pub=[f["publication"] for f in l["fragments"] if "publication" in f]
        if level==GUARD and not jump and cut is None and any(f["phase"]=="FullHold" for f in l["fragments"]): cut=i
        if not pub: continue
        c["calls paid"]+=1; c["jumps" if jump else "waiting calls"]+=1
        for r in inside: c["call in "+r]+=1
        if to==s["program"]["entry"]: c["calls of the entry"]+=1
        if jump: jumps[level,chain]+=1; per["jumps"]+=1
        elif to==chain[-1]: c["waiting self calls"]+=1
        elif to in chain: c["mutual recursion"]+=1
        if to!=chain[-1] and "argument" in inside: c["another callee in an argument"]+=1
        act[pub[0]["activation"]]=(level,chain) if jump else (level+1,chain+(to,)); top=max(top,level+(not jump))
    end=lines[-1]["projection"]; c["deepest"]=top; c["most jumps in a run"]=per["jumps"]
    if "result" in end: c["end: value"]=1; return c,cut
    why=end["stop"].get("cause") or end["stop"].get("axis") or json.dumps(end["stop"]); c["end: "+why]=1
    if last is not None:
        if last["event"]=="call": c["stopped at a call"]+=1; c["stopped at a call, "+last["phase"]+(", jump" if where[last["definition"],last["occurrence"]][1] else ", waiting")]+=1
        if act[last.get("activation") or 1][0]>1: c["stopped inside a callee"]+=1
    return c,cut
def ask(s,o): return run.ask_evaluator(EVALUATOR,raw(s),o)
def lined(b): return [json.loads(l) for l in b.splitlines()]
def runs(s,R):
    for cap in (CAP,700,300,120):
        e=ask(dict(s,grant=dict(W=cap,C=3000)),"ordinary")
        if e[0]==0 and len(e[1])<6_000_000: break
    assert e[0]==0,e[2]
    ev=[l for l in lined(e[1]) if l["kind"]=="private-event" and l.get("committed_pair")]; w,c=ev[-1]["committed_pair"]; at=[l for l in ev if l["event"]=="call"]
    grants=[(w,c),(w+5,c+5),(max(w-1,0),c),(w,max(c-1,0)),(1,0),(w//2,c),(w*3//4,c)]+[(l["committed_pair"][0]-1,c) for l in R.sample(at,min(2,len(at)))]
    for i,(W,D) in enumerate(dict.fromkeys(grants)): yield dict(s,grant=dict(W=W,C=D)),i==0
    for after in ("before-quote","hold","commit"):
        for l in R.sample(at,min(2,len(at)))+R.sample(ev,min(1,len(ev))):
            t=copy.deepcopy(s); t["context"]["schedule"]=dict(selection=[l["definition"],l["occurrence"],l["visit"]],after=after,cause=R.choice(["host","host","stack guard"])); yield dict(t,grant=dict(W=w,C=c)),False
def guarded(x,o,cut_line,got):
    """The image's 65th frame. Its record must be the evaluator's for the plan 'stack guard after the hold of this call', but for the words of the plan."""
    t=copy.deepcopy(x); t["context"]["schedule"]=dict(selection=[cut_line["definition"],cut_line["occurrence"],cut_line["visit"]],after="hold",cause="stack guard"); want=ask(t,o)
    j=lambda v: json.dumps(v,separators=(",",":"),ensure_ascii=False,sort_keys=True).encode()
    return got[0]==0 and got[1].replace(b'"schedule":'+j(x["context"]["schedule"]),b"$")==want[1].replace(b'"schedule":'+j(t["context"]["schedule"]),b"$")
def judge(i,s):
    R=random.Random(f"runs {i}"); docs=list(runs(s,R)); prog=compiled.build(f"panel4 r{i}",docs[0][0],"production",[]); bad=[]; tot,full=C(),C(); deepest=most=0
    for x,whole in docs:
        for o in run.OBSERVERS:
            got=compiled.child(prog,compiled.emit.prepare(raw(x),o)[1]); want=ask(x,o); tot["runs"]+=1
            if o=="ordinary": lines=lined(want[1]); c,cut=reached(x,lines); hit=lines[cut] if cut is not None else None
            if got==want and want[0]==0:
                tot["equal"]+=1
                if hit and lines[-1]["projection"].get("stop",{}).get("cause")!="stack guard": bad.append((i,"level 64 but no guard",o))
            elif hit is not None and got[0]==0 and lined(got[1])[-1]["projection"].get("stop",{}).get("cause")=="stack guard":
                tot["stack guard, not ordered"]+=1; tot["of them the record of that stop by plan" if guarded(x,o,hit,got) else "of them ANOTHER record"]+=1
            else: bad.append((i,x["grant"],x["context"]["schedule"],o,got[0],got[2][:200],want[0],want[2][:100]))
        if cut is not None:                                                # what the image reached is less than the evaluator's run: not counted
            c=C({"starts beyond 64 frames":1})
        d,m=c.pop("deepest",0),c.pop("most jumps in a run",0); deepest=max(d,deepest); most=max(m,most); tot["starts"]+=1; tot["starts with a recursion of any kind"]+=bool(c["jumps"]+c["waiting self calls"]+c["mutual recursion"]); tot["starts with a paid call"]+=c["calls paid"]>0; tot.update(c)
        if whole: full.update(c)
    return dict(i=i,tot=tot,full=full,deepest=deepest,most=most,bad=bad,static=cyclic(s["program"])),[d for d,_ in docs]
def oddly(s): p=s["program"]["definitions"]; return any(re.search(r"[^A-Za-z0-9_. -]",x) for d in p for x in (d,*p[d]["parameters"],*p[d]["sites"]))
def faults(s,t):
    """(kind, call site, [(old,new)]) for calls that the run with the whole grant pays. Where arguments change places, their values differ."""
    x,_=next(iter(runs(s,random.Random(0)))); lines=lined(ask(x,"ordinary")[1]); where=places(s["program"])
    rows=[l for l in t.splitlines() if re.match(r'\{"[^"]*","[^"]*",(NULL|"[^"]*"),[A-Z_]+,\d',l)]; seen=set(); printed=set(re.findall(r"bool definition_(\d+)\(run \*r",t))
    pars=dict(re.findall(r"bool definition_(\d+)\(run \*r.*?\n(.*?)a1_close",t,re.S)); arity={f:b.count("a1_receive") for f,b in pars.items()}
    for l in lines:
        if l.get("event")!="call" or not any("publication" in f for f in l["fragments"]): continue
        site=l["definition"],l["occurrence"]
        if site in seen: continue
        seen.add(site); refs=[p.get("reference") for p in l["fragments"][0]["prepayment"]]
        for i,row in enumerate(rows):
            if row.split(",")[1]!='"%s.%s"'%site: continue
            differ=len(refs)>1 and refs[0]!=refs[1]
            if where[site][1]:
                m=re.search(r"static const size_t args_%d\[\]=\{(\d+),(\d+)"%i,t)
                if differ and m: yield "a jump's arguments exchanged",site,[(m[0],m[0][:m.start(1)-m.start()]+m[2]+","+m[1])]
                if differ and m:                                           # the same, and the rows of the arguments agree, so the check at the start passes
                    u,v=(rows[int(k)].split(",") for k in (m[1],m[2])); a,b=",".join(u),",".join(v); u[7],v[7]=v[7],u[7]; yield "a jump's arguments exchanged, their rows too",site,[(m[0],m[0][:m.start(1)-m.start()]+m[2]+","+m[1]),(a,",".join(u)),(b,",".join(v))]
            else:
                m=re.search(r"\{ cell pass\[\d\]=\{(frame\[\d+\]),(frame\[\d+\])([^\n]*\n(?:frame[^\n]*\n)*A1_GUARD[^\n]*\nif\(!definition_\d+\(r,&f,%d,pass\))"%i,t)
                if differ and m: yield "pass cells exchanged",site,[(m[0],m[0].replace(m[1]+","+m[2],m[2]+","+m[1],1))]
                m=re.search(r"definition_(\d+)\(r,&f,%d,pass\)"%i,t); g=next((g for g in sorted(printed) if m and g!=m[1] and arity[g]==arity[m[1]]),None)
                if g: yield "another callee",site,[(m[0],m[0].replace("_"+m[1],"_"+g,1))]
                c=row.split(","); d=int(c[12]); c[12]="0"; yield "wrong dest cell in the call's row: a parameter's",site,[(row,",".join(c))]
                c=row.split(","); c[12]=str(d-1 if d else 1); yield "wrong dest cell in the call's row: the one before",site,[(row,",".join(c))]
def usable(): return json.loads((OUT/"kinds.json").read_text())
def kind_of(s):
    try:
        t=text(s); low=calls.lowered(raw(s))
        if low and arms.screened(*low[:2]) is not None: return "refused: a choice as operand (the screen)",t     # there is a text, but no run
        return ("only reports" if not low else "odd names" if oddly(s) else "text"),t
    except Exception as e: return "refused: "+re.sub(r"(definitions?/)[^/]*(/sites/).*",r"\1..\2..",f"{type(e).__name__}: {e}")[:150],None
def show(c): return "\n".join(f"  {k}: {v}" for k,v in sorted(c.items()))
if __name__=="__main__":
    what,args=sys.argv[4],sys.argv[5:]; clock=time.time(); OUT.mkdir(exist_ok=True)
    if what=="make":
        n,seed=map(int,args); kinds=[]; st=C()
        for i in range(n):
            R=random.Random(f"{seed}/{i}"); s=program(R,i%5==4,R.random()<.02,R.random()<.04); k,t=kind_of(s); kinds.append(k); (OUT/f"{i}.json").write_bytes(raw(s))
            e=ask(dict(s,grant=dict(W=1,C=1)),"ordinary")[0]; st[f"evaluator exit {e}: {k}"]+=1      # does the evaluator say the same of it?
            if t: (OUT/f"{i}.c").write_text(t)
            if k.startswith("refused"): continue
            if k=="only reports": continue
            w=places(s["program"]); c=cyclic(s["program"]); p=s["program"]["definitions"]
            st.update({f"{len(p)} definitions":1,"call sites":len(w),"jump sites":sum(j for _,j,_ in w.values()),"programs with calls":bool(w),"programs with a jump":any(j for _,j,_ in w.values()),"programs that call their entry":c["entry"],
              "programs with mutual recursion":c["mutual"],"programs with a definition that no run can reach":c["idle"]>0,"document order isn't code-point order":[d for d in p if d!=s["program"]["entry"]]!=sorted(d for d in p if d!=s["program"]["entry"])})
            for _,j,r in w.values(): st.update({"call sites in "+x:1 for x in r}); st.update({"jump sites in "+x:1 for x in r if j})
            assert ("a1_jump(" in t)==any(j for _,j,_ in w.values()),i
        (OUT/"kinds.json").write_text(json.dumps(kinds)); print("programs:",n,"seed",seed); print(show(st))
    if what=="check":
        ks=usable(); a,b=int(args[1]),min(int(args[2]),len(ks)); res=C()
        for kind in ("text","odd names","only reports","refused: a choice as operand (the screen)"):
            l=OUT/f"list-{re.split(r"\W",kind)[0]}-{a}"; l.write_text("".join(f"{OUT}/{i}.json {OUT}/{i}.c\n" for i in range(a,b) if ks[i]==kind))
            r=subprocess.run([args[0],str(l)],capture_output=True,text=True)
            for x in r.stdout.splitlines()[:-1]:
                v,f=x.rsplit(" ",1); res[f"{kind}: {v}"]+=1
                if kind=="text" and v!="accepted": print("  NOT ACCEPTED",x)
            if r.returncode: print("textcheck exit",r.returncode,r.stderr[:300])
        print(f"textcheck {a}..{b}"); print(show(res))
    if what=="images":
        ks=usable(); a,b=map(int,args); chosen=[i for i in range(a,min(b,len(ks))) if ks[i] in ("text","odd names")]
        def one(i):
            try: return judge(i,json.loads((OUT/f"{i}.json").read_bytes()))
            except Exception as e: return dict(i=i,tot=C(),full=C(),deepest=0,most=0,bad=[(i,"no judgement",repr(e)[-300:])],static={}),[]
        with ThreadPoolExecutor(2) as e: rs=list(e.map(one,chosen))
        with (OUT/"starts.jsonl").open("ab") as f: f.write(b"".join(raw(d) for _,ds in rs for d in ds))
        with (OUT/"counts.jsonl").open("a") as f: f.write("".join(json.dumps(r)+"\n" for r,_ in rs))
        print(f"images of {a}..{b}: {len(chosen)}, runs {sum(r['tot']['runs'] for r,_ in rs)}, equal {sum(r['tot']['equal'] for r,_ in rs)}, unordered stack guard {sum(r['tot']['stack guard, not ordered'] for r,_ in rs)}, OTHER {sum(len(r['bad']) for r,_ in rs)}")
        for r,_ in rs:
            for x in r["bad"][:2]: print("  ",x)
    if what=="plant":
        a,b,most,tc=int(args[0]),int(args[1]),int(args[2]),args[3]; ks=usable(); done=C()
        for i in range(a,b):
            if ks[i]!="text": continue
            s=json.loads((OUT/f"{i}.json").read_bytes()); t=text(s); mine=set()
            for kind,site,edits in faults(s,t):
                if done[kind]>=most or kind in mine or any(t.count(a)!=1 for a,_ in edits): continue
                mine.add(kind); done[kind]+=1; f=t;
                for e in edits: f=f.replace(*e)
                (OUT/"fault.c").write_text(f); (OUT/"fault").write_text(f"{OUT}/{i}.json {OUT}/fault.c\n")
                said=subprocess.run([tc,str(OUT/"fault")],capture_output=True,text=True).stdout.splitlines()[0].rsplit(" ",1)[0]; same=other=died=0; first=None
                for n,(x,_) in enumerate(runs(s,random.Random(f"runs {i}"))):
                    good=evaluator(x)
                    img=image(x,edits,f"fault {i} {kind}"); img=img[1] if isinstance(img,tuple) else img      # ("frames", answers): the last cause is a stack guard
                    for o in run.OBSERVERS:
                        if img[o]==good[o]: same+=1; continue
                        if img[o][0]==0: other+=1
                        else: died+=1
                        if first is None: first=f"{o}, grant {x['grant']}: "+(f"exit {img[o][0]}, {img[o][2][:90]!r}" if img[o][0]!=0 else "exit 0, first other line "+str(next((k+1 for k,(u,v) in enumerate(zip(img[o][1].splitlines(),good[o][1].splitlines())) if u!=v),"after the shorter record's end")))
                    if n>=6: break
                print(f"{kind}, program {i}, call {site}: {'SEEN' if other+died else 'NOT SEEN'}; other record {other}, other exit {died}, equal {same}; textcheck: {said}; first: {first}\n    {edits[0][0].splitlines()[0][:110]}  ->  {edits[0][1].splitlines()[0][:110]}",flush=True)
            if len(done)==6 and min(done.values())>=most: break
    if what=="sum":
        rs=[json.loads(l) for l in (OUT/"counts.jsonl").read_text().splitlines()]; tot,full,st=C(),C(),C()
        assert len({r["i"] for r in rs})==len(rs)
        for r in rs: tot.update(r["tot"]); full.update(r["full"]); st.update({k:bool(v) for k,v in r["static"].items()})
        print("images:",len(rs),"differences:",sum(len(r["bad"]) for r in rs),"deepest nesting:",max(r["deepest"] for r in rs),"most jumps in one run:",max(r["most"] for r in rs)); print("programs with:",dict(st))
        print("over all starts (one observer; starts beyond 64 frames give no counts):"); print(show(tot)); print("over the one start with the whole grant of each program:"); print(show(full))
    print("seconds:",round(time.time()-clock))
