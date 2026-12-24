"""A1 supplement to G2. Caller independently seals the selection and the launcher receipt."""
import re
from pathlib import Path
from compare import COUNTERS, MAX, _live_object, _unchecked, _first_identity
from machine.a1_emit import digest, decode, prepare, require, arm, encode, expectations
from machine.a1_emit import E4_PROFILES, call_twin, completed, e2, emit, floor_triples, later, resolved_expectations

def bound(raw,b):
    return len(raw)==b["bytes"] and digest(raw)==b["sha256"]

def action_evidence(expected,stderr):
    """Consume the ordered diagnostic prefix. U7 never shares program stdout."""
    lines=stderr.splitlines()
    actions=[("U7 {repetition} {site} {target} {prefix} {outcome}".format(**x)).encode()
             for x in expected]
    require(lines[:len(actions)]==actions and
            not any(s.startswith(b"U7 ") for s in lines[len(actions):]),"action observations")
    return lines[len(actions):]

def difference(row,reference,source):
    """Derive from the sealed healthy side only. Compare phases in semantic order."""
    k=arm(row)
    doc=decode(source)
    lines=reference.splitlines(keepends=True)
    require(len(lines)<=8000000 and b"".join(lines)==reference,"record bound")
    if k=="A7":
        require(len(lines)==1 and decode(lines[0])["kind"]=="pre-entry","missing report fixture")
        return dict(index=0,site="d0.entry",visit=1,phase="pre-entry",field="kind",
                    old="pre-entry",new="private-event",prefix=digest(b""))
    if k=="A8":
        require(decode(lines[-1])["kind"]=="check-reader","reader fixture")
        return dict(index=len(lines)-1,site="d0.n0",visit=1,phase="reader",field="record",
                    old=decode(lines[-1]),new=None,prefix=digest(b"".join(lines[:-1])))
    pos={"IX0C":3,"IX0D":4,"NM1X":2}.get(k,1)
    events=[i for i,l in enumerate(lines) if decode(l).get("event") in ("add","sub")]
    i=events[pos-1]
    r=decode(lines[i])
    phase=("Quote" if k in ("A4","A18") else "SizePass" if k.startswith(("A16","A17"))
           else "WorkCheck" if k=="A5" else "ConstructionCheck" if k=="A6" else "Stage")
    frags=r["fragments"]
    j=next(n for n,f in enumerate(frags) if f["phase"]==phase)
    f=frags[j]
    if k in ("A5","A6"):
        field="terminal.stop.axis"
        old=r["terminal"]["stop"]["axis"]
        new="construction" if k=="A5" else "work"
    elif k.startswith("A16"):
        field="construction"
        old=f[field]
        new=32*((old+31)//32) if k.endswith("ROUND") else (old+31)//32
    elif k.startswith("A17"):
        field="digit_reads"
        old=f[field]
        new=[]
        if k.endswith("PAD"):
            for digit in old:
                new.append(digit)
                if digit["position"]==1 and digit["index"]>=1:
                    new.append(dict(position=2,index=digit["index"],digit=0,reference=old[1]["reference"]))
    elif k=="A18":
        field="price key"
        old,new="natural_add_price","natural_sum_price"
    elif k=="A4":
        field="natural_add_price.R"
        old=f["natural_add_price"]["R"]
        new=old-1
    elif k in ("A1","A2","A3"):
        field="natural"
        old=f[field]
        values=[doc["pool"][p["reference"]] for p in r["source"]["operands"]]
        x,y=values
        mask=(1<<32)-1
        if k=="A1":
            new=sum((((x>>b)+(y>>b))&mask)<<b for b in range(0,max(x.bit_length(),y.bit_length()),32))
        elif k=="A2":
            new=old
            for shift in range(32,x.bit_length(),32):
                if not ((x>>shift)&mask or (y>>shift)&mask) and x%(1<<shift)<y%(1<<shift):
                    new &= ~(mask<<shift)
        else:
            new=(x-y)&mask
    else:
        field="reference"
        old=f[field]
        new=["formed",{"IX0AX":1,"IX0C":2,"IX0D":4,"NM1X":1}[k]]
    require(old!=new,"unchanged plant")
    name=None
    if k in ("A1","A2","A3"):
        name=next((key for key,value in doc["pool"].items() if value==new),["formed",1])
    return dict(index=i,name=name,site=r["site"],visit=r["visit"],phase=phase,fragment=j,field=field,
                old=old,new=new,prefix=digest(b"".join(lines[:i])),earlier=frags[:j])

def detector(k,actual,reference,spec):
    from copy import deepcopy
    a=actual.splitlines(keepends=True)
    b=reference.splitlines(keepends=True)
    i=spec["index"]
    require(a[:i]==b[:i] and digest(b"".join(a[:i]))==spec["prefix"],"preceding records")
    if k=="A8":
        require(len(a)==i,"reader suffix")
        return spec
    require(i<len(a),"missing event")
    u,v=decode(a[i]),decode(b[i])
    require(a[i]==encode(u) and u["site"]==spec["site"] and type(u["visit"]) is int and u["visit"]==spec["visit"],"site or visit")
    if k=="A7":
        require(u["kind"]==spec["new"] and u["event"]=="entry" and u["phase"]=="Commit"
                and all(u.get(key)==v.get(key) for key in ("observer","batch","start","reading")),"missing report")
        return spec
    for field in ("activation","balances_before","batch","committed_prefix_before","definition","event",
                  "initial","kind","observer","occurrence","pending_arguments","pending_primitives",
                  "reading","request_prefix","source","start","start_context","trail_prefix"):
        require(encode(u.get(field))==encode(v.get(field)) and (field in u)==(field in v),"earlier "+field)
    j=spec["fragment"]
    require(encode(u["fragments"][:j])==encode(spec["earlier"]),"earlier fragments")
    f=deepcopy(v["fragments"][j])
    new=spec["new"]
    if k in ("A5","A6"):
        want=deepcopy(v)
        want["terminal"]["stop"]["axis"]=new
        require(encode(want)==a[i],"wrong refusal record")
        return spec
    if k=="A18":
        f[new]=f.pop(spec["old"])
    elif k=="A4":
        f["natural_add_price"]["R"]=new
        f["natural_add_price"]["work"]-=1
        f["requested"][0]-=1
    elif k in ("A1","A2","A3"):
        f.update(natural=new,binary_digits=bin(new)[2:],width=max(1,new.bit_length()))
        name=spec["name"]
        f.update(reference=name,interned=isinstance(name,str))
    elif spec["field"]=="reference":
        f.update(reference=new,interned=False)
    else:
        f[spec["field"]]=new
    require(encode(f)==encode(u["fragments"][j]),"wrong first differing fragment")
    return spec

_BASE_KEYS=set(COUNTERS)|{"phase","status","edition","observer","subject","challenge","evidence"}
LIVE_KEYS={"M2-live-1":_BASE_KEYS,"M2-live-2":_BASE_KEYS|{"records_published","stdout_transport"}}

def transport(v,out,failed_length=None):
    edition=v.get("edition")
    require(isinstance(edition,str) and edition in LIVE_KEYS and set(v)==LIVE_KEYS[edition],"live edition keys")
    require(all(type(v[c]) is int and 0<=v[c]<=MAX for c in COUNTERS) and
            v["stdout_bytes"]==len(out),"accepted byte count")
    if edition=="M2-live-1":
        return
    published=v["records_published"]
    require(type(published) is int and 0<=published<=MAX,"publication count")
    complete=out.count(b"\n")
    tail=len(out)-out.rfind(b"\n")-1
    if v["stdout_transport"]=="ok":
        require(published==complete and not tail,"complete transport")
    else:
        require(v["stdout_transport"]=="failed" and published==complete+1 and
                type(failed_length) is int and tail<failed_length,"failed transport")

def transport_failure(row,out,err,code,healthy):
    require(healthy is not None and bound(healthy,row["healthy_stream"]),"healthy binding")
    observation,=row["hook"]["expected"]
    record=observation["record"]
    require(type(record) is int and record>0 and observation==dict(record=record,
            operation="write",accepted_bytes=0,outcome="failure"),"transport hook")
    require(bound(out,row["stream"]) and healthy.startswith(out) and
            (not out or out.endswith(b"\n")) and out.count(b"\n")==record-1,"transport prefix")
    failed,lf,_=healthy[len(out):].partition(b"\n")
    require(lf and encode(decode(failed)["terminal"]["commit"])==
            encode(row["hook"]["event"])==encode(row["last_expected_commit"]),"failed paid event")
    require(bound(err,row["stderr"]) and err==b"m1 child: record transport\r\n" and
            type(code) is int and code==row["child_exit"]==4 and row["conclusion"]=="incomplete","transport exit")
    return record,len(failed)+1


def tp1(row,v,out,err,code,actions,healthy):
    record,size=tp1_event(row,out,err,code,actions,healthy)
    transport(v,out,size)
    require(v["edition"]=="M2-live-2" and v["stdout_transport"]=="failed" and
            v["records_published"]==record and all(v.get(k)==x for k,x in row["live_record"].items()),"TP1 live")

def tp1_event(row,out,err,code,actions,healthy):
    record,size=transport_failure(row,out,err,code,healthy)
    action,=actions
    require(action==dict(kind=row["hook"]["kind"],site=row["hook"]["event"]["site"],
                         target="transport",repetition=1,point="write record four",prefix=record,outcome=1),
            "transport observation plan")
    return record,size

# Seeding ends before the first record, and no planted failure can reach it.
SEEDING=b"catalogue storage"
RESOURCE_ERRORS={b"m1 child: "+reason+b"\r\n":reason for reason in
                 (b"record transport",b"record storage",b"reader storage",b"stop record storage",b"memory guard",SEEDING,
                  # The printer's own limits. Such a stop says nothing about the program's result.
                  # The last one is the same limit for the record of a step.
                  b"projection depth",b"projection accesses",b"projection bytes",b"record bytes",
                  # E3 only: the evaluator can read this number, the image can't hold it.
                  b"a case number beyond a machine word")}
# E4 only: a limit of the build, with exit 3 (E4-e). A line before the last one says the same limit, and the site and the visit that met it.
E4_LIMITS=(b"quote capacity",b"account capacity",b"number width",b"record bytes",b"digit buffer")

def resource_name(err):
    """The known reason of an ending without a result, or None."""
    lines=re.fullmatch(rb"loom limit: ([a-z ]+) at [^\r\n]+ visit [1-9][0-9]*\r\n(m1 child: ([a-z ]+)\r\n)",err)
    if lines:
        return lines[1] if lines[1]==lines[3] and lines[1] in E4_LIMITS else None
    return RESOURCE_ERRORS.get(err)


MINIMUM=("pool_acquired","owners_acquired","blocks_allocated")
INVALID=(ValueError,KeyError,TypeError,IndexError,StopIteration,RecursionError,AttributeError)

def prefix(out,reference):
    """Only whole equal records advance the floor. The child's counts play no part."""
    k=end=0
    while end<len(out):
        pos=out.find(b"\n",end)
        if pos<0 or out[end:pos+1]!=reference[end:pos+1]:
            break
        k+=1
        end=pos+1
    return k,end

# Exact exit and wire pairs from child.c read_frame, offer and main.
# The live record must prove the independently selected phase.
BEFORE_DECODE={
    2: (b"m1 child: expected one nonempty JSON frame followed by LF and EOF\r\n",
        b"m1 child: invalid M1-offer-1 envelope\r\n"),
    3: (b"m1 child: readiness pipe unavailable\r\n",
        b"m1 child: binary child stdin unavailable\r\n",
        b"m1 child: child stdin exceeds transport byte limit\r\n",
        b"m1 child: child stdin storage unavailable\r\n",
        b"m1 child: child stdin read failed\r\n",
        b"m1 child: decoded offer storage unavailable\r\n",
        b"m1 child: child catalogue storage unavailable\r\n"),
}

def in_e4(words):
    """What an image of E4 says where one of E3 says `words` and refuses the document: its claim comes first, for the same reason (E4-e)."""
    return b"refused: "+words.removeprefix(b"m1 child: ")+words

def before_decode(out,err,code):
    return not out and (err in BEFORE_DECODE.get(code,()) or code==2 and err==in_e4(ENVELOPE))

# The reference's text for a refused E2 document, and the child's. The child names the kind of fault and not its place,
# and None stands for the same words. An older profile has an image of A-1, whose decoder knows no tuple in the pool.
ENVELOPE=BEFORE_DECODE[2][1]
REFUSALS=[
    (r"a2-(?:tuple-)?pair requires an empty declaration object at /declarations",ENVELOPE),
    (r"field outside a2-(?:tuple-)?pair at /\w+",ENVELOPE),
    (r"statement belongs to a start with a reading at /statement",ENVELOPE),
    (r"case outside a2-(?:tuple-)?pair at /pool/.+",ENVELOPE),
    (r"the compound pool entry .+ needs admission_mode at /pool/.+",ENVELOPE),
    (r"start document: noncanonical natural at byte \d+ \(/pool/.+\)",ENVELOPE),
    (r"expected 3 elements, found \d+ at /selection/\d+",ENVELOPE),
    (r"unknown pool reference \S+ at /pool/[^/]+/4",ENVELOPE),  # the payload of a case, which the child's decoder doesn't take
    (r"pool reference \S+ holds itself at /pool/[^/]+/4",ENVELOPE),
    (r"expected a natural at /selection/\d+",ENVELOPE),
    (r"expected (?:a string|an array) at /(?:pool|context)/.+",ENVELOPE),
    (r"this increment defines a unary entry with one offered handle only at /offered",ENVELOPE),
    (r"a handle is offered twice at /offered/\d+",ENVELOPE),
    (r"a start has the B8 pool or a B13 reading, not both at /reading",ENVELOPE),
    (r"start document: repeated member .+ at byte \d+ \(/pool/.+\)",b"m1 child: catalogue: a label occurs twice\r\n"),
    (r"unknown pool reference .+ at /pool/[^/]+/1/\d+",b"m1 child: catalogue: a slot names no entry\r\n"),
    (r"pool reference .+ holds itself at /pool/[^/]+/1/\d+",b"m1 child: catalogue: an entry contains itself\r\n"),
    (r"two pool references hold one (natural|value): the pool is interned by content at /pool/.+",
     b"m1 child: catalogue: two entries hold one value\r\n"),
    (r"admission to an unknown pool reference .+ at /admissions/.+",b"m1 child: catalogue: a handle names no entry\r\n"),
    (r"the start has \d+ pre-entry faults; the pages fix no order among them, so no report is defined",None)]
# A fault in the program or in a value that it names stops the writer. There is no image and no offer.
BUILD_REFUSALS=[
    (r"literal outside the pool at .+",r"Subject reference .+"),
    (r"nullary call at .+",r"Read zero call arity .+"),
    (r"argument count at .+",r"Name call arity"),
    (r"unknown site form at .+",r"Read (?:E2 )?form"),
    (r"unknown site \S+\.\S+ at .+",r"Read child"),
    (r"site \S+ has two parents at .+",r"Read child"),
    (r"this increment defines a unary entry with one offered handle only at /program/.+",r"Read unary definition"),
    (r"case outside a2-pair at /pool/.+",r"Subject pool value"),
    # Edition E2 has no such analysis at all. Until an image can run one, the writer's first word on it is this.
    (r"the case analysis at \S+ needs admission_mode at .+",r"analysis not supported yet")]

# The same two tables for E3. A schedule that no image takes is no row of a frozen table: the image's only word for it is
# "image or offer", and that is never a fault of the document.
def _site(match):
    d,n=(part.replace("~1","/").replace("~0","~") for part in match.groups())
    return ("m1 child: analysis as a live primitive operand at "+d+"."+n+"\r\n").encode("utf-8")

REFUSALS_E3=[
    (r"analysis as a live primitive operand at /program/definitions/([^/]+)/sites/([^/]+)",_site),
    (r"the walk of the admitted roots reached its bound of 100000 entries at /pool/.+",
     b"m1 child: the walk of the admitted roots reached its bound of 100000 entries\r\n"),
    (r"noncanonical high zero at /pool/.+",ENVELOPE),
    (r"expected 3 elements, found \d+ at /selection/\d+",ENVELOPE),
    (r"unknown pool reference .+ at /pool/[^/]+/1/\d+",b"m1 child: catalogue: a slot names no entry\r\n"),
    (r"unknown reserved root .+ at /builtin_pool/\d+",b"m1 child: catalogue: a reserved label names no entry\r\n"),
    (r"the start has \d+ pre-entry faults; the pages fix no order among them, so no report is defined",None)]
BUILD_REFUSALS_E3=[
    (r"start document: expected .+ at byte \d+ \(.*\)",r"Expecting .+"),
    (r"(?:field outside a3[ab]-pair|statement belongs to a start with a reading|expected reserved roots|"
     r"a start has the B8 pool or a B13 reading, not both) at /\w+",r"E3 members"),
    (r"(?:empty natural backing|expected 3 elements, found \d+|expected a binary digit|width differs from the supplied digit extent) at /pool/.+",
     r"Subject pool value"),
    (r"nullary call at \S+ is outside the priced trial at /program/.+",r"E3 \S+: a call that fits no definition"),
    (r"site \S+ has two parents at /program/.+",r"E3 \S+: site \S+ has two parents"),
    (r"unreachable site in \S+ at /program/.+",r"E3 \S+: a site that nothing reaches"),
    (r"unknown E3 primitive at /program/.+",r"E3 \S+: parts"),
    (r"unknown site form at /program/.+",r"E3 \S+: unknown form"),
    (r"unknown member guards at /program/.+",r"Choice form of a rule")]

def matching(table,row,root):
    """The one entry of the table for the reference's text of this row, and that text."""
    raw=(root/"addenda"/row["suite"]/row["reference_stderr"]["path"]).read_bytes()
    require(bound(raw,row["reference_stderr"]) and raw.startswith(b"program: ") and raw.endswith(b"\n"),"reference refusal")
    text=raw[9:-1].decode("utf-8")
    found=[other(match) if callable(other) else other for pattern,other in table if (match:=re.fullmatch(pattern,text))]
    require(len(found)==1,"refusal without a counterpart")
    return found[0],text

def refused(row,mode,image,v,out,err,code,triples,actions,valid_live,*,before,root):
    """Both sides refuse the document. The child's words must be the ones for this fault, or the row could pass because of
    another fault, such as the subject of another start."""
    expected,text=matching(REFUSALS if e2(row) else REFUSALS_E3,row,root)
    if expected is None:
        expected=b"m1 child: "+text.encode("utf-8")+b"\r\n"
    if row["profile"] in E4_PROFILES:
        expected=in_e4(expected)
    reason=("refusal exit" if code!=2 else "records before a refusal" if out else "refusal text" if err!=expected else
            "live terminal status" if v.get("status")!="invalid" else None)
    outcome="agreement" if reason is None else "established mismatch"
    if reason=="refusal text" and row["profile"] in E4_PROFILES and REFUSES.search(err):
        outcome="incomplete"  # it does refuse, and E4-e fixes no words behind the claim. So this is no difference, and no pass of our row either
    result=dict(conclusion=outcome,comparison=row["comparison"] if reason is None else outcome,actions=actions,first=None)
    if reason:
        result["reason"]=reason
    else:
        try:
            transport(v,out)
            require(v["stdout_transport"]=="ok","unexpected transport stop")
        except INVALID as exc:
            result.update(conclusion="incomplete",comparison="incomplete",invalid_capture=True,reason=str(exc) or "malformed capture")
    return finish(row,mode,image,v,out,code,triples,0,reason is None,result,valid_live,before=before)

def own_causes(paid):
    """The two words with which an image of E4 may stop on its own at this event (E4-e). Its bound on open calls can only be met at a call."""
    return ("memory guard",*(("stack guard",) if paid["event"]=="call" else ()))

def own_end(before,stopped):
    """E4 only: every byte that may follow the line of an image's own stop, `stopped`. before: the lines before it. E4-e lets nothing else follow."""
    names={x:stopped[x] for x in ("batch","start","observer")}
    said=dict(later_readable_state={},public_actions=[],stop=dict(cause=stopped["terminal"]["stop"]["cause"]))
    if stopped["observer"]=="linked-exact":
        said.update(available=stopped["settled"],selected_debit=[0,0])
        chosen=stopped["start_context"]["selection"]
        for line in before.splitlines() if b'"visit"' in before else ():
            item=decode(line)
            if item["kind"]=="private-event" and "commit" in item["terminal"] and [item[x] for x in ("definition","occurrence","visit")]==chosen:
                said.update(available=item["settled"],selected_debit=item["event_debit"])
    end=dict(names,kind="public-projection",private_projection_accesses=[],projection=said)
    return b"".join(encode(x) for x in (*(subject_cut(enter,stopped) for enter in open_subjects(before)),end))

# E4-e: with exit 2 a program refuses the document only if a line of its error stream begins so. Any other exit 2 is no answer, whatever its words.
REFUSES=re.compile(rb"(?m)^(?:refused|program|document|reader):")

STACK_GUARD=b"m1 child: stack guard\r\n"

def broke_off(row,k,out,err,code,reference):
    """E4 only: a run that gave no answer although its exit is 2 or 0 (E4-e). Exit 2 refuses the document only without a record and with the line of
    REFUSES on the error stream. And with exit 0 an image can tell in the record that it met its bound on open calls, or had no room for a line.
    Ours has exit 3 and STACK_GUARD at that bound. resource_stop judges the other endings with 3, the memory guard among them."""
    if k is not None or row["profile"] not in E4_PROFILES:
        return False
    if code==2:
        return bool(out) or not REFUSES.search(err)
    end=prefix(out,reference)[1]
    line,lf,_=out[end:].partition(b"\n")
    due=reference[end:reference.find(b"\n",end)+1]
    if code and (code,err)!=(3,STACK_GUARD) or not line or due.startswith(line+lf):
        return False
    try:
        paid=decode(due)
        return any(stop_record(paid,last_debit(out,end),cause).startswith(line+lf) for cause in own_causes(paid))
    except INVALID:
        return False

def build_refusal(row,source,*,frozen_root=None):
    """The verdict on a row without an offer. The writer of the units must refuse its start, for the same kind of fault.
    Nothing is built, launched or measured, so the row has no image, no stream and no cleanup. `offer` tells what the writer
    of the offer says. It decides nothing, because no image could read an offer."""
    offer=row["emitted_offer"]
    require(later(row) and (offer["status"],offer["expected"],offer["launch"])==("none","build-refusal",False) and
            bound(source,row["source"]),"a row without an offer")
    root=Path(__file__).resolve().parent/"frozen"/"A1" if frozen_root is None else frozen_root
    expected,_=matching(BUILD_REFUSALS if e2(row) else BUILD_REFUSALS_E3,row,root)
    def words(write,*given):
        try:
            write(source,*given)
            return "accepted"
        except (ValueError,KeyError) as error:
            return str(error)
    seen=words(emit,row["build_mode"])
    passed=re.fullmatch(expected,seen) is not None
    outcome="agreement" if passed else "established mismatch"
    return dict(conclusion=outcome,comparison="matching refusal, without its place" if passed else outcome,row_pass=passed,
                reason=seen,offer=words(prepare,row["observer"]),launched=False,image=None,stdout=None,cleanup=None,first=None,
                observer=row["observer"],variant=row["variant"],mode=row["build_mode"])

def diagnostic(err,code,out,row):
    if before_decode(out,err,code):
        return dict(exact=True,paired=True,minimum_length=True)
    name=resource_name(err)
    # An image of E2 or E3 makes its pool after the grounds, and says "memory guard" when that storage fails. No record is out then.
    length=(not out if name==SEEDING else name!=b"memory guard" or later(row) and not out or
            out.count(b"\n")>=2+int(bool(row.get("reading"))))
    return dict(exact=name is not None,
                paired=name is not None and (code==3 or code==4 and name not in (b"memory guard",SEEDING)),
                minimum_length=length)

def harness(reason,checks):
    return dict(comparison="harness failure",reason=reason,cleanup="UNCHECKED",
                row_pass=False,checks=checks)

def finish(row,mode,image,v,out,code,triples,k,ending,result,valid_live=True,*,before=False):
    # A row can meet its semantic ending while failing an independent account check.
    account=row["account"]
    floor=(0,0,0) if before else triples[k]
    minimum={key:max(n,account["minima"][key]) if ending else n
             for key,n in zip(MINIMUM,floor)}
    held=account["held_before_close"] if code==2 and ending else 0
    identities=(valid_live and set(v)==LIVE_KEYS["M2-live-2"] and v["edition"]=="M2-live-2"
           and all(type(v[c]) is int and 0<=v[c]<=MAX for c in (*COUNTERS,"records_published"))
           and v["stdout_transport"] in ("ok","failed")
           and (v["phase"]=="before-decode" and v["subject"] is None and v["observer"] is None
                and v["stdout_transport"]=="ok" and not v["records_published"]
                and not any(v[c] for c in COUNTERS) if before else
                v["phase"]=="decoded" and v["observer"]==row["observer"])
           and v["stdout_bytes"]==len(out) and v["evidence"]=="ok"
           and not _first_identity(v))
    clean=(identities and v["held_before_close"]==held and all(v[key]>=n for key,n in minimum.items()))
    cleanup="PASS" if clean else "FAIL"
    exact=ending and all(v.get(key)==n for key,n in {**account,**account["raw_S2"]}.items()
                         if key in COUNTERS) and not account["abandoned_holders"] and not account["residual_blocks"]
    passed=(exact and identities and not result.get("invalid_capture") and
            cleanup==account["cleanup"]==row["cleanup"])
    return dict(result,expected_ending=ending,matched=k,minimum=minimum,cleanup=cleanup,
                row_pass=passed,observer=row["observer"],variant=row["variant"],mode=mode,
                stdout=digest(out),image=image)

def stop_record(paid,latest,cause):
    """The record that an event writes, instead of its paid one, when a guard stops it after its hold.
    latest is the debit before the event. a1_record prints both forms from one state, so nothing else differs."""
    fs=paid["fragments"]
    i=next((j for j,f in enumerate(fs) if f["phase"] in ("FullHold","Hold")),None)  # an add or a subtraction, or a call
    require(i is not None,"no hold")
    pair=fs[i]["pair"]
    spent=[a-b for a,b in zip(paid["committed_pair"],paid["event_debit"])]
    stop=dict({x:paid[x] for x in ("definition","occurrence","site","visit")},after="hold",cause=cause,committed_pair=spent,
              committed_prefix=paid["committed_prefix_before"],outstanding_at_stop=pair,phase="HostStop",
              scheduled_stage="after_full_hold")
    record=dict(paid,attempted_debit=None,committed_pair=spent,committed_prefix_after=paid["committed_prefix_before"],
                debit_attempted=False,event_debit=[0,0],holds_consumed=[],holds_released=[pair],latest_debit=latest,
                phase="HostStop",settled=paid["balances_before"],terminal=dict(stop=stop),
                fragments=fs[:i+1]+[dict(phase="HostStop",after="hold",cause=cause,outstanding=pair),
                                    dict(phase="Release",pair=pair)])
    if "primitive" in paid:
        record["primitive"]=dict.fromkeys(("position_check","result_source","route"),"unreached")
    return encode(record)

def open_subjects(raw):
    """The enter lines of analyses whose selection has not come yet, the innermost first. No string of a record can hold these bytes."""
    found=[]
    for m in re.finditer(rb'"transition":"analysis-(enter|select)"',raw):
        if m[1]==b"enter":
            found.append(raw[raw.rfind(b"\n",0,m.start())+1:raw.index(b"\n",m.start())])
        else:
            found.pop()
    return [decode(line) for line in reversed(found)]

def subject_cut(enter,stopped):
    """The line that the record of a stop brings for one open subject: its enter line again, with the account and the stop of that record."""
    return dict(enter,transition="analysis-subject-cut",committed_prefix=stopped["committed_prefix_after"],
                available=stopped["settled"],stop=stopped["terminal"]["stop"])

def envelopes(records,paid,cuts=()):
    """What an interrupted run may print after its stop record: the cut of each open subject, a projection, then a reader line if it has a reading."""
    require(all(raw+b"\n"==encode(cut) for raw,cut in zip(records,cuts)),"interrupted subjects")
    records=records[len(cuts):]
    kinds=[("public-projection","projection")]+[("check-reader","answer")]*("reading" in paid)
    require(len(records)<=len(kinds),"interrupted length")
    result=dict(projection=None,reader=None)
    for raw,(kind,key) in zip(records,kinds):
        item=decode(raw)
        require(item["kind"]==kind and all(item[x]==paid[x] for x in ("observer","batch","start"))
                and item.get("reading")==paid.get("reading") and isinstance(item[key],dict),
                "interrupted envelope")
        result["reader" if key=="answer" else key]=item[key]
    return result

def interrupted(line,expected,latest,suffix,complete,opened=()):
    paid=decode(expected)
    require(line+b"\n"==stop_record(paid,latest,"memory guard"),"stop record")
    require(not complete or len(suffix)==len(opened)+1+("reading" in paid),"interrupted length")
    return envelopes(suffix,paid,[subject_cut(enter,decode(line)) for enter in opened])

def last_debit(out,end):
    """The debit before out[end:]. The last event has it. A line of a let or an analysis, which E3 may have after that event, has none."""
    while end:
        start=out.rfind(b"\n",0,end-1)+1
        line=decode(out[start:end])
        if line["kind"]!="private-structure":
            return line["latest_debit"]
        end=start
    return [0,0]

def violation(out,end,frozen):
    """Do the bytes after the equal records show a violation? No later interruption undoes one (CONFORMANCE.md).
    The frozen record may come next, or the stop record of the same event, whole or cut off."""
    line,lf,rest=out[end:].partition(b"\n")
    line+=lf
    target=frozen[end:frozen.find(b"\n",end)+1]
    if not line or target.startswith(line):
        return False
    if not target:
        # A whole stream ends in an envelope or a report. One that a plant cut short, after an event or after the line of a let,
        # doesn't say what comes next.
        return bool(end) and decode(frozen[frozen.rfind(b"\n",0,end-1)+1:])["kind"] not in ("private-event","private-structure")
    try:
        paid=decode(target)
        latest=last_debit(out,end)
        stop=paid.get("terminal",{}).get("stop",{})
        if "cause" in stop:
            # The frozen run stops at this event. To go on instead fails the control, but is no violation by itself.
            if not lf:
                return False
            ran=decode(line)
            other=ran["terminal"].get("stop",{})
            # Past a stop before the quote, the event may be paid, or held and then stopped by a guard. Both depart alike.
            if "cause" not in other or stop["after"]!="hold" and other["after"]=="hold":
                if stop["after"]=="hold":
                    return stop_record(ran,latest,stop["cause"])!=target
                return any(encode(ran.get(x))!=encode(paid.get(x))
                           for x in ("kind","site","visit","observer","batch","start","reading"))
        e4=paid["start_context"]["descriptors"]["profile"] in E4_PROFILES
        if not any(stop_record(paid,latest,cause).startswith(line) for cause in (own_causes(paid) if e4 else ("memory guard","stack guard"))):
            return True
        if e4:
            return bool(lf) and not own_end(out[:end],decode(line)).startswith(rest)
        envelopes(rest.split(b"\n")[:-1],paid,[subject_cut(enter,decode(line)) for enter in open_subjects(out[:end])] if lf else ())
        return False
    except INVALID:
        return True

def decode_stop(row,mode,image,v,code,actions,valid_live):
    outcome="incomplete" if code==3 else "established mismatch"
    result=dict(conclusion=outcome,comparison=outcome,reason="before-decode",
                checks=dict(exact=True,paired=True,empty_stdout=True),actions=actions,
                first=None,complete=0,tail=0)
    return finish(row,mode,image,v,b"",code,None,0,False,result,valid_live,before=True)

def resource_stop(row,v,out,err,code,actions,frozen,*,mode,image,triples,healthy=None,valid_live=True):
    require(type(code) is int and code in (3,4),"resource exit")
    checks=diagnostic(err,code,out,row)
    if frozen is None or triples is None or (row["control"]=="TP1" and healthy is None):
        if not all(checks.values()):
            return dict(harness("resource diagnostic or length",checks),comparison="established mismatch",
                        conclusion="incomplete",image=image)
        return dict(harness("missing expectation",checks),image=image)
    if before_decode(out,err,code):
        return decode_stop(row,mode,image,v,code,actions,valid_live)
    k,end=prefix(out,frozen)
    count=out.count(b"\n")
    tail=len(out)-out.rfind(b"\n")-1
    name=resource_name(err)
    failed=name==b"record transport"
    guard=name==b"memory guard"
    pool=not out and (name==SEEDING or guard and later(row))
    if pool:
        triples=((0,0,0),)  # It can stop before any pool block. The frozen floor starts at the whole pool.
    # A refused document has no record, so any byte is wrong.
    broken=bool(out) if row.get("terminal_class")=="refusal" else violation(out,end,frozen if healthy is None else healthy)
    result=dict(conclusion="established mismatch" if broken else "incomplete",comparison="incomplete",checks=checks,
                actions=actions,complete=count,tail=tail,first=None,reason="unplanted resource stop")
    ending=False
    try:
        require(not broken,"published records")
        require(all(checks.values()),"resource diagnostic or length")
        extra=count-k
        opened=open_subjects(out[:end]) if extra else ()
        require(extra<=3+len(opened),"excess interrupted records")
        if extra:
            part=out[end:].split(b"\n",extra)
            target,sep,_=frozen[end:].partition(b"\n")
            require(sep,"missing frozen event")
            result.update(interrupted(part[0],target,last_debit(out,end),part[1:-1],guard,opened))
        else:
            if guard and not pool:
                # A real failure can precede an IN1 plant with identical frozen bytes.
                n=2+int(bool(row.get("reading")))+out.count(b'"transition":"analysis-subject-cut"')
                require(count>=n,"short guard")
                last=out[:-1].rsplit(b"\n",n)[-n:]
                opened=open_subjects(out[:len(out)-len(b"\n".join(last))-1])
                result.update(interrupted(last[0],last[0],decode(last[0])["latest_debit"],last[1:],True,opened))
        if failed:
            stream=healthy if row["control"]=="TP1" else frozen
            start=0
            for _ in range(count):
                start=stream.index(b"\n",start)+1
            require(tail<stream.index(b"\n",start)+1-start,"failed record length")
        else:
            require(not tail,"storage tail")
        if code==4:
            require(row.get("child_exit")==4 and row.get("conclusion")=="incomplete"
                    and out==frozen and bound(err,row["stderr"]) and actions,"planted expectation")
            if row["control"]=="TP1":
                tp1_event(row,out,err,code,actions,healthy)
            else:
                require(row.get("actions")==actions and row.get("live_record"),"plant observation")
            ending=True
            result["reason"]="planted resource stop"
        # These independent checks cannot erase an already observed planting point.
        require(v.get("stdout_bytes")==len(out) and type(v.get("records_published")) is int
                and v["records_published"]==count+int(failed)
                and v.get("stdout_transport")==("failed" if failed else "ok"),"publication or transport")
        if ending:
            require(all(v.get(key)==x for key,x in row["live_record"].items()),"planted live evidence")
    except INVALID as exc:
        result.update(invalid_capture=True,comparison="established mismatch",reason=str(exc) or "resource shape")
    return finish(row,mode,image,v,out,code,triples,k,ending,result,valid_live)

def terminated(r,capped=False):
    """Bind a launched child's exit and streams. The launcher writes these on every path it can judge.
    With capped, a stream may also end at the launcher's limit, and the error stream may have failed."""
    state=r["capture"]
    code=state["exit"]
    # A bool or a float can equal an exit code, so every recorded copy must itself be an integer.
    exits=(code,r["terminal_exit"],r.get("exit",code))
    require(all(type(n) is int and n==code for n in exits) and "process" in r and
            r.get("exit_sha256")==digest(str(code).encode()),"child termination")
    out,err,live=(bytes.fromhex(r[f]["hex"]) for f in ("stdout","stderr","live"))
    require((state["overflow"] or bound(live,r["live"])) and all(bound(v,r[f]) for f,v in zip(("stdout","stderr"),(out,err)))
            and all((capped if r[f]["capped"] else r[f]["final"]) and not r[f]["error"]
                    for f in ("stdout","stderr")[:1 if capped else 2]),"capture bytes")
    return code,out,err,live

def stopped_launch(r):
    """The launcher's primary failure, or None when it attested the launch."""
    if r["status"]=="ATTESTED":
        return None
    require(r["status"] in ("INCOMPLETE","CAPPED","MISMATCH") and r.get("failures"),"launcher failure")
    return {key:r[key] for key in ("status","check","phase","input_released")}

def withheld(result,stopped):
    """Keep the child's cleanup verdict. An unattested launch earns no other credit."""
    return dict(result,conclusion="incomplete",comparison="incomplete",row_pass=False,first=None,
                reason="launcher: "+stopped["check"],launch=stopped,child_reason=result.get("reason"))

# The live status of each terminal class that a run without a plant can end with at exit 0. Successful
# projection (a return, a cut, or a controlled stop: stack guard, scheduled memory guard) and admission
# refusal share that exit. Only the independent frozen row selects the path.
ENDINGS={"return":"done","allowance cut":"done","work cut":"done","controlled stop":"done","pre-entry refusal":"report"}

def unfinished(stream):
    """Does the last event of a frozen stream end in a stop: an allowance cut, or a scheduled, resource or planted stop?
    The same bytes then settle nothing beyond that prefix. A cut passes only the fuel claim, and a stop is never
    agreement (CONFORMANCE.md; DESIGN.md 8.10 and 8.12). The words of the table don't say it for every row."""
    for line in reversed(stream.splitlines()):
        record=decode(line)
        if record["kind"]=="private-event":
            return "stop" in record["terminal"]
    return False

def compare(row,selection,receipt,source,manifest,reference,*,frozen_root=None):
    """selection is external to the image and receipt. Inputs are bytes except the first three."""
    r=receipt
    def unavailable(reason,checks):
        return dict(harness(reason,checks),image=selection["image"]["sha256"],
                    variant=row["variant"],observer=row["observer"],mode=selection["mode"],
                    stdout=None,unavailable=True)
    if not r["capture"]["launched"]:
        gate=r.get("gate") or {}
        return unavailable("withheld by the gate: "+gate["part"] if gate.get("decision")=="withheld" else "no child",{})
    g=r["g2"]
    m=decode(manifest)
    k=arm(row)
    mode=selection["mode"]
    obs=row["observer"]
    require(selection["variant"]==row["variant"] and selection["observer"]==obs and
            selection["key"]==row["fixture_key"] and selection["control"]==k,"independent row")
    require(mode in ("production","development"),"mode")
    require(r["image"]==selection["image"] and r["image"]["sha256"]==g["image_sha256"],
            "verified image")
    lost=_unchecked(r["capture"])
    try:
        code,out,err,live=terminated(r,capped=bool(lost))
        stopped=stopped_launch(r)
    except INVALID:
        if lost:
            return unavailable(lost,{})
        raise
    def wrong(end):
        target=reference if healthy is None else healthy
        return bool(out) if row.get("terminal_class")=="refusal" else violation(out,end,target)
    def verdict(result):
        if stopped is None:
            return result
        result=withheld(result,stopped)
        if wrong(prefix(out,reference)[1]):
            result["finding"]="published records"
        return result
    checks=diagnostic(err,code,out,row) if code in (3,4) else {}
    try:
        spec=selection["a1"]
        require(spec["plant"]==k and spec["variant"]==row["variant"] and
                spec["observer"]==obs and spec["mode"]==mode and spec["expected"]==g["expected"],"plan")
        bound_row,ref,triples,healthy,floor=resolved_expectations(
            spec,lambda item:selection["inputs"][item["sha256"]])
        require(encode(completed(row,ref,triples))==encode(bound_row) and reference==ref,"row bytes")
        row=bound_row
    except INVALID:
        if lost:
            return unavailable(lost,{})
        refusal=unavailable("missing or invalid expectation",checks)
        if not all(checks.values()):
            refusal.update(comparison="established mismatch",conclusion="incomplete")
        return refusal
    require(bound(manifest,g["manifest"]) and bound(manifest,selection["manifest"]) and
            bound(source,row["source"]) and (bound(reference,row["stream"])),"source or expected")
    for field in ("plan_sha256","comparison_sha256","build","image"):
        require(r[field]==selection[field],field)
    # Only an attested launch has the fields of this check.
    require(stopped or selection["wrapper_exit"]==0 and r["input_released"] and "exit" in r and
            r["process"]==r["completed_process"]==r["loaded"]["process"],"same child")
    subject,wire,fields=prepare(source,obs,selection["mixed"])
    require(bound(subject,row["subject"]) and bound(wire,row["emitted_offer"]) and
            fields["key"]==row["fixture_key"] and fields["profile"]==row["profile"] and
            fields["descriptor"]==row["edition"]==m["descriptor"] and
            m["source"]==fields["source"]==r["offered_sha256"] and m["subject"]==fields["subject"] and
            m["control"]==m["plant"]==r["control"]==g["control"]==k and m["mode"]==mode and
            g["variant"]==row["variant"] and g["observer"]==obs and (bound(reference,g["expected"])),"edition or variant")
    fields.update(mode=mode,variant=row["variant"],expected=digest(reference),image=r["image"]["sha256"])
    require(all(r["offer"][a]==b for a,b in fields.items()) and fields["image"]==g["image_sha256"],"run binding")
    sent=r.get("actual_child_stdin")
    require(all(bound(wire,t) for t in (r["offered_wire"],r["offer"]["child_stdin"])) and
            (stopped or sent["final"] and sent["EOF"] and bound(wire,sent)),"offer")
    if lost:
        # No verdict on the launch, but a wrong record stays visible. It establishes a mismatch only when the launch is
        # attested and nothing but the child's own exit is out of order: the program crashed (CONFORMANCE.md).
        result=unavailable(lost,{})
        result["matched"],end=prefix(out,reference)
        if wrong(end):
            result["finding"]="published records"
            whole=(r["stderr"]["capped"] or r["stderr"]["final"]) and not r["stderr"]["error"]
            if stopped is None and lost=="launcher unexpected exit" and whole:
                result["conclusion"]="established mismatch"
        return result
    state=r["capture"]
    faults={"A9":"missing projection owner","A10":"empty t1","A12":"empty t1","A15":"empty t1",
            "OB1":"block comparison","OB1p":"block comparison","OB2":"block comparison",
            "ED1":"full destination t1","IR1":"ticket index","PF1":"ticket table"}
    require(m["actions"]==selection["actions"],"bound U7 action list")
    before=before_decode(out,err,code)
    valid_live=(bound(live,r["live"]) and not r["live"]["error"] and not r["live"].get("capped") and
                state["eof_before_deadline"] and state["eof"] and not state["overflow"] and
                len(live)==state["live_bytes"]<=4096 and live.endswith(b"\n") and
                live.count(b"\n")==1 and b"\r" not in live)
    try:
        v=_live_object(live[:-1])
        valid_live=bool(valid_live and v["challenge"]==state["challenge"]==r["environment"]["LOOM_M2_CHALLENGE"]
                        and re.fullmatch("[0-9a-f]{32}",v["challenge"]) and (before or v["subject"]==digest(subject))
                        and m["edition"]=="M2-live-2")
    except INVALID:
        v={}
        valid_live=False
    if stopped:
        # No child can decode an offer it was not fully sent. Every identity taken must be the spawned one.
        valid_live=bool(valid_live and (before or sent and bound(wire,sent)) and
                        r["process"]==r.get("completed_process",r["process"])==r.get("loaded",r)["process"])
    root=Path(__file__).resolve().parent/"frozen"/"A1" if frozen_root is None else frozen_root
    if broke_off(row,k,out,err,code,reference):
        matched,end=prefix(out,reference)
        outcome="established mismatch" if wrong(end) else "incomplete"
        result=dict(conclusion=outcome,comparison=outcome,reason="a run that broke off, with exit %d"%code,actions=m["actions"],first=None)
        return verdict(finish(row,mode,fields["image"],v,out,code,triples,matched,False,result,valid_live))
    if row.get("terminal_class")=="refusal" and code not in (3,4):
        return verdict(refused(row,mode,fields["image"],v,out,err,code,triples,m["actions"],valid_live,before=before,root=root))
    if before:
        return verdict(decode_stop(row,mode,fields["image"],v,code,m["actions"],valid_live))
    # No plant ends at exit 3. A known text in its place says that the image ran out of something, as any run can.
    if (call_twin(k) or P2_ADDENDA.get(k)=="POP4") and not (code==3 and all(checks.values())):
        result=compare_p2(row,out=out,err=err,code=code,live=v,frozen=ref,
                          table_index=floor["source_index"],frozen_root=root,
                          healthy=healthy,manifest=m,floor=floor,capacity=spec.get("capacity"),
                          derived=triples if "healthy_minima" in spec else None)
        if not valid_live:
            # An invalid envelope cannot witness even a predicted cleanup failure.
            result.update(row_pass=False,cleanup="FAIL",reason="invalid live receipt")
        conclusion=("established mismatch" if not result["row_pass"] else
                    "incomplete" if code==4 else
                    "established mismatch" if code or result["first"] is not None else
                    "incomplete" if unfinished(ref) else "agreement")
        return verdict(dict(result,conclusion=conclusion,observer=obs,variant=row["variant"],
                            mode=mode,stdout=digest(out),image=fields["image"]))
    if code in (3,4):
        return verdict(resource_stop(row,v,out,err,code,m["actions"],reference,mode=mode,image=fields["image"],
                                     triples=triples,healthy=healthy,valid_live=valid_live))
    matched,_=prefix(out,reference)
    result=dict(conclusion="established mismatch",comparison="established mismatch",actions=m["actions"],first=None)
    ending=False
    try:
        require(k!="TP1" and code==(2 if k in faults else 0),"normal exit")
        diagnostics=action_evidence(selection["actions"],err)
        expected_errors=[("m1 child: "+faults[k]).encode()] if k in faults else []
        require(diagnostics==expected_errors and err==b"".join(x+b"\r\n" for x in err.splitlines()),
                "child diagnostics")
        if code==2:
            commits=[decode(x)["terminal"]["commit"] for x in out.splitlines()
                     if "commit" in decode(x).get("terminal",{})]
            require((commits[-1] if commits else None)==row["last_expected_commit"],"fault prefix")
        mismatch=row["comparison"].startswith("required mismatch")
        spec=difference(row,reference,source) if mismatch else None
        require(encode(selection.get("difference"))==encode(spec),"expected first difference")
        first=detector(k,out,reference,spec) if mismatch else None
        require(mismatch or out==reference,"unexpected stream")
        ending=True
        outcome=("established mismatch" if mismatch or code else
                 "incomplete" if unfinished(reference) else "agreement")
        result.update(conclusion=outcome,comparison=row["comparison"],first=first)
        transport(v,out)
        require(v["stdout_transport"]=="ok","unexpected transport stop")
    except INVALID as exc:
        # Transport evidence alone cannot establish a program violation. Nor can words beside a right record of E4 (E4-f): they are only no pass.
        if (ending and result["conclusion"]!="established mismatch" or
                row["profile"] in E4_PROFILES and k is None and code==0 and out==reference):
            result.update(conclusion="incomplete",comparison="incomplete")
        else:
            result.update(comparison="established mismatch")
        result.update(invalid_capture=True,reason=str(exc) or "malformed capture")
    if ending and k is None and not mismatch and code==0:
        terminal=row.get("terminal_class")
        if not isinstance(terminal,str) or terminal not in ENDINGS:
            ending=False
            result.update(conclusion="incomplete",comparison="incomplete",invalid_capture=True)
            result.setdefault("reason","unknown terminal class")
        elif v.get("status")!=ENDINGS[terminal]:
            ending=False
            result.update(conclusion="established mismatch",comparison="established mismatch")
            result.setdefault("reason","live terminal status")
    return verdict(finish(row,mode,fields["image"],v,out,code,triples,matched,ending,result,valid_live))

def selection_check(expected,results):
    keys=[(r["variant"],r["observer"],r["mode"]) for r in results]
    require(keys and len(keys)==len(set(keys))==len(expected) and set(keys)==set(expected),"replay selection")
    indexed=dict(zip(keys,results))
    disagreements=[]
    for (variant,observer,mode),r in indexed.items():
        require(re.fullmatch("[0-9a-f]{64}",r.get("image") or ""),"verified image")
        twin=indexed.get((variant,observer,"development"))
        if mode=="production" and twin is not None:
            same=r["stdout"] is not None and r["stdout"]==twin["stdout"]
            if not same or twin["image"]==r["image"]:
                disagreements.append(dict(variant=variant,observer=observer,
                                          same_output=same,
                                          distinct_images=twin["image"]!=r["image"]))
    failed=[key for key,r in indexed.items() if not r["row_pass"]]
    return dict(selection_pass=not failed and not disagreements,pairs_pass=not disagreements,
                disagreements=disagreements,failed_rows=failed)


# Translate the frozen observation points to the U7 site and paid-prefix fields.
# The outcome is the runtime's check of the action's postcondition at that point.
P2_HOOK_POINTS = {
    "A429": (("field", "d0.n2", 3),),
    "A430": (("added", "d0.n5", 5),),
    "A431": (("omitted", "d1.n0", 5),),
    "A432": (("added", "d0.n1", 3),),
    "A433": (("field", "d2.n0", 7),),
    "CA1-ticket": (("field", "d0.n1", 4),),
    "CA1-set": (("field", "d0.n1", 4),),
    "CA1p-ticket": (("field", "d0.n1", 4),),
    "CA1p-set": (("field", "d0.n1", 4),),
    "CB3": (("failed", "d0.n0", 4),),
    "CB3x": (("failed", "d0.n0", 4), ("omitted", "d0.n2", 4)),
    "CP1": (("omitted", "d0.n1", 3),),
    "CP1-move": (("omitted", "d0.n1", 3),),
    "CP1-omit": (("omitted", "d0.entry", 4),),
    "CP3a": (("omitted", "d0.n1", 3),),
    "CP3b": (("omitted", "d0.n1", 3), ("added", "d0.n1", 5)),
    "CP4": (("field", "d1.n0", 5),),
}
P2_MANIFEST_SHAPES = {
    "A429a": [1, 1, 2, 2],  # Both positions use cell 1 and producer 2.
    "A433p": [4, 7, True],  # Site-keyed to the entry live from 4, with its free test.
    "A434": [8, 9],        # Capacity and the next requested ordinal.
    "A435": [3, 2],        # Calculated and substituted width.
}
P2_ADDENDA = {
    "IX0Lx": "POP2", "TP1": "TP1", "TP2": "POP3",
    "GROW_PROJECTION_1": "POP4", "GROW_PAID_1": "POP4",
}


# A-1c, batch C. The hook rows of the table itself name the observations.
A1C_CONTROLS = {"CL1s", "DC2-twin", "DC3x", "DC5x", "DC6x", "DC6xp", "DC6xp-5", "DC6xp-6", "DC7x",
                "TJ1", "TJ1n", "TJ1p", "G17-visit", "G34-after-hold"}


def _frozen_json(root, name):
    with (root / name).open("rb") as stream:
        return decode(stream.read(8_000_001))


def _indexed_row(rows, index, row):
    require(type(index) is int and 0 <= index < len(rows) <= 500, "frozen row index")
    require(encode(rows[index]) == encode(row), "frozen row binding")


def _p2_floor(root, group, index, row, frozen, floor):
    if floor is None:
        floor = _frozen_json(root, f"addenda/MINIMA/{group}.json")["rows"][index]
    return floor_triples(floor, index, row, frozen, True)


def _p2_batch_expectations(root, index, row, manifest):
    table = _frozen_json(root, "addenda/FAULTS/FAULTS-A1B.json")
    require(table["table"] == "compiler/m2/frozen/A1/batch-B/CONTROLS.json" and
            len(table["rows"]) == 56, "fault table identity")
    fault, = [item for item in table["rows"] if item["index"] == index]
    require(all(fault[key] == row[key] for key in ("variant", "observer", "build_mode", "cleanup")) and
            fault["detector"] == row["first_detector_phase"] and
            fault["last_commit"] == row["last_expected_commit"]["commit_ordinal"], "fault row binding")
    text = fault["stderr"]
    require(type(fault["exit"]) is int and (fault["exit"] == 0 and text is None or
            fault["exit"] == 2 and isinstance(text, str) and "\n" not in text and "\r" not in text),
            "fault line binding")
    control = row["control"]
    observed = _frozen_json(root, "batch-B/OBSERVATIONS.json")[row["receipt"]]
    if control in P2_MANIFEST_SHAPES:
        require(observed["kind"] == "none" and not observed["hooks"] and observed["expected"],
                "manifest observation binding")
        require(manifest is not None and manifest.get("control") == control and
                manifest.get("mode") == row["build_mode"] and
                encode(manifest.get("shape")) == encode(P2_MANIFEST_SHAPES[control]), "plant manifest")
        points = ()
    else:
        points = P2_HOOK_POINTS[control]
        require(observed["kind"] == [kind for kind, _, _ in points] and len(points) == len(observed["hooks"]) and
                all(hook["kind"] == kind and hook["occurrences"] == 1 and hook["expect"]
                    for hook, (kind, _, _) in zip(observed["hooks"], points)), "runtime observation binding")
    actions = [dict(repetition=i, site=site, target=control, prefix=commit, outcome=1)
               for i, (_, site, commit) in enumerate(points, 1)]
    return fault["exit"], b"" if text is None else text.encode("utf-8") + b"\r\n", actions


def _a1c_expectations(root, row):
    """Exit, diagnostic and ordered observations of one planted row of batch C."""
    control = row["control"]
    if "predicate" in row:
        return 0, b"", []
    actions = []
    for i, hook in enumerate(row["hook"]["expected"], 1):
        # A failed operation comes before its commit, an omitted release after it.
        # The observations of O9 have no ordinal. They come after the last commit.
        prefix = hook.get("ordinal")
        if prefix is None:
            prefix = row["last_expected_commit"]["commit_ordinal"]
        elif row["hook"]["kind"] == "failed":
            prefix -= 1
        actions.append(dict(repetition=i, site=hook.get("site") or row["stop"]["site"], target=control,
                            prefix=prefix, outcome=1))
    fault = row["internal_fault"]
    if fault is None:
        return 0, b"", actions
    numbers = "frame {} ticket {}".format(fault.get("frame_activation"), fault.get("ticket_activation"))
    if fault["test"] == "O8 full destination":
        program = _frozen_json(root, "batch-C/" + row["source"]["path"])["program"]
        formal, = program["definitions"][program["entry"]]["parameters"]
        require(formal.rstrip("0123456789") == fault["cell"], "fault cell")
        text = "jump full destination {}.{} frame {} source {}".format(
            program["entry"], formal, fault["frame_activation"], fault["source"])
    elif fault["test"] == "O9 holder activation":
        text = "holder activation " + fault["cell"] + " " + numbers
    elif fault["test"] == "destination full":
        text = "full destination " + fault["cell"] + " " + numbers
    else:
        require(fault["test"] == "ticket table exhausted" and
                fault["ordinal"] == row["last_expected_commit"]["commit_ordinal"] + 1, "fault test")
        text = "ticket table"
    return 2, ("m1 child: " + text + "\r\n").encode(), actions


def _predicate(rule, out, frozen):
    """The first differing record is the named one. It and the rest follow the rule, and equality fails."""
    lines, healthy = out.splitlines(keepends=True), frozen.splitlines(keepends=True)
    at = rule["first_difference_record"] - 1
    before = b"".join(healthy[:at])
    require(len(before) == rule["prefix_bytes"] and digest(before) == rule["prefix_sha256"] and
            digest(healthy[at]) == rule["healthy_record_sha256"], "predicate prefix binding")
    require(lines[:at] == healthy[:at] and len(lines) > at and lines[at] != healthy[at], "first difference position")
    made, kept = decode(lines[at]), decode(healthy[at])
    require(lines[at] == encode(made) and made["site"] == rule["site"], "first difference site")
    if rule["control"] == "G17-visit":
        visits = made["visit"], made["terminal"]["stop"]["visit"]
        require(visits == (rule["variant_visit"],) * 2 and kept["visit"] == rule["healthy_visit"], "variant visit")
        kept["visit"] = kept["terminal"]["stop"]["visit"] = rule["variant_visit"]
        require(encode(kept) == lines[at] and lines[at + 1:] == healthy[at + 1:], "another field changed")
    return dict(index=at, site=made["site"], visit=made["visit"], old=digest(healthy[at]), new=digest(lines[at]))


def _p2_diagnostics(actions, err):
    lines = action_evidence(actions, err)
    require(err == b"".join(line + b"\r\n" for line in err.splitlines()), "diagnostic framing")
    return b"".join(line + b"\r\n" for line in lines)


def _last_commit(out):
    for line in reversed(out.splitlines()):
        commit = decode(line).get("terminal", {}).get("commit")
        if commit is not None:
            return commit
    return None


def _p2_ix0lx(row, out, frozen, root, table_index):
    table = _frozen_json(root, "addenda/POP2/FIRST-DIFFERENCE-R1.json")
    first, = [entry for entry in table["rows"] if entry["table_index"] == table_index]
    require(table["format"] == "FD-1-R1" and first["status"] == "DERIVED" and
            (first["control"], first["variant"], first["observer"], first["first_detector_phase"]) ==
            (row["control"], row["variant"], row["observer"], row["first_detector_phase"]), "IX0Lx difference binding")
    i, j = first["index"], first["fragment"]
    lines = frozen.splitlines(keepends=True)
    record = decode(lines[i])
    stage = record["fragments"][j]
    require((record["site"], record["visit"], stage["phase"], first["field"]) ==
            (first["site"], first["visit"], first["phase"], "reference") and
            stage["reference"] == first["old"] and stage["interned"] is True, "IX0Lx Stage binding")
    spec = dict(first, earlier=record["fragments"][:j])
    detector("IX0Lx", out, frozen, spec)
    return first


def _p2_cleanup(row, live, out, code, triples, k, ending):
    account = row["account"]
    minimum = dict(zip(MINIMUM, triples[k]))
    if ending:
        minimum = {key: max(value, account["minima"][key]) for key, value in minimum.items()}
    expected = {key: value for key, value in {**account, **account["raw_S2"]}.items()
                if key in COUNTERS or key == "evidence"}
    exact = {key: [live.get(key), value] for key, value in expected.items()
             if encode(live.get(key)) != encode(value)}
    valid = (set(live) == LIVE_KEYS["M2-live-2"] and live["edition"] == "M2-live-2" and
             live["phase"] == "decoded" and live["observer"] == row["observer"] and
             live["subject"] == row["subject"]["sha256"] and live["stdout_bytes"] == len(out) and
             re.fullmatch("[0-9a-f]{32}", live["challenge"]) and
             all(type(live[key]) is int and 0 <= live[key] <= MAX for key in (*COUNTERS, "records_published")))
    held = account["held_before_close"] if ending and code == 2 else 0
    minimum_ok = valid and all(live[key] >= n for key, n in minimum.items())
    clean = (minimum_ok and live["evidence"] == "ok" and not _first_identity(live) and
             live["held_before_close"] == held)
    return ("PASS" if clean else "FAIL"), minimum_ok, exact, minimum


def compare_p2(row, *, out, err, code, live, frozen, table_index, frozen_root, capacity=None,
               healthy=None, manifest=None, floor=None, derived=None):
    """Judge one planted row after the caller binds the installed tables and child capture."""
    root = Path(frozen_root)
    control = row["control"]
    group = "batch-C" if control in A1C_CONTROLS else P2_ADDENDA.get(control, "batch-B")
    if derived is None:
        directory = group if group.startswith("batch-") else f"addenda/{group}"
        controls = _frozen_json(root, f"{directory}/CONTROLS.json")
        _indexed_row(controls["rows"], table_index, row)
        triples = _p2_floor(root, group, table_index, row, frozen, floor)
    else:
        triples = derived  # resolved_derived has just made this row and its floors
    require(len(out) <= 8_000_000 and len(err) <= 8_000_000, "CAPPED capture")
    matched, _ = prefix(out, frozen)
    result = dict(comparison="established mismatch", first=None, last_commit=None, actions=[])
    ending = False
    try:
        if group == "batch-B":
            expected_exit, expected_err, actions = _p2_batch_expectations(root, table_index, row, manifest)
            require(_p2_diagnostics(actions, err) == expected_err, "fault text")
            result["actions"] = actions
        elif group == "batch-C":
            expected_exit, expected_err, actions = _a1c_expectations(root, row)
            require(_p2_diagnostics(actions, err) == expected_err, "fault text")
            result["actions"] = actions
            if control == "DC6xp":
                require(manifest["override"] is None and manifest["T"] == capacity, "calculated capacity")
            elif control.startswith("DC6xp-"):
                require(manifest["override"] == int(control[6:]), "fixed capacity")
        elif control in ("TP1", "TP2"):
            record, size = transport_failure(row, out, err, code, healthy)
            result["actions"] = row["hook"]["expected"]
            result["last_commit"] = row["hook"]["event"]
            expected_exit = row["child_exit"]
        elif control == "GROW_PROJECTION_1":
            # The watched growth sets its witness once. Only that guarded path returns 4.
            require(bound(err, row["stderr"]) and row["actions"] == row["hook"]["expected"],
                    "projection growth observation")
            result["actions"] = row["actions"]
            expected_exit = row["child_exit"]
        else:
            actions = ([dict(repetition=1, site="d0.n5", target="forget-first", prefix=5, outcome=1)]
                       if control == "IX0Lx" else row["actions"])
            require(bound(_p2_diagnostics(actions, err), row["stderr"]), "diagnostic bytes")
            result["actions"] = actions
            expected_exit = row.get("child_exit", row["reference_exit"])
        require(type(code) is int and code == expected_exit, "planted exit")
        if control not in ("TP1", "TP2"):
            result["last_commit"] = _last_commit(out)
            require(encode(result["last_commit"]) == encode(row["last_expected_commit"]), "last commit")
        if control == "IX0Lx":
            result["first"] = _p2_ix0lx(row, out, frozen, root, table_index)
            require(out.endswith(b"\n") and out.count(b"\n") == frozen.count(b"\n"), "IX0Lx output length")
        elif "predicate" in row:
            result["first"] = _predicate(row["predicate"], out, frozen)
        else:
            require(out == frozen, "stream bytes")
        ending = True
        result.update(comparison=row["comparison"], detector=row["first_detector_phase"])
        if control in ("TP1", "TP2"):
            transport(live, out, size)
            require(live["stdout_transport"] == "failed" and live["records_published"] == record,
                    "failed transport evidence")
        else:
            transport(live, out)
            require(live["stdout_transport"] == "ok", "unexpected transport stop")
        expected_status = {0: "done", 2: "invalid", 4: "injected"}[expected_exit]
        require(live["status"] == expected_status, "live terminal status")
        require(all(encode(live.get(k)) == encode(value) for k, value in row.get("live_record", {}).items()),
                "frozen live evidence")
    except INVALID as exc:
        result.update(reason=str(exc) or "malformed capture", comparison="established mismatch")
    try:
        cleanup, minimum_ok, exact, minimum = _p2_cleanup(row, live, out, code, triples, matched, ending)
    except INVALID:
        cleanup, minimum_ok, exact, minimum = "FAIL", False, {}, {}
    passed = (ending and "reason" not in result and minimum_ok and not exact and
              cleanup == row["account"]["cleanup"] == row["cleanup"])
    return dict(result, row_pass=passed, cleanup=cleanup, matched=matched, minimum=minimum,
                account_differences=exact, expected_ending=ending)


def p2_negative_controls(row, **capture):
    """Perturb a passing fault capture with an observed runtime action."""
    result = compare_p2(row, **capture)
    require(result["row_pass"] and capture["code"] == 2 and result["actions"], "passing observed fault required")
    out, err = capture["out"], capture["err"]
    lines = out.splitlines(keepends=True)
    for index in range(len(lines) - 1, -1, -1):
        event = decode(lines[index])
        commit = event.get("terminal", {}).get("commit")
        if commit is not None:
            commit["commit_ordinal"] += 1
            lines[index] = encode(event)
            break
    stderr_lines = err.splitlines(keepends=True)
    changes = {
        "wrong text": dict(err=b"".join(stderr_lines[:-1]) + b"m1 child: wrong diagnostic\r\n"),
        "wrong last commit": dict(out=b"".join(lines)),
        "missing observation": dict(err=b"".join(stderr_lines[1:])),
    }
    reasons = {"wrong text": "fault text", "wrong last commit": "last commit",
               "missing observation": "action observations"}
    verdicts = {name: compare_p2(row, **dict(capture, **change)) for name, change in changes.items()}
    require(all(not verdict["row_pass"] and verdict.get("reason") == reasons[name]
                for name, verdict in verdicts.items()), "negative comparer controls")
    return verdicts
