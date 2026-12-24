"""A1 closed unary trees. Produce straight-line C from resolved numbered sites."""
import hashlib
import json
import re
import sys
from pathlib import Path

if __package__:
    from .a2_subject import EDITIONS,LATER,edition_name
else:
    from a2_subject import EDITIONS,LATER,edition_name

sys.set_int_max_str_digits(0) # the only limit of a natural is the size of its offer
ROOT = Path(__file__).resolve().parents[1]
PROFILES = {"b2-pair", "b3-pair", "b13-pair", "a1-add-pair"}
# The reference runs these, and edition 1 doesn't have them. No offer is written, and an image refuses one (OPEN-ITEM.md, F4).
OUTSIDE = ("b4-pair", "b8-pair")
# The programs of edition E2. Every profile of E1 keeps the A-1 route.
E2_PROFILES = {profile for profile,name in EDITIONS.items() if name=="E2"}
E3_PROFILES = {profile for profile,name in EDITIONS.items() if name in LATER} # with E4, whose documents and forms are those of E3
E4_PROFILES = {profile for profile,name in EDITIONS.items() if name=="E4"}
E2_MEMBERS = {"batch","start","context","pool","admissions","offered","grant","declarations","selection","program"}
E3_MEMBERS = E2_MEMBERS|{"builtin_pool"}
SELECTOR = "A1_DEVELOPMENT"
MODES = {"production", "development"}
# The most live frames of generated functions, the root being the first. Editions 1 and 2 keep it, since frozen answers stop there. For
# edition 3 it is the least, and the number of a bundle that only sizes: a1_bundle.deepest computes the image's own from its frames.
DEPTH = 64
PLANTS = {"A1","A2","A3","A4","A5","A6","A7","A8","A9","A10","A11","A12","A13","A14","A15",
          "A16_COUNT","A16_ROUND","A17_PAD","A17_SKIP","A18","IX0AX","IX0C","IX0D","IN1","PH1",
          "NM1X","OB1","OB1p","OB2","ED1","PF1","IR1","CL1","TP1"}
GROWTH={f"GROW_{name}_{attempt}":(kind,attempt,name)
        for kind,name in enumerate(("STOP","PAID","ENTRY","PROJECTION","READER","WORK","CONSTRUCTION","LOCAL","LITERAL","REPORT","TRACE"),1)
        for attempt in (1,2)}
PLANTS.update(GROWTH)
# Kind, action, paid prefix at observation, and the payload required at that point.
HOOKS={
 "A8":[("omitted","reader",4,"after projection")],
 "A9":[("added","drop-result",4,"before projection")],
 "A10":[("added","retry-t1",4,"after both drops")],
 "A11":[("omitted","keep-result",4,"after projection")],
 "A12":[("added","empty-t1",1,"before first read")],
 "A13":[("failed","allocate",3,"before result block")],
 "IN1":[("failed","reserve",3,"after fill before key")],
 "A14":[("added","interrupt",4,"after commit before releases")],
 "A15":[("omitted","keep-t2",4,"before substitute"),("added","substitute-t1",4,"after substitute"),
        ("added","second-t1",4,"after repeated attempt")],
 "OB1":[("field","t1-is-t2",4,"before first release")],
 "OB2":[("field","n4-is-n1",8,"before right release")],
 "ED1":[("field","dest-full-t1",2,"before preflight")],
 "IR1":[("field","index-T",4,"before indexing")],
 "TP1":[("failed","transport",4,"write record four")],
 "CL1":[("omitted","keep-root",3,"after cleanup skips root")],
 "PH1":[("omitted","reuse-first",6,"instead of new block")],
 "A17_SKIP":[("omitted","skip-scan",3,"at zero construction")],
 "A17_PAD":[("added","extra-right",3,"after each padded read")]*63,
 "IX0C":[("added","forget-first",6,"last owner of first difference")],
 "IX0D":[("added","advance-hit",6,"second formation hit"),("added","advance-hit",9,"third formation hit"),
         ("added","advance-hit",12,"root hit")],
}
HOOKS["OB1p"]=HOOKS["OB1"]

def observations(plant,entry,order):
    rows=[]
    for i,(kind,target,prefix,point) in enumerate(HOOKS.get(plant,()),1):
        position=prefix-1 if target in ("allocate","reserve","dest-full-t1","keep-root","reuse-first",
                                      "skip-scan","extra-right") else prefix-2
        site="entry" if position<0 else order[position][0]
        rows.append(dict(kind=kind,site=entry+"."+site,target=target,repetition=i,point=point,
                         prefix=prefix,outcome=1))
    return rows

def require(test, stage):
    if not test:
        raise ValueError(stage)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def encode(x):
    return (json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n").encode()

def unique(pairs):
    d=dict(pairs)
    require(len(d)==len(pairs),"duplicate key")
    return d

def loads(raw,**how):
    """The value of a JSON text. A text that isn't UTF-8 or that is too deep for Python gets words too."""
    try:
        return json.loads(raw.decode("utf-8"),object_pairs_hook=unique,**how)
    except UnicodeDecodeError as error:
        raise ValueError("no UTF-8 at byte "+str(error.start)) from None
    except RecursionError:
        raise ValueError("CAPPED nesting") from None

def decode(raw):
    require(len(raw)<=8000000,"CAPPED frame")
    return loads(raw)

def edition(profile=None):
    name=edition_name(profile)
    folder=ROOT/"editions"/name
    raw=(folder/"descriptor.json").read_bytes()
    pin=decode((folder/"checks.json").read_bytes())["descriptor_sha256"]
    require(digest(raw)==pin and pin in (folder/"EDITION.md").read_text(encoding="utf8"),name+" pin")
    return pin

def written(x):
    """Compact JSON with every member in its written order, and one line feed."""
    return (json.dumps(x,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n").encode()

def nesting(x):
    """How many arrays and objects lie in one another."""
    deepest,waiting=0,[(x,1)]
    while waiting:
        x,depth=waiting.pop()
        if type(x) in (dict,list):
            deepest=max(deepest,depth)
            waiting.extend((y,depth+1) for y in (x.values() if type(x) is dict else x))
    return deepest

def shaped(program):
    """Does a program of E1 or E2 have what their readers go by? They look at the kinds of the parts themselves. choices.document does it for E3."""
    return type(program) is dict and "entry" in program and type(program.get("definitions")) is dict and all(
        type(f) is dict and "parameters" in f and type(f.get("sites")) is dict for f in program["definitions"].values())

def start(raw):
    """The decoded start. It has plain strings and canonical naturals. One of edition E2 or E3 has exactly its edition's members.

    This is the envelope only. The program and the pool are for the reader. What is refused here would stop the writer. A fault that it
    can pass on is for the image, which reads the offer whole: frozen rows and the sets have such documents, with the image's words."""
    d=decode(raw)
    c=d.get("context") if type(d) is dict else None
    labels=c.get("descriptors") if type(c) is dict else None
    require(type(labels) is dict and type(labels.get("profile")) is str,"no profile in the descriptors of a context")
    name=edition_name(labels["profile"])
    require(b"\\" not in raw,name+" escaped string")
    def canonical(digits):
        require(re.fullmatch("0|[1-9][0-9]*",digits),name+" numeral")
        return int(digits)
    def outside(text):
        raise ValueError(name+" number "+text)
    d=loads(raw,parse_int=canonical,parse_float=outside,parse_constant=outside)
    if name=="E1":
        require(shaped(d.get("program")),"E1 program")
        return d
    require(set(d)==(E3_MEMBERS if name in LATER else E2_MEMBERS),name+" members")
    c,declared=d["context"],d["declarations"]
    stop=c.get("schedule")
    if name in LATER:
        require(nesting(d)<=64,"E3 nesting beyond 64")
        pairs=declared.items() if type(declared) is dict else declared
        require(type(declared) in (dict,list) and all(type(p) in (list,tuple) and [type(x) for x in p]==[str,int] for p in pairs),
                "E3 declarations")
        choices.declarations(d) # refuses a name with a mark of the printed form
        require(type(d["builtin_pool"]) is list and all(type(x) is str for x in d["builtin_pool"]),"E3 builtin pool")
    else:
        require(type(declared) is dict and not declared,"E2 declarations")
        require(shaped(d["program"]),"E2 program")
    require((c.get("export"),c.get("scope"))==("b","serial-root") and (stop=="no-external-interruption" or
            name in LATER and type(stop) is dict and set(stop)=={"selection","after","cause"}),name+" context")
    require(type(d["offered"]) is list and len(d["offered"])==1,name+" one offered handle")
    return d

def prepare(raw,observer,mixed=False):
    d=start(raw)
    require(observer in ("ordinary","linked-exact"),"observer")
    profile=d["context"]["descriptors"]["profile"]
    # The evaluator asks for these two texts in edition 3 alone, and every image wants them (OPEN-ITEM.md, Labels).
    require([d["context"]["descriptors"].get(k) for k in ("canonical","hash")]==["K0","H0"],"descriptor labels other than K0 and H0")
    if edition_name(profile)!="E1":
        require(type(d["batch"]) is str and type(d["start"]) is str,edition_name(profile)+" batch and start")
        # The members keep their order. The program goes out, and three members follow in this order.
        subject=a2_subject.record(d)
        del d["program"]
        pin=edition(profile)
        d.update(format="M2-offer-1",subject=digest(subject),observer=observer)
        offer=written(d)
        require(len(offer)<=8000000,"CAPPED offer")
        return subject,offer,dict(source=digest(raw),subject=digest(subject),offer=digest(offer),observer=observer,
                                  descriptor=pin,profile=profile,key=d["batch"]+"/"+d["start"])
    require(profile not in OUTSIDE,"outside edition 1: "+profile)
    require(type(d.get("pool")) is dict and all(type(d.get(k)) is str for k in ("batch","start")) and
            all(type(d.get(k,"")) is str for k in ("reading","fixture_key")),"E1 members")
    require(all(type(v) is int for v in d["pool"].values()),"pool value outside A-1")
    require(len(set(d["pool"].values()))==len(d["pool"]),"two pool references hold one natural")
    require(not {"format","subject","observer"}.intersection(d),"reserved")
    for name,f in d["program"]["definitions"].items():
        for occ,site in f["sites"].items():
            require(type(site) is list and site,f"E1 {name}.{occ}: no form")
            require(site[0]!="literal" or len(site)>1 and type(site[1]) is str and site[1] in d["pool"],f"E1 {name}.{occ}: a literal without an entry")
    subject=encode(d.pop("program"))
    pin=edition()
    if (mixed or d["start"] in ("MIX3","MIX4","MR-example")) and profile in ("b13-pair","a1-add-pair"):
        require(d.get("fixture_key")==d["batch"]+"/"+d["start"]+"@"+pin,"mixed key")
    require(d.get("declarations") in ([],{}),"declarations")
    d.update(declarations={},format="M2-offer-1",observer=observer,subject=digest(subject))
    offer=encode(d)
    require(len(offer)<=8000000,"CAPPED offer")
    return subject,offer,dict(source=digest(raw),subject=digest(subject),offer=digest(offer),
                              observer=observer,descriptor=pin,profile=profile,
                              key=d.get("fixture_key",d["batch"]+"/"+d["start"])+
                              ("/"+d["reading"] if "reading" in d else ""))

def identifier(s):
    require(isinstance(s,str) and re.fullmatch("[A-Za-z_][A-Za-z_0-9-]*",s),"Read identifier")
    return s

def check_names(parameters, sites):
    require("entry" not in sites, "Read reserved site")
    for formal in parameters:
        require(formal != "entry", "Read reserved formal")
        require(formal not in sites, "Read formal equals site")

def read(d):
    g=d["program"]
    require(set(g)<={"entry","definitions"},"Read program members")
    entry=identifier(g["entry"])
    require(list(g["definitions"])==[entry],"Read definition")
    fn=g["definitions"][entry]
    require(set(fn)<={"parameters","root","sites"},"Read definition members")
    require(type(fn["parameters"]) is list and len(fn["parameters"])==1,"Read parameter")
    sites=fn["sites"]
    identifier(fn["parameters"][0])
    check_names(fn["parameters"], sites)
    require(0<len(sites)<=8000000,"CAPPED site count")
    for n,x in sites.items():
        identifier(n)
        require(isinstance(x,list) and len(x)>=2 and x[0] in ("local","literal","prim"),"Read form")
    # G1-G4 on the written graph, independently of Name.
    pending=[fn.get("root")]
    reached=set()
    while pending:
        ident=pending.pop()
        require(isinstance(ident,str) and ident in sites and ident not in reached,"Read child")
        reached.add(ident)
        item=sites[ident]
        if item[0]=="prim":
            require(len(item)==3 and item[1] in ("add","sub") and isinstance(item[2],list)
                    and len(item[2])==2,"Read arity")
            pending.extend(item[2])
        else:
            require(len(item)==2 and isinstance(item[1],str),"Read leaf")
    require(len(reached)==len(sites),"Read disconnected")
    return entry,entry+"."+identifier(fn["parameters"][0]),fn["root"],sites

def resolve(parsed):
    entry,binder,root,sites=parsed
    ids={}; order=[]; seen=set()
    stack=[(root,False)]
    while stack:
        n,back=stack.pop()
        require(n in sites,"Name child")
        x=sites[n]
        if not back:
            require(n not in seen,"Name repeated or cyclic occurrence")
            seen.add(n)
            stack.append((n,True))
            if x[0]=="prim":
                require(len(x)==3 and x[1] in ("add","sub") and isinstance(x[2],list) and len(x[2])==2,"Name arity")
                stack.extend((a,False) for a in reversed(x[2]))
            else:
                require(len(x)==2 and (x[1]==binder if x[0]=="local" else identifier(x[1])),"Name leaf")
            continue
        ids[n]=len(order)+1
        order.append((n,x[1] if x[0]=="prim" else x[0],x[1] if x[0]=="literal" else None,
                      tuple(ids[i] for i in x[2]) if x[0]=="prim" else ()))
    require(len(order)==len(sites),"Name disconnected")
    return entry,binder,order

def check_source(parsed,entry,binder,order):
    """The tree against the written program, as arms.check_source does it for calls.py. What follows knows the tree alone."""
    name,formal,_,sites=parsed
    require((entry,binder)==(name,formal),"Source names")
    said={n:(x[1],None,tuple(x[2])) if x[0]=="prim" else (x[0],x[1] if x[0]=="literal" else None,()) for n,x in sites.items()}
    found={n:(op,lit,tuple(order[j-1][0] for j in args)) for n,op,lit,args in order}
    require(len(order)==len(found) and found==said,"Source tree")

def price(order,profile,rows):
    # G3-G4 on resolved roles.
    absent=[]
    used=set()
    for i,(_,op,_,args) in enumerate(order,1):
        require(len(args)==(2 if op in ("add","sub") else 0),"Price arity")
        for j in args:
            require(0<j<i and j not in used,"Price child")
            used.add(j)
        if op not in rows:
            absent.append(i)
    require(len(used)==len(order)-1,"Price tree")
    return absent

def lower(order):
    code=[]
    for i,(_,op,_,args) in enumerate(order,1):
        code.append(("acquire",i))
        code.extend(("release",j) for j in reversed(args))
    return code

def verify_order(order,code):
    live=set()
    for idx,(_,op,_,args) in enumerate(order,1):
        require(len(args)==(2 if op in ("add","sub") else 0) and
                len(set(args))==len(args) and all(0<j<idx for j in args),"Lower roles")
    for action,i in code:
        if action=="release":
            require(i in live,"Lower misplaced release")
            live.remove(i)
        else:
            require(action=="acquire" and all(j in live for j in order[i-1][3]),"Lower last use")
            live.add(i)
    require(live=={len(order)},"Lower result")

def form(order,code,count):
    require(count==len(order)+1 and 0<count<(1<<63)//64,"Form cells")
    require(code==lower(order),"Form instructions")
    stack=[]
    for i,(_,op,lit,args) in enumerate(order,1):
        if op in ("add","sub"):
            require(len(stack)>=2 and tuple(stack[-2:])==args,"Form operands")
            del stack[-2:]
        else:
            require(not args and op in ("local","literal") and bool(lit)==(op=="literal"),"Form leaf")
        stack.append(i)
    require(stack==[len(order)],"Form stack")

def print_check(order,emitted):
    require(len(order)==len(emitted) and all(a[1]==op and op in ("add","sub","local","literal")
            for a,op in zip(order,emitted)),"Print form")

def printed_rows(entry,order,lines):
    """G2-G4. Decode the initializer text, including links and roles."""
    require(len(order)==len(lines),"Print count")
    names={item[0] for item in order}
    require("entry" not in names and len(names)==len(order),"Print site identity")
    parents={}
    for i,(_,op,_,args) in enumerate(order,1):
        require(len(args)==(2 if op in ("add","sub") else 0),"Print arity")
        for j,x in enumerate(args,1):
            require(0<x<i and x not in parents,"Print child")
            parents[x]=(i,j)
    require(len(parents)==len(order)-1,"Print tree")
    for i,(line,(occ,op,lit,args)) in enumerate(zip(lines,order),1):
        require(line.startswith("{") and line.endswith("},"),"Print syntax")
        fields=line[1:-2].split(",")
        require(len(fields)==8,"Print fields")
        require(fields[:4]==[json.dumps(occ),json.dumps(entry+"."+occ),
                             json.dumps(lit) if lit else "NULL",op.upper()],"Print identity")
        require(fields[4:]==list(map(str,(*(args or (0,0)),*parents.get(i,(0,0))))),"Print roles")

def transport_flags(plant,raw):
    group="TP1" if plant=="TP1" else "POP3"
    table=decode((ROOT/"frozen/A1/addenda"/group/"CONTROLS.json").read_bytes())
    rows=[r for r in table["rows"] if r["control"]==plant]
    require(len(rows)==2 and all(r["source"]["sha256"]==digest(raw) for r in rows)
            and rows[0]["hook"]==rows[1]["hook"],"transport twin")
    hook=rows[0]["hook"]
    event=hook["event"]
    record=hook["expected"][0]["record"]
    require(type(record) is int and record>0 and event["commit_ordinal"]==record
            and re.fullmatch(r"d[0-9]+[.]n[0-9]+",event["site"])
            and type(event["visit"]) is int and type(event["activation"]) is int,"transport row")
    return ["-DA1_SEND_RECORD="+str(record),"-DA1_SEND_SITE="+json.dumps(event["site"]),
            "-DA1_SEND_VISIT="+str(event["visit"]),"-DA1_SEND_FRAME="+str(event["activation"])]


def uses_calls(d):
    """Does calls.py print this program? It prints every program of a later edition than E1, also a single tree."""
    definitions=d["program"]["definitions"]
    return edition_name(d["context"]["descriptors"]["profile"])!="E1" or len(definitions)!=1 or any(type(x) is list and x and x[0] in ("call","let")
                                      for fn in definitions.values() for x in fn["sites"].values())


def emit(raw,mode,plant=None,keep=None,depth=DEPTH):
    """keep: see calls.emit. Only a program that calls.py prints, without a plant, has a record of the build's own."""
    if plant and plant not in PLANTS:
        import call_twins
        if plant in call_twins.STARTS:
            return call_twins.emit(raw,mode,plant)
    require(mode in MODES and (plant is None or plant in PLANTS),"mode or plant")
    if plant:
        require((mode=="production")== (plant=="OB1p"),"named mode")
    d=start(raw)
    profile=d["context"]["descriptors"]["profile"]
    calls.check_profile(d)
    if uses_calls(d):
        return calls.emit(raw,mode,plant,keep,depth)
    parsed=read(d)
    entry,binder,order=resolve(parsed)
    check_source(parsed,entry,binder,order)
    rows={"local","literal"}
    if profile in ("b13-pair","a1-add-pair"): rows.add("sub")
    if profile=="a1-add-pair": rows.add("add")
    if profile not in PROFILES|{"b4-pair","b8-pair"}: rows.clear()
    missing=price(order,profile,rows)
    code=lower(order)
    verify_order(order,code)
    n=len(order)+1
    form(order,code,n)
    t=n+1
    capacity=3 if plant=="PF1" else t
    parents={j:(i,pos) for i,(_,_,_,args) in enumerate(order,1) for pos,j in enumerate(args,1)}
    subject=digest(encode(d["program"]))
    lines=['#include "a1.h"', 'ticket loom_a1_tickets[%d]={0};'%capacity,'uint64_t loom_a1_visits[%d]={0};'%n,
            'cell loom_a1_projection={0};',
           'static const node nodes[]={',
           '{"entry","%s.entry",NULL,ENTRY,0,0,0,0},'%entry]
    emitted=[]
    for i,(occ,op,lit,args) in enumerate(order,1):
        lines.append('{"%s","%s.%s",%s,%s,%d,%d,%d,%d},'%(occ,entry,occ,json.dumps(lit) if lit else "NULL",
                     op.upper(),*(args or (0,0)),*parents.get(i,(0,0))))
        emitted.append(op)
    print_check(order,emitted)
    printed_rows(entry,order,lines[-len(order):])
    for i in range(n):
        at=len(lines)-n+i
        lines[at]=lines[at][:-2]+',"%s",NULL,0,0,%d,NULL,NULL,0},'%(entry,i)
    spelling="".join("\\%03o"%b for b in profile.encode("utf8"))
    lines+=['};','static const image program={"%s","%s","%s","%s",nodes,%d,%d,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0};'%(subject,spelling,entry,binder,n,capacity),
            'const image *a1_image(void) { return &program; }',
            'A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {',
            'volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })',
            'static __attribute__((noinline)) m1_status root(run *r) {',
            'cell frame[%d]={0}; activation f={.cells=frame};'%n,
            'if(!a1_step(r,&f,0)) goto stop;']
    if plant=="A12":
        lines.append('{ bool ok=a1_release(r,&f,1,false); A1_OBS(r,"empty-t1",!ok && !frame[1].box); if(!ok) return M1_INVALID; }')
    for action,i in code:
        if action=="acquire":
            lines.append('if(!a1_step(r,&f,%d)) goto stop;'%i)
            if i==n-1:
                if plant in ("OB1","OB1p"):lines.append('frame[1].box=frame[2].box; A1_OBS(r,"t1-is-t2",frame[1].box && frame[1].box==frame[2].box && frame[1].box!=program.tickets[frame[1].index].box);')
                if plant=="IR1":lines.append('frame[1].index=program.capacity; A1_OBS(r,"index-T",frame[1].box && frame[1].index==program.capacity);')
                if plant=="OB2":
                    a,b=order[-1][3]
                    lines.append( 'frame[%d].box=frame[%d].box; A1_OBS(r,"n4-is-n1",frame[%d].box && frame[%d].box==frame[%d].box && frame[%d].box!=program.tickets[frame[%d].index].box);'%(b,a,b,b,a,b,b))
        else:
            if plant=="A15":
                if i==2:lines.append('A1_OBS(r,"keep-t2",frame[2].box!=NULL);')
                lines.append('{ bool ok=a1_release(r,&f,1,false); A1_OBS(r,"%s",%s); if(!ok) return M1_INVALID; }'%(
                    ("substitute-t1","ok && !frame[1].box") if i==2 else ("second-t1","!ok && !frame[1].box")))
            else:lines.append('if(!a1_release(r,&f,%d,false)) return M1_INVALID;'%i)
    if plant=="A10":lines.append('{ bool ok=a1_release(r,&f,1,false); A1_OBS(r,"retry-t1",!ok && !frame[1].box); if(!ok) return M1_INVALID; }')
    lines.append('if(!a1_move(r,&f,%d) || !a1_release(r,&f,0,false)) return M1_INVALID;'%(n-1))
    if plant=="A9":lines.append('{ bool ok=a1_release(r,&f,SIZE_MAX,false); A1_OBS(r,"drop-result",ok && !r->result->box); if(!ok) return M1_INVALID; }')
    lines.append('if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }')
    if plant=="A11":lines.append('A1_OBS(r,"keep-result",r->result->box!=NULL);')
    if plant!="A11":lines.append('if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;')
    lines+=['return M1_DONE;', 'stop:', 'if(r->fault) return M1_INVALID;',
            'for(size_t i=%d;i-->%d;) if(!a1_release(r,&f,i,true)) return M1_INVALID;'%(n,int(plant=="CL1")),
            *(['A1_OBS(r,"keep-root",frame[0].box!=NULL);'] if plant=="CL1" else []),
            'if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }',
            'return a1_project(r)?M1_DONE:M1_INCOMPLETE;', '}',
            'm1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }']
    lines.append('const char *a1_empty(size_t i,bool read) {')
    for j in range(n):
        name="t%d"%j if j else "root"
        lines.append('if(i==%d) return read?"empty read source %s":"empty %s";'%(j,name,name))
    lines.append('return read?"empty read source projection":"empty projection"; }')
    lines.append('const char *a1_full(size_t i) {')
    for j in range(n):
        lines.append('if(i==%d) return "full destination %s";'%(j,"t%d"%j if j else "root"))
    lines.append('return "full destination projection"; }')
    lines.extend(['const char *a1_cell_name(size_t call,size_t i,bool read) { (void)call; return a1_empty(i,read); }',
                  'const char *a1_cell_full(size_t call,size_t i) { (void)call; return a1_full(i); }'])
    actions=observations(plant,entry,order)
    flags=["-DLOOM_A1","-D"+SELECTOR+"="+str(int(mode=="development"))]
    if plant and plant not in ("OB1","OB1p","OB2","PF1","IR1","A9","A10","A11","A12","A15","CL1"):
        flags.append("-DA1_PLANT_"+plant)
    if plant in GROWTH:
        kind,attempt,name=GROWTH[plant]
        flags.extend(["-DA1_FAIL_KIND="+str(kind),"-DA1_FAIL_AT="+str(attempt)])
        sites={"ENTRY":"entry","READER":"reader","PROJECTION":"projection","REPORT":"pre-entry"}
        event=next(((i,x[0]) for i,x in enumerate(order,1)
                    if x[1]==name.lower() or (name not in ("LOCAL","LITERAL") and x[1] in ("add","sub"))),(0,"entry"))
        actions=[dict(kind="failed",site=entry+"."+sites.get(name,event[1]),target=name,repetition=1,
                      point="growth "+str(attempt),prefix=event[0] if name not in sites else
                      (n if name in ("READER","PROJECTION") else 0),outcome=1)]
    if plant=="TP1": flags.extend(transport_flags(plant,raw))
    if actions: flags.append("-DA1_OBSERVE")
    source=("\n".join(lines)+"\n").encode()
    return source,dict(actions=actions,mode=mode,plant=plant,flags=flags,descriptor=edition(),subject=subject,profile=profile,
        source=digest(raw),generated=digest(source),export="none: printed without calls.py",missing=missing,guard="A1_GUARD",
        T=t,entry_cells=n,nonframe=1,arguments=0,override=3 if plant=="PF1" else None,
        limit=2**62-1,widths=dict(commit=64,visit=64,activation=64,formed=64,generation=32))


if __package__:
    from . import a2_subject, call_twins, calls, choices
else:
    import a2_subject, call_twins, calls, choices


def call_twin(control):
    return control in call_twins.STARTS


def e2(row):
    """A row's table decides its edition. Its start can't: A-1 and E2 each have one with an unknown profile."""
    return row.get("suite") in ("E2-A2A","E2-A2B")

def later(row):
    """A row of E2 or of E3. Both have no planted row, and their tables leave out what follows from the stream and the floors."""
    return e2(row) or row.get("suite") in ("E3-A3A","E3-A3B")

# A row whose stream is too long for a file. It names the stream by digest, bytes and records, and the holds at its end. A plan names
# it with this answer, and only development/stream_compare.py can pass it. development/long_rows.py makes such a table.
LONG="long-row-1"
LONG_SUITES={"E3-A3A-LONG":"a3a-pair","E3-A3B-LONG":"a3b-pair","E4-A4-LONG":"a4-pair"}


def arm(row):
    if later(row):
        return None # the table has no planted row yet
    k=row["control"]
    if k=="A16":
        return "A16_ROUND" if row["start"] in ("SZ1","SZ3") else "A16_COUNT"
    if k=="A17":
        return "A17_PAD" if row["start"]=="AW03" else "A17_SKIP"
    k={"IX0a-x":"IX0AX","IX0c":"IX0C","IX0d":"IX0D","NM1x":"NM1X"}.get(k,k)
    return k if k in PLANTS or call_twin(k) else None


def floor_triples(side, index, row, ref, planted):
    """An explicit row mode must match. A missing one inherits the floor's mode."""
    require(side["status"]=="matched" and type(side["source_index"]) is int and
            side["source_index"]==index and side["variant"]==row["variant"] and
            side["observer"]==row["observer"] and
            side["build_mode"]==row.get("build_mode",side["build_mode"]) and
            (side["build_mode"] is None or side["build_mode"] in MODES),"floor key")
    require(side["planted"] is planted,"plant identity")
    for binding in (side["stream"],row["stream"]):
        require(len(ref)==binding["bytes"] and digest(ref)==binding["sha256"],"frozen stream binding")
    n=ref.count(b"\n")
    triples=side["triples"]
    require((not ref or ref.endswith(b"\n")) and type(side["records"]) is int
            and side["records"]==n and type(triples) is list and len(triples)==n+1
            and all(type(t) is list and len(t)==3 and
                    all(type(x) is int and 0<=x<2**64 for x in t) for t in triples),"floor length or value")
    return triples

def whole_floors(row,side,ref):
    """The floors with one entry for each record, as A-1's tables have them. The tables of E2 have one before the first record and
    one after each commit, and none without an entry. E2-A2B also has one after an event that ends in a stop. A stop, the
    projection and a report acquire nothing. The tables of E3 have one for each record, since a line of a selection can add an owner."""
    if not e2(row):
        return side
    records=[decode(x) for x in ref.splitlines()]
    paid=[x.get("phase")=="Commit" for x in records]
    events=sum(x["kind"]=="private-event" for x in records)
    n,given=side["records"],side["triples"]
    require(all(paid[:sum(paid)]) and n==(events if row["suite"]=="E2-A2B" else sum(paid)) and
            len(given)==(n+1 if events else 0) and (n==sum(paid) or given[-1]==given[-2]),"commit floors")
    given=given or [[0,0,0]]
    return dict(side,records=len(records),triples=given+[given[-1]]*(len(records)+1-len(given)))


def completed(row,ref,triples):
    """The row with the members that A-1's tables write out. A row of A-1 has them. For E2 and E3 they follow from the stream and
    the floors. A purchase without a plant closes clean, and its last floor is its whole account: each acquisition is one
    that a step of S2 or P2 fixes."""
    if not later(row):
        return row
    require("sha256" in row["emitted_offer"],"a row without an offer has no image")
    end=dict(zip(("pool_acquired","owners_acquired","blocks_allocated"),triples[-1]))
    if row["exit"]:
        require(row["exit"]==2 and not ref,"refusal of a later edition")
        ending=("refusal","matching refusal, without its place")
    else:
        last=decode(ref[ref.rfind(b"\n",0,-1)+1:])
        ending=(("pre-entry refusal","exact pre-entry report") if last["kind"]=="pre-entry" else
                ("return","exact agreement") if "result" in last["projection"] else
                ("allowance cut","fuel claim only, incomplete"))
        require(last["kind"]=="pre-entry" or ("result" in last["projection"])!=("axis" in last["projection"].get("stop",{})),"ending of a later edition")
    return dict(row,account=closed(triples[-1],end),cleanup="PASS",edition=edition(row["profile"]),terminal_class=ending[0],comparison=ending[1])


def closed(triple,end):
    """The whole account of a run that closes clean and has acquired these holds, owners and blocks."""
    pool,owners,blocks=triple
    return dict(minima=end,cleanup="PASS",evidence="ok",pool_acquired=pool,pool_released=0,pool_released_at_close=pool,owners_acquired=owners,
                owners_released=owners,held_before_close=0,held_by_walk=0,backstop_releases=0,abandoned_holders=0,residual_blocks=0,
                raw_S2=dict(blocks_allocated=blocks,blocks_freed=blocks,final_acquired=pool+owners,final_released=pool+owners))


def long_row(spec,load):
    """The one row of a long table that this plan names. It ends in a result: a run that stops shows no agreement, so it can't count."""
    item=spec["controls"]
    raw=load(item)
    require(len(raw)==item["bytes"] and digest(raw)==item["sha256"],"controls")
    found=[r for r in decode(raw)["rows"] if (r["variant"],r["observer"],r["build_mode"])==(spec["variant"],spec["observer"],spec["mode"])]
    require(len(found)==1,"unique expectation")
    row,=found
    require(spec["plant"] is None and not {"minima","healthy_minima"}&set(spec) and LONG_SUITES.get(row["suite"])==row["profile"]==spec["profile"],"long row")
    require(row["exit"]==0 and row["ends"]=="result" and "only_reports" not in row and row["purchases"]==2,"a long row without a result")
    stream,last=row["stream"],row["end"]
    require(set(stream)=={"bytes","sha256","records"} and type(last) is list and len(last)==3 and
            all(type(n) is int and 0<n<2**63 for n in (stream["bytes"],stream["records"],*last)),"long row value")
    require(spec["expected"]==stream and all(row["source"][k]==spec["source"][k] for k in ("bytes","sha256")),"long row binding")
    return dict(row,account=closed(last,dict(zip(("pool_acquired","owners_acquired","blocks_allocated"),last))))


def expectations(spec,load):
    """Resolve the independent plan before spawn and again from bound replay bytes. A long row has no stream and no floors to give."""
    if spec.get("answer")==LONG:
        return long_row(spec,load),None,None,None
    return resolved_expectations(spec,load)[:4]


def derived_row(kind,rule,base,observer,capacity=None):
    """A row that batch C describes without listing it, from its rule and the healthy row of the same observer.

    kind DC6xp: the plant of DC6xp-5 and DC6xp-6 at the calculated capacity.
    kind predicate: a development variant compared with a healthy stream.
    """
    if kind=="predicate":
        require(rule["observer"]==observer==base["observer"] and rule["start"]==base["start"]
                and rule["healthy_stream"]==base["stream"] and rule["source"]==base["source"]
                and rule["healthy_stop"]==base["stop"],"predicate base")
        return dict(base,control=rule["control"],variant=rule["variant"],predicate=rule,
                    comparison=rule["expected_comparison"],first_detector_phase="comparison / record "+str(rule["first_difference_record"]))
    require(kind=="DC6xp" and type(capacity) is int and 4<=capacity<=258,"DC6xp capacity")
    item,=[r for r in rule["rows"] if r["T"]==capacity]
    require(base["observer"]==observer and base["start"]=="DC6" and base["build_mode"]==rule["build_mode"]
            and base["stream"]["sha256"]==rule["source_production_streams"][observer],"DC6xp base")
    fired=[]
    for turn in range(1,item["firings"]+1):
        owner=4*(turn-1) or 1
        fired.append(dict(boundary="after commit",full=True,operation="O8 p release",ordinal=4*turn+1,owner=owner,site="d0.n0",
                          target=dict(activation=turn,block="v2" if turn==1 else "sub"+str(owner),holder="p",witness=owner),turn=turn,visit=turn))
    ordinal=item["last_commit"]["commit_ordinal"]+1
    fault=dict({k:item[k] for k in ("reservation_dropped","returned_hold","staged_block_discarded")},ordinal=ordinal,published=False,
               site="d0.n1",test="ticket table exhausted",turn=item["turn"],visit=item["turn"])
    account={k:item[k] for k in ("abandoned_holders","backstop_releases","cleanup","held_before_close","held_by_walk",
                                 "owners_acquired","owners_released","raw_S2","residual_blocks")}
    account.update(evidence="ok",pool_acquired=2,pool_released=0,pool_released_at_close=2,
                   minima=dict(pool_acquired=2,owners_acquired=item["owners_acquired"],blocks_allocated=capacity-1))
    return dict(base,control="DC6xp",variant=rule["variant"],hook=dict(kind=rule["hook"]["kind"],expected=fired),internal_fault=fault,
                account=account,cleanup=item["cleanup"],last_expected_commit=item["last_commit"],stop=None,stream=item["stream_prefix"][observer],
                comparison="internal fault, exact published prefix and diagnostic, no projection or reader",
                first_detector_phase="runtime / ticket table exhausted")


def resolved_derived(spec,get,table,controls):
    """The floors of a derived row are those of its healthy row in batch C."""
    healthy_table=decode(get("healthy_controls"))
    floors=decode(get("healthy_minima"))
    require(digest(get("healthy_controls"))==floors["source"]["sha256"],"healthy floor source")
    capacity=spec.get("capacity")
    matches=[r for r in table["rows"] if r["variant"]==spec["variant"] and r["observer"]==spec["observer"]
             and r["build_mode"]==spec["mode"] and r.get("T")==capacity]
    require(len(matches)==1,"unique derived expectation")
    side,=matches
    index=side["base_source_index"]
    base=healthy_table["rows"][index]
    floor=floors["rows"][index]
    ref=get("expected")
    require(side["planted"] is True and base["control"]==base["start"] and base["build_mode"]==spec["mode"]
            and floor["planted"] is False and floor["status"]=="matched" and floor["source_index"]==index
            and floor["variant"]==base["variant"] and floor["observer"]==spec["observer"],"derived base")
    if side["status"]=="prefix-only":
        row=derived_row("DC6xp",decode(controls),base,spec["observer"],capacity)
        bound=side["stream_prefix"]
        require(side["derived_last"]==[row["account"]["minima"][key] for key in table["order"]],"derived endpoint")
    else:
        require(side["status"]=="healthy-alias" and capacity is None,"derived status")
        row=derived_row("predicate",decode(controls)["rows"][side["source_index"]],base,spec["observer"])
        bound=side["stream"]
    records=side["records"]
    require(len(ref)==bound["bytes"]==row["stream"]["bytes"] and digest(ref)==bound["sha256"]==row["stream"]["sha256"]
            and ref.endswith(b"\n") and ref.count(b"\n")==records,"derived stream")
    require(arm(row)==spec["plant"],"row plant identity")
    return row,ref,floor["triples"][:records+1],None,side


def resolved_expectations(spec,load):
    """Keep the selected floor for the launcher's planted comparison."""
    def get(key):
        item=spec[key]
        raw=load(item)
        require(len(raw)==item["bytes"] and digest(raw)==item["sha256"],key)
        return raw
    def same(raw,b):
        return len(raw)==b["bytes"] and digest(raw)==b["sha256"]
    def select(rows):
        matches=[(i,r) for i,r in enumerate(rows)
                 if r["variant"]==spec["variant"] and r["observer"]==spec["observer"]
                 and r.get("build_mode") in (None,spec["mode"])]
        require(len(matches)==1,"unique expectation")
        return matches[0]
    def stream(row,source,raw,binding):
        b=row["stream"]
        path=source["path"].rsplit("/",1)[0]+"/"+b["path"]
        require(binding==dict(b,path=path) and same(raw,b),"frozen stream binding")
    ref=get("expected")
    table=decode(get("minima"))
    controls=get("controls")
    require(table["schema"]==1 and type(table["schema"]) is int and same(controls,table["source"]) and
            table["order"]==["pool_acquired","owners_acquired","blocks_allocated"],"floor source")
    if "healthy_minima" in spec:
        return resolved_derived(spec,get,table,controls)
    index,row=select(decode(controls)["rows"])
    require(arm(row)==spec["plant"],"row plant identity")
    _,side=select(table["rows"])
    planted=spec["plant"] is not None
    side=whole_floors(row,side,ref)
    triples=floor_triples(side,index,row,ref,planted)
    row=completed(row,ref,triples)
    stream(row,table["source"],ref,side["stream"])
    endpoint=[row["account"]["minima"][key] for key in table["order"]]
    require(all(type(x) is int and 0<=x<2**64 for x in endpoint)
            and (planted or triples[-1]==endpoint),"endpoint")
    healthy=None
    control=row["control"]
    if control in ("TP1","TP2"):
        plan=decode(get(control.lower()+"_plan"))
        healthy_control={"TP1":"AG01","TP2":"G05"}[control]
        _,pair=select(plan["rows"])
        healthy=get("healthy_stream")
        source=get("healthy_controls")
        require(type(plan["schema"]) is int and plan["schema"]==1 and plan["source"]==table["source"] and pair["expected"]==side["stream"]
                and pair["healthy"]==row["healthy_stream"] and same(source,plan["healthy_source"]),
                control+" sources")
        j=pair["healthy_source_index"]
        rows=decode(source)["rows"]
        require(type(j) is int and 0<=j<len(rows) and rows[j]["variant"]==pair["healthy_variant"]
                and rows[j]["control"]==healthy_control and rows[j]["observer"]==row["observer"],control+" observer")
        stream(rows[j],plan["healthy_source"],healthy,pair["healthy"])
        fourth=healthy[len(ref):].partition(b"\n")
        require(side["records"]==3 and healthy.startswith(ref) and fourth[1] and pair["failed_record"]==4
                and len(fourth[0])+1==pair["failed_record_bytes"]
                and digest(fourth[0]+fourth[1])==pair["failed_record_sha256"],control+" failed record")
    return row,ref,triples,healthy,side
