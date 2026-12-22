"""Bounded, source-derived E3 paper writer for this card's valid starts.

Logical evidence records below have a NEW local envelope. Exact comparisons
against byte-cases cover only its purchased fragments and its projection bytes.
No REF program.ml row, physical access, storage, holder or I/O trace is inferred.
"""
from dataclasses import dataclass
import json

MAX_REACHES = 256
MAX_RECURSION = 40
MAX_PAID = 224
MAX_VALUE_NODES = 512
MAX_VALUE_HEIGHT = 30
MAX_LABELS = 96
MAX_LINE = 365_000
BUILTINS = {"option": 2, "order": 3, "truth": 2}
ZERO = (0, 0)
SCHEDULED_STAGES = {"hold": "after_full_hold", "commit": "after_commit"}

class OutOfScope(Exception):
    """Unmodeled input or reached local cap; not an E3 judgment."""

class End(Exception):
    def __init__(self, mode, info, ident):
        super().__init__(mode)
        self.mode, self.info, self.ident = mode, info, ident

def need(p, why):
    if not p:
        raise OutOfScope(why)

def byte_line(obj):
    # E3 EDITION:110: supplied UTF-8 strings and natural numerals, sorted keys.
    # Within inherited parser's allowed scalar set JSON escaping is exactly the
    # specified quote/backslash rule; non-printing control characters are not
    # admitted by our test input construction.
    payload = (json.dumps(obj, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    need(len(payload) <= MAX_LINE, "CAPPED serialized test line")
    return payload

def natural(n):
    return ("natural", n)

def bits(x):
    return max(x.bit_length(), 1)

def plus(a, b):
    return [a[0]+b[0], a[1]+b[1]]

def minus(a, b):
    return [a[0]-b[0], a[1]-b[1]]

def depth_size(v):
    if v[0] == "natural":
        return 1, 1
    c = v[1] if v[0] == "tuple" else (v[4],)
    sizes = [depth_size(x) for x in c]
    return 1+max((x[0] for x in sizes), default=0), 1+sum(x[1] for x in sizes)

def value_bound(v):
    h, s = depth_size(v)
    need(h <= MAX_VALUE_HEIGHT and s <= MAX_VALUE_NODES, "CAPPED constructed value")

@dataclass(frozen=True)
class Obtained:
    val: tuple
    origin: dict
    paid: int
    bound_at: int | None = None

class Writer:
    def __init__(self, offer, observer):
        self.offer, self.observer = offer, observer
        self.profile = offer["context"]["descriptors"]["profile"]
        need(observer in ("ordinary", "linked-exact") and self.profile in ("a3a-pair", "a3b-pair"), "unmodeled observer/profile")
        need(len(offer["offered"]) == 1 and len(offer["pool"]) <= MAX_LABELS, "outside bounded offers")
        self.definitions = offer["program"]["definitions"]
        self.root = offer["program"]["entry"]
        need(len(self.definitions[self.root].get("parameters", ())) == 1, "only plain unary entry")
        need(len(self.definitions) <= 16 and sum(len(x["sites"]) for x in self.definitions.values()) <= 192, "CAPPED written graph")
        self.declarations = dict(BUILTINS)
        written = offer["declarations"]
        for k, n in (written.items() if isinstance(written, dict) else written):
            need(k not in self.declarations, "duplicate choice; pre-entry outside writer")
            self.declarations[k] = n
        self.choice_order = {k:i for i,k in enumerate((*BUILTINS, *sorted(set(self.declarations)-set(BUILTINS), key=lambda v:v.encode("utf-8"))))}
        self.balance = [offer["grant"]["W"], offer["grant"]["C"]]
        self.paid_pair = [0, 0]
        self.commits = self.reaches = self.next_id = 0
        self.activation = 1
        self.visits = {}
        self.records = []
        self.open_subjects = []
        self.pending = []
        self.assignments = set()
        self.commit_ids = {}
        self.sample = None
        self.selected = tuple(offer["selection"])
        self.schedule = offer["context"]["schedule"]
        if self.schedule == "no-external-interruption":
            self.schedule = None
        self.names = {}
        self.resolved = {}
        self.height = {}
        self.size = {}
        self.raw_pool = offer["pool"]
        for r in self.raw_pool:
            self.resolve(r, ())
        need(len(set(self.resolved.values())) == len(self.resolved), "duplicate catalogue content")
        offered = offer["admissions"][offer["offered"][0]]
        self.offered_value = self.resolved[offered]
        roots = [offered, *offer["builtin_pool"]]
        roots += [n[1] for d in self.definitions.values() for n in d["sites"].values() if n[0] == "literal"]
        rooted = set()

        def walk(r):
            if r in rooted:
                return
            rooted.add(r)
            a = self.raw_pool[r]
            for child in (a[1] if isinstance(a,list) and a[0]=="tuple" else [a[4]] if isinstance(a,list) and a[0]=="case" else []):
                walk(child)

        for r in roots:
            walk(r)
        for r, v in self.resolved.items():
            if r in rooted or v[0] == "natural":
                if v[0] == "case":
                    need(v[1] in self.declarations and v[2]==self.declarations[v[1]] and 0<=v[3]<v[2], "invalid rooted case")
                self.names[v] = ["canonical", "natural-zero"] if v == natural(0) else ["pool", r]
        self.empty = ("tuple", ())
        self.none = ("case", "option", 2, 0, self.empty)
        self.names.setdefault(self.empty, ["builtin","empty-tuple"])
        self.names.setdefault(self.none, ["builtin","none"])
        context = {k:v for k,v in offer["context"].items()}
        context.update(offered=offer["offered"], selection=offer["selection"],
                       choices=self.declarations, entry=self.root, grant=offer["grant"],
                       admitted_input=self.names[self.offered_value])
        if natural(0) in self.names:
            context["canonical_zero"] = ["canonical","natural-zero"]
        if self.profile == "a3b-pair":
            coverage = {key: ("all-variable-head" if any(all(p[0]=="var" for p in row["patterns"]) for row in d["rules"]) else
                              "coverage-unestablished") for key,d in self.definitions.items() if "rules" in d}
            context["meaning_manifest"] = {"head_coverage": coverage,
                "possible_effects": ["unmatched-call"] if "coverage-unestablished" in coverage.values() else []}
        self.context = context

    def resolve(self, r, seen):
        need(r in self.raw_pool and r not in seen and len(seen)<MAX_VALUE_HEIGHT, "invalid/unbounded catalogue")
        if r in self.resolved:
            need(len(seen)+self.height[r]<=MAX_VALUE_HEIGHT, "CAPPED cached catalogue height")
            return self.resolved[r]
        a = self.raw_pool[r]
        child = []
        if type(a) is int:
            need(0<=a and bits(a)<=129, "outside bounded natural")
            v = natural(a)
        elif a[0] == "natural":
            w,s = a[1:]
            need(w==len(s) and 1<=w<=129 and set(s)<={"0","1"} and (w==1 or s[-1]=="1"), "invalid natural digits")
            v = natural(int(s[::-1],2))
        elif a[0] == "tuple":
            child = a[1]
            v = ("tuple", tuple(self.resolve(x, seen+(r,)) for x in child))
        else:
            need(a[0]=="case", "unmodeled catalogue form")
            key,count,alt,payload = a[1:]
            child = [payload]
            v = ("case",key,count,alt,self.resolve(payload,seen+(r,)))
        self.height[r] = 1+max((self.height[x] for x in child),default=0)
        self.size[r] = 1+sum(self.size[x] for x in child)
        need(len(seen)+self.height[r]<=MAX_VALUE_HEIGHT and self.size[r]<=MAX_VALUE_NODES, "CAPPED catalogue expansion")
        self.resolved[r]=v
        return v

    @staticmethod
    def contribution(v):
        return bits(v[1]) if v[0]=="natural" else 1

    def header(self, v):
        # Label and width/arity are modeled header evidence; no payload access,
        # tag test, or builtin_none field needed to contribute one for a case.
        h = {"reference":self.names[v], "kind":v[0], "amount":self.contribution(v)}
        if v[0]=="natural":
            h["width"] = bits(v[1])
        if v[0]=="tuple":
            h["arity"] = len(v[1])
        return h

    @staticmethod
    def identity(d,n,v,a):
        return {"definition":d,"occurrence":n,"site":f"{d}.{n}","visit":v,"activation":a}

    def reach(self,d,n,a):
        self.reaches += 1
        need(self.reaches<=MAX_REACHES, "CAPPED reached sites")
        k = d,n
        self.visits[k]=self.visits.get(k,0)+1
        return self.identity(d,n,self.visits[k],a)

    def envelope(self, kind, op, where):
        return {"kind":kind,"batch":self.offer["batch"],"start":self.offer["start"],
                "observer":self.observer,"start_context":self.context,"event":op,**where}

    def emit(self,r):
        need(len(self.records)<=MAX_REACHES*3, "CAPPED records")
        self.records.append(r)

    def row(self, op, d,n,a):
        i=self.reach(d,n,a)
        r=self.envelope("private-event",op,i)
        r.update(available_before=self.balance.copy(),committed_prefix=self.commits,
                 committed_pair=self.paid_pair.copy(), requested=None,attempted_debit=None,
                 debit_attempted=False,request_prefix=[],fragments=[],holds=[],release=[],
                 outstanding_final=[0,0],event_debit=[0,0],
                 pending_operands=[self.snapshot(p) for p in self.pending if p["kind"] in ("primitive","call","get","length")],
                 pending_construction=[self.snapshot(p) for p in self.pending if p["kind"] in ("tuple","case")])
        return i,r

    @staticmethod
    def snapshot(p):
        return {**p, "positions":p["positions"].copy()}

    def position(self,j,v,with_header=False):
        p={"position":j,"reference":self.names[v.val],"origin":v.origin,"paid_event":v.paid}
        if with_header:
            p["contribution"]=self.header(v.val)
        return p

    def get_children(self,d,n,a,kind,names,env,nesting,frames):
        p={"definition":d,"occurrence":n,"activation":a,"kind":kind,"await":1,"positions":[]}
        if not names:
            return []
        vv=[]
        self.pending.append(p)
        try:
            for j,child in enumerate(names,1):
                p["await"]=j
                val=self.eval(d,child,a,env,False,nesting+1,frames)
                vv.append(val)
                p["positions"].append(self.position(j,val,kind in ("tuple","case")))
        finally:
            self.pending.pop()
        return vv

    def matches_schedule(self,i,where):
        return (self.schedule is not None and self.schedule["after"]==where and
                self.schedule["selection"]==[i["definition"],i["occurrence"],i["visit"]])

    def stop_boundary(self,r,i,where,held=ZERO):
        if not self.matches_schedule(i,where):
            return
        stop={"after":where, "cause":self.schedule["cause"],"phase":"HostStop",
              **{k:i[k] for k in ("site","definition","occurrence","visit")},
              "committed_prefix":self.commits,"committed_pair":self.paid_pair.copy(),
              "outstanding_at_stop":list(held)}
        if where in SCHEDULED_STAGES:
            stop["scheduled_stage"]=SCHEDULED_STAGES[where]
        if where=="hold":
            r["fragments"] += [{"kind":"HostStop"}, {"kind":"Release","pair":list(held)}]
            r["release"].append(list(held))
        if where=="commit":
            assert "commit" in r["terminal"]
            r["terminal"]["stop"]=stop
        else:
            r["terminal"]={"stop":stop}
        r["available_after"] = self.balance.copy()
        self.emit(r)
        raise End("scheduled", {"cause":stop["cause"]},i)

    def refused(self,r,i,axis,phase,unreached):
        r["terminal"]={"refusal":{"axis":axis,"phase":phase,"site":i["site"],"visit":i["visit"]}}
        r["available_after"]=self.balance.copy()
        self.emit(r)
        if unreached:
            rec=self.envelope("private-structure","rule-selection",i)
            rec.update(selection="unreached",callee=r["callee"])
            self.emit(rec)
        raise End("cut",{"axis":axis},i)

    def pay(self, op,d,n,a, row_name, price, get_effect, operands=(), check="WorkCheck",
            fields=None, validate=None, unreached=False, dig=None, arithmetic=None):
        """Begin at actual priced reach, not arrival at the parent expression."""
        i,r = self.row(op,d,n,a)
        r["row"]=row_name
        if fields is not None:
            r.update(fields)
        self.stop_boundary(r,i,"before-quote")
        supplied = validate() if validate is not None else None
        with_amounts=op in ("primitive","get","length","case","tuple")
        ready=[self.position(j,v,with_amounts) for j,v in enumerate(operands,1)]
        if ready:
            r["obtained_positions"]=ready
        quote={"kind":"Quote"}
        if supplied is not None:
            quote["ordered_assignments"] = supplied
        if ready:
            quote["positions"]=ready
        r["fragments"].append(quote)
        W,C=self.balance
        if arithmetic is not None:
            w, width, reserved, scratch, possible=arithmetic
            r.update(debit_attempted=True,requested=[w,None],attempted_debit=[w,None],
                     request_prefix=[w])
            wc={"kind":"WorkCheck","affordable":W>=w,"deficit":max(w-W,0)}
            r["fragments"].append(wc)
            if W<w:
                lower=max(0,possible[0]-C)
                upper=max(0,possible[1]-C)
                wc.update(construction_deficit_range=[lower,upper],
                          construction_status="sufficient" if upper==0 else "short" if lower>0 else "undetermined")
                self.refused(r,i,"work","WorkCheck",unreached)
            r["fragments"].append({"kind":"WorkHold","pair":[w,0],"reserved_digits":reserved,"scratch":scratch})
            r["holds"].append([w,0])
            c=width()
            r["fragments"].append({"kind":"SizePass","result_width":c})
            r["fragments"].append({"kind":"ConstructionCheck","affordable":C>=c,"deficit":max(c-C,0)})
            if C<c:
                r.update(requested=[w,c],attempted_debit=[w,c],request_prefix=[w,c])
                r["fragments"].append({"kind":"Release","pair":[w,0]})
                r["release"].append([w,0])
                self.refused(r,i,"construction","ConstructionCheck",unreached)
        else:
            w,c=price
            r.update(debit_attempted=True,requested=[w,c],attempted_debit=[w,c],request_prefix=[w,c])
            quote["requested"]=[w,c]
            wcheck={"kind":check,"work_affordable":W>=w,"work_deficit":max(w-W,0)}
            if check=="PairCheck":
                wcheck.update(construction_affordable=C>=c,construction_deficit=max(c-C,0))
            r["fragments"].append(wcheck)
            if W<w or C<c:
                self.refused(r,i,"work" if W<w else "construction",check,unreached)
        q=[w,c]
        r.update(requested=q,attempted_debit=q,request_prefix=q)
        r["fragments"].append({"kind":"FullHold","pair":q})
        r["holds"].append(q)
        self.stop_boundary(r,i,"hold",q)
        case_result,extra=get_effect() if get_effect is not None else (None,{})
        extra={} if extra is None else extra.copy()
        if case_result is not None:
            if op in ("case","tuple") or (op=="primitive" and (row_name.startswith(("add.natural","sub.natural","compare.same-width","compare.different-width")))) or (op=="length" and row_name=="length.tuple"):
                value_bound(case_result)
                hit = case_result in self.names
                if not hit:
                    self.next_id+=1
                    self.names[case_result]=["formed",self.next_id]
                extra.update(interned=hit,reference=self.names[case_result])
            else:
                extra["reference"]=self.names[case_result]
        if dig is not None:
            extra["digit_inspection"]=dig()
        r["fragments"].append({"kind":"Stage",**extra})
        need(self.commits < MAX_PAID, "CAPPED paid events")
        self.balance = minus(self.balance,q)
        self.paid_pair = plus(self.paid_pair,q)
        self.commits += 1
        paid = self.commits
        commit={"ord":paid,"debit":q,"available":self.balance.copy(),**extra}
        r["fragments"].append({"kind":"Commit","ord":paid})
        r.update(terminal={"commit":commit},event_debit=q,available_after=self.balance.copy())
        self.commit_ids[paid]=i
        if self.selected==(d,n,i["visit"]):
            self.sample=[q,self.balance.copy()]
        self.stop_boundary(r,i,"commit")
        self.emit(r)
        return case_result, i, paid

    def eval(self,d,n,a,env,tail,nesting,frames):
        need(nesting<MAX_RECURSION and frames<MAX_RECURSION, "CAPPED evaluator depth")
        v=self.definitions[d]["sites"][n]
        op=v[0]
        if op=="literal":
            x=self.resolved[v[1]]
            vv,i,p=self.pay("literal",d,n,a,"literal.read",(1,0),lambda:(x,{"pool_label":v[1]}),fields={"pool_label":v[1]})
            return Obtained(vv,i,p)
        if op=="local":
            binder=v[1]
            x=env[binder]
            def effect():
                return x.val,{"binder":binder,"bound_at_prefix":x.bound_at,"bound_origin":x.origin}
            vv,i,p=self.pay("local",d,n,a,"local.read",(1,0),effect,fields={"binder":binder})
            return Obtained(vv,i,p)
        if op=="let":
            x=self.eval(d,v[1],a,env,False,nesting+1,frames)
            # Let doesn't have an event/observer visit; its record carries scope identity.
            ident={"definition":d,"occurrence":n,"site":f"{d}.{n}","activation":a}
            r=self.envelope("private-structure","let-extension",ident)
            binder=f"{d}.{n}"
            r.update(binder=binder,reference=self.names[x.val],origin=x.origin,paid_event=x.paid,
                     bound_at_prefix=self.commits)
            self.emit(r)
            env={**env,binder:Obtained(x.val,x.origin,x.paid,self.commits)}
            return self.eval(d,v[2],a,env,tail,nesting+1,frames)
        if op=="tuple":
            vs=self.get_children(d,n,a,"tuple",v[1],env,nesting,frames)
            h=sum(self.contribution(x.val) for x in vs)
            j=len(vs)
            def effect():
                return ("tuple",tuple(x.val for x in vs)),{"header_arity":j,"slots":[self.names[x.val] for x in vs]}
            vv,i,p=self.pay("tuple",d,n,a,"tuple.form",(h+j+1,j+1),effect,vs,"PairCheck")
            return Obtained(vv,i,p)
        if op=="case":
            key,alt,sub=v[1:]
            need(key in self.declarations and 0<=alt<self.declarations[key], "invalid written case")
            u,=self.get_children(d,n,a,"case",[sub],env,nesting,frames)
            def effect():
                return ("case",key,self.declarations[key],alt,u.val),{"choice":key,"resolved_choice":self.choice_order[key],
                    "alternative":alt,"slots":[self.names[u.val]]}
            vv,i,p=self.pay("case",d,n,a,"case.form",(self.contribution(u.val)+2,2),effect,[u],"PairCheck")
            return Obtained(vv,i,p)
        if op=="case_of":
            need(self.profile=="a3b-pair", "case_of missing row on a3a")
            return self.analysis(d,n,a,env,tail,nesting,frames,v)
        if op=="call":
            info=self.definitions[v[1]]
            vv=self.get_children(d,n,a,"call",v[2],env,nesting,frames)
            need(0 < len(vv)==len(info["parameters"]), "call arity")
            return self.invoke(d,n,a,tail,nesting,frames,v[1],info,vv)
        if op=="prim":
            return self.primitive(d,n,a,env,nesting,frames,v)
        if op in ("get","length"):
            return self.inspection(d,n,a,env,nesting,frames,v)
        raise OutOfScope("unmodeled node")

    def analysis(self,d,n,a,env,tail,nesting,frames,v):
        i=self.reach(d,n,a)
        en=self.envelope("private-structure","analysis-enter",i)
        key=v[2]
        en.update(choice=key,subject_site=v[1],prior_commits=self.commits)
        self.emit(en)
        self.open_subjects.append(i)
        x=self.eval(d,v[1],a,env,False,nesting+1,frames)
        assert self.open_subjects.pop()==i
        row=self.envelope("private-structure","analysis-select",i)
        val=x.val
        branch=next(((pos,b) for pos,(alt,b) in enumerate(v[3]) if val[0]=="case" and val[1]==key and val[3]==alt),None)
        row.update(choice=key,subject_reference=self.names[val],subject_origin=x.origin,paid_event=x.paid)
        if branch is not None:
            pos,body=branch
            binding=f"{d}.{n}.b{pos}"
            u=Obtained(val[4],i,x.paid,self.commits)
            row.update(selection="branch",branch_position=pos,binder=binding,
                       payload_reference=self.names[u.val],slot_reads=[0])
            env={**env,binding:u}
        elif val[0]=="case" and val[1]==key:
            row.update(selection="else",slot_reads=[])
            body=v[4]
            need(body is not None,"invalid incomplete coverage")
        else:
            row.update(selection="Q-CaseNone",slot_reads=[])
            body=None
        self.emit(row)  # explicitly before selected substitution/next event.
        if body is None:
            return Obtained(self.none,{"kind":"Q-CaseNone",**i},x.paid)
        return self.eval(d,body,a,env,tail,nesting+1,frames)

    def invoke(self,d,n,a,tail,nesting,frames,callee,f,vv):
        ruled="rules" in f
        if ruled:
            need(self.profile=="a3b-pair","rule-selection missing row on a3a")
        jump = tail and d==callee
        def verify():
            ids=[p.paid for p in vv]
            need(all(x in self.commit_ids and x not in self.assignments for x in ids) and len(set(ids))==len(ids),
                 "unverified call supplier")
            self.assignments.update(ids)
            return [{"position":j,"paid_event":p.paid,"producer":self.commit_ids[p.paid],"origin":p.origin}
                    for j,p in enumerate(vv,1)]
        def stage():
            return (None,{"callee":callee,"bindings":[{"parameter":k,"reference":self.names[p.val]}
                    for k,p in zip(f["parameters"],vv)],"next_activation":self.activation+1,
                    "transition":"jump" if jump else "call"})
        _,i,p=self.pay("call",d,n,a,"call.ordinary",(1,0),stage,vv,fields={"callee":callee},
                       validate=verify,unreached=ruled)
        self.activation+=1
        y=self.activation
        if ruled:
            rx=self.envelope("private-structure","rule-selection",i)
            rx.update(callee=callee,callee_activation=y,call_paid_event=p,
                      arguments=[self.position(j,z) for j,z in enumerate(vv,1)])
            failures=[]
            for rid,rule in enumerate(f["rules"]):
                store={}
                tests=[]
                failed=None
                for j,(pat,arg) in enumerate(zip(rule["patterns"],vv),1):
                    if not self.pattern(pat,arg.val,store,tests,j,0):
                        failed=j
                        break
                if failed is not None:
                    failures.append({"rule":rid,"parameter_position":failed,"tests":tests,
                                     "discarded":{k:self.names[v] for k,v in store.items()}})
                    continue
                chosen={f"{callee}.r{rid}.{k}":Obtained(v,i,p,self.commits) for k,v in store.items()}
                rx.update(selection="matched",rule=rid,tests=tests,rejected=failures,
                          substitution={k:self.names[z.val] for k,z in chosen.items()})
                self.emit(rx)
                body=self.eval(callee,rule["body"],y,chosen,True,nesting+1,frames if jump else frames+1)
                return Obtained(body.val,i,p)
            rx.update(selection="unmatched",rejected=failures)
            self.emit(rx)
            vals=[self.display(x.val) for x in vv]
            raise End("failure",{"held":[],"payload":{"definition":callee,"arguments":vals}},i)
        chosen={f"{callee}.{k}":Obtained(z.val,z.origin,z.paid,self.commits) for k,z in zip(f["parameters"],vv)}
        body=self.eval(callee,f["root"],y,chosen,True,nesting+1,frames if jump else frames+1)
        return Obtained(body.val,i,p)

    def pattern(self,p,v,store,trace,j,depth):
        if p[0]=="var":
            store[p[1]]=v
            trace.append({"parameter_position":j,"payload_depth":depth,"kind":"variable","variable":p[1]})
            return True
        key,number,children=p[1:]
        test={"parameter_position":j,"payload_depth":depth,"kind":"constructor",
              "expected":[self.choice_order[key],number],"reference":self.names[v],
              "actual_kind":v[0],"slot_reads":[]}
        trace.append(test)
        if v[0]!="case":
            return False
        test["actual"]=[self.choice_order[v[1]],v[3]]
        if v[1]!=key or v[3]!=number:
            return False
        test["slot_reads"]=[0]
        return v[4]==self.empty if not children else self.pattern(children[0],v[4],store,trace,j,depth+1)

    def primitive(self,d,n,a,env,nesting,frames,v):
        op=v[1]
        x,y=self.get_children(d,n,a,"primitive",v[2],env,nesting,frames)
        f=[x,y]
        q=self.contribution(x.val)+self.contribution(y.val)+1
        # Work-only private spelling for E3 wrong-kind not invented as
        # byte-level evidence; this is the paper writer's common zero-C arm.
        if x.val[0]!="natural" or y.val[0]!="natural":
            vv,i,p=self.pay("primitive",d,n,a,op+".wrong-kind",(q,0),lambda:(self.none,{}),f)
            return Obtained(vv,i,p)
        u,t=x.val[1],y.val[1]
        L,R=bits(u),bits(t)
        m=max(L,R)
        P=bits(2*(L+R+2))
        if op=="compare":
            w=L+R+4+4*P+(2*m if L==R else 0)
            nd=0 if u<t else 1 if u==t else 2
            def digits():
                out=[]
                if L==R:
                    for b in range(m-1,-1,-1):
                        aa,bb=(u>>b)&1,(t>>b)&1
                        out.append([b,aa,bb])
                        if aa!=bb:
                            break
                return out
            def effect():
                return ("case","order",3,nd,self.empty),{"choice":"order","alternative":nd,"slots":[self.names[self.empty]]}
            zz,i,p=self.pay("primitive",d,n,a,"compare."+("same-width" if L==R else "different-width"),
                            (w,2),effect,f,"PairCheck",dig=digits)
        else:
            need(op in ("add","sub"),"unmodeled primitive")
            reserved=m+1 if op=="add" else L
            w=L+R+reserved+4*P+2*(m+1)
            if op=="add":
                possible=(L+1,L+1) if L==R and L>=2 else (m,m+1)
                arithmetic=lambda:u+t
            else:
                possible=((1,1) if L<R else (1,max(1,L-1)) if L==R else
                          (1,L) if L==R+1 else (L-1,L))
                arithmetic=lambda:max(u-t,0)
            zz,i,p=self.pay("primitive",d,n,a,op+".natural",None,lambda:(natural(arithmetic()),{}),f,
                            arithmetic=(w,lambda:bits(arithmetic()),reserved,4*P,possible))
        return Obtained(zz,i,p)

    def inspection(self,d,n,a,env,nesting,frames,v):
        op=v[0]
        vv=self.get_children(d,n,a,op,v[1:],env,nesting,frames)
        val=vv[0].val
        if op=="length" and val[0]=="tuple":
            j=len(val[1]);p=bits(j)
            row="length.tuple";q=(1+p,p);effect=lambda:(natural(j),{"observed_arity":j})
        elif op=="get" and val[0]=="tuple" and vv[1].val[0]=="natural":
            j,k=len(val[1]),vv[1].val[1]
            q=(2+bits(k),0)
            # Quote is the shared paid prefix, not a peek at selected slot.
            row="get.tuple-natural"
            def effect():
                skip=j==0 or bits(k)>bits(j)
                inside=not skip and k<j
                return (val[1][k] if inside else self.none), {"position_checked":not skip,
                        "route":"inside" if inside else "outside", "slot_reads":[k] if inside else []}
        else:
            row=op+".wrong-kind"
            q=(1+sum(self.contribution(x.val) for x in vv),0)
            effect=lambda:(self.none,{"position_checked":False,"slot_reads":[]})
        zz,i,p=self.pay(op,d,n,a,row,q,effect,vv,"PairCheck" if q[1] else "WorkCheck")
        return Obtained(zz,i,p)

    def display(self,v):
        if v[0]=="natural":
            return v[1]
        # Logical display only outside fixture's exact scheduled projection.
        if v[0]=="tuple":
            return {"tuple":[self.display(c) for c in v[1]]}
        return {"choice":v[1],"alternative":v[3],"payload":self.display(v[4])}

    def run(self):
        final={"public_actions":[],"later_readable_state":{}}
        mode="return"
        try:
            inp=self.offered_value
            binder=f"{self.root}.{self.definitions[self.root]['parameters'][0]}"
            x,i,p=self.pay("entry",self.root,"entry",1,"top.entry",(1,0),
                           lambda:(inp,{"binder":binder}),fields={"binder":binder})
            val=self.eval(self.root,self.definitions[self.root]["root"],1,
                          {binder:Obtained(x,i,p,self.commits)},True,0,1)
            final["result"]=self.display(val.val)
        except End as e:
            mode=e.mode
            if mode=="failure":
                final["failure"]=e.info
            else:
                final["stop"]=e.info
                for op in reversed(self.open_subjects):
                    cut=self.envelope("private-structure","analysis-subject-cut",op)
                    cut.update(originating_stop=e.ident, committed_prefix=self.commits)
                    self.emit(cut)
        if self.observer=="linked-exact":
            q,bal=self.sample if self.sample is not None else ([0,0],self.balance.copy())
            final.update(selected_debit=q,available=bal)
        projection={"batch":self.offer["batch"],"kind":"public-projection","observer":self.observer,
                    "private_projection_accesses":[],"projection":final,"start":self.offer["start"]}
        # For non-scheduled compound projection the model does not claim
        # native rendering, access trace or reserved result ownership.
        return {"records":self.records,"projection":projection,"outcome":mode,
                "commits":self.commits,"paid":self.paid_pair,"available":self.balance,
                "assignments":len(self.assignments),"formed_misses":self.next_id}

def run(offer, observer="linked-exact"):
    return Writer(offer,observer).run()
