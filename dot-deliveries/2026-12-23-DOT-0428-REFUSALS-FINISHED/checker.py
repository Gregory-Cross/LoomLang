"""Proposed table interpreter; no evaluator/writer import. PASS is not admission."""
import json,pathlib,sys,re
from collections import Counter
sys.set_int_max_str_digits(0)
TABLE=json.loads(pathlib.Path(__file__).with_name("TABLE.json").read_text())
class Fault(Exception):
    def __init__(self,rule,path,reason):self.record=dict(status="TOOL",rule=rule,path=path or "",reason=reason)
def fault(rule,path,reason):raise Fault(rule,path,reason)
def path(p,k):return p+"/"+str(k).replace("~","~0").replace("/","~1")
class Reader:
    def __init__(self,raw,policy):self.b=raw;self.i=0;self.p=policy
    def ws(self):
        while self.i<len(self.b) and self.b[self.i] in self.p["spaces"].encode():self.i+=1
    def bad(self,r,p,msg):fault(r,p,f"{msg} at byte {self.i}")
    def char(self):
        return self.b[self.i:self.i+1]
    def text(self,p):
        self.i+=1;a=self.i
        while self.i<len(self.b):
            c=self.b[self.i]
            if c==34:
                try:v=self.b[a:self.i].decode("utf8","strict")
                except UnicodeDecodeError as e:self.i=a+e.start;self.bad("T03",p,"invalid UTF-8")
                self.i+=1;return v
            if c==92 and not self.p["escapes"]:self.bad("T01",p,"escape not allowed")
            if c<32:self.bad("T02",p,"control character")
            self.i+=1
        self.bad("T04",p,"unfinished string")
    def value(self,p="",depth=0):
        self.ws();c=self.char()
        if c==b'"':return self.text(p)
        if c in (b"{",b"["):
            if depth>=self.p["max_open"]:self.bad("T08",p,"too many open containers")
            obj=c==b"{";v={} if obj else [];end=b"}" if obj else b"]";self.i+=1;self.ws()
            if self.char()==end:self.i+=1;return v
            while True:
                self.ws()
                if obj:
                    if self.char()!=b'"':self.bad("T09",p,"expected member name")
                    k=self.text(p);where=path(p,k)
                    if k in v and not self.p["duplicates"]:self.bad("T07",where,"duplicate member")
                    self.ws()
                    if self.char()!=b":":self.bad("T09",where,"expected colon")
                    self.i+=1;v[k]=self.value(where,depth+1)
                else:
                    where=path(p,len(v));v.append(self.value(where,depth+1))
                self.ws();c=self.char()
                if c==end:self.i+=1;return v
                if c!=b",":self.bad("T09",where,"expected comma or close")
                self.i+=1
        if c and c in b"0123456789":
            a=self.i;self.i+=1
            while self.char() and self.char() in b"0123456789":self.i+=1
            if self.i-a>1 and self.b[a]==48:self.i=a+1;self.bad("T05",p,"leading zero")
            if self.char() and self.char() in b".eE":self.bad("T06",p,"not a natural")
            return int(self.b[a:self.i])
        if self.b.startswith(b"null",self.i):self.i+=4;return None
        self.bad("T06",p,"expected object, array, string, natural or null")
    def read(self):
        v=self.value();self.ws()
        if self.i!=len(self.b):self.bad("T10","","trailing input")
        return v
def at(d,p):
    for k in p.split("/")[1:]:
        d=d[k.replace("~1","/").replace("~0","~")] if isinstance(d,dict) else d[int(k)]
    return d
def route(d,t):
    try:p=d["context"]["descriptors"]["profile"]
    except (KeyError,TypeError):p=None
    k=t["profiles"].get(p) if type(p)==str else None
    if k in ("E2","E3"):return k
    if type(d)==dict:
        if "builtin_pool" in d:return "B8"
        if "reading" in d:return "FUELED"
    return k or "E1"
def form(v,s,p,t,r):
    if isinstance(s,str):
        if s.startswith("@"):
            name=s[1:];return form(v,r.get("forms",{}).get(name,t["schemas"][name]),p,t,r)
        expect={"text":str,"natural":int,"null":type(None)}[s]
        if type(v)!=expect or s=="natural" and v<0:fault("S-kind",p,"expected "+s)
        return
    if "union" in s:
        errors=[]
        for alt in s["union"]:
            try:form(v,alt,p,t,r);return
            except Fault as e:errors.append(e)
        raise max(errors,key=lambda e:len(e.record["path"]))
    if "enum" in s:
        if not any(type(v)==type(x) and v==x for x in s["enum"]):fault("S-enum",p,"expected one of "+str(s["enum"]))
        return
    if "record" in s:
        if type(v)!=dict:fault("S-object",p,"expected object")
        req=s["record"]["required"];opt=s["record"]["optional"]
        for k in v:
            if k not in req and k not in opt:fault("S02",path(p,k),"unknown member")
        for k,sub in req.items():
            if k not in v:fault("S-required",path(p,k),"missing member")
            form(v[k],sub,path(p,k),t,r)
        for k,sub in opt.items():
            if k in v:form(v[k],sub,path(p,k),t,r)
        return
    if "map" in s:
        if type(v)!=dict:fault("S-object",p,"expected object")
        for k,x in v.items():form(x,s["map"],path(p,k),t,r)
        return
    if "list" in s or "tuple" in s:
        if type(v)!=list:fault("S-array",p,"expected array")
        if "list" in s:
            for i,x in enumerate(v):form(x,s["list"],path(p,i),t,r)
        else:
            if len(v)!=len(s["tuple"]):fault("S-arity",p,"expected "+str(len(s["tuple"]))+" parts")
            for i,(x,sub) in enumerate(zip(v,s["tuple"])):form(x,sub,path(p,i),t,r)
        return
    variants=s.get("tagged",r.get(s.get("route-tagged"),{}))
    if type(v)!=list or not v:fault("S-form",p,"expected tagged nonempty array")
    if type(v[0])!=str or v[0] not in variants:fault("S26",path(p,0),"unknown tag")
    if len(v)!=1+len(variants[v[0]]):fault("S27",p,"wrong number of parts")
    for i,(x,sub) in enumerate(zip(v[1:],variants[v[0]]),1):form(x,sub,path(p,i),t,r)
def child(n,table):
    out=[]
    for spec in table["child_slots"][n[0]]:
        if "*1" in spec:out.extend(x[1] for x in n[int(spec[0])])
        elif "*" in spec:out.extend(n[int(spec[0])])
        elif "?" in spec:
            if n[int(spec[0])] is not None:out.append(n[int(spec[0])])
        else:out.append(n[int(spec)])
    return out
def rel(rule,d,t,r,edition,observer,grounds):
    code,op,*args=rule;defs=d["program"]["definitions"];pool=d["pool"];entry=d["program"]["entry"]
    def fail(p,m):fault(code,p,m)
    def defp(k):return path("/program/definitions",k)
    if op=="mode-cross":
        if "rule_mode" in d and "admission_mode" not in d:fail("/rule_mode","requires admission_mode")
        if "statement" in d and "reading" not in d:fail("/statement","belongs to reading")
        if "builtin_pool" in d and "reading" in d:fail("/reading","B8 pool and reading exclusive")
        if "result_maps" in d and "guard_mode" not in d:fail("/result_maps","requires guard_mode")
        if edition=="B8" and "fixture_key" not in d:fail("/fixture_key","required on B8 route")
    elif op=="choice-name":
        decl=d["declarations"];pairs=decl.items() if type(decl)==dict else decl
        for i,(k,v) in enumerate(pairs):
            if any(c in k for c in ".(),⟨⟩"):fail(path("/declarations",k if type(decl)==dict else i),"choice name has printed-form mark")
    elif op=="constant":
        if at(d,args[0])!=args[1]:fail(args[0],"expected "+repr(args[1]))
    elif op=="schedule":
        sc=d["context"]["schedule"]
        if type(sc)==str and sc!="no-external-interruption":fail("/context/schedule","unknown schedule")
        if type(sc)==dict:
            if "schedule-after" not in r["forms"]:fail("/context/schedule","object schedule unavailable here")
            form(sc["after"],r["forms"]["schedule-after"],"/context/schedule/after",t,r)
    elif op=="xor-root-rules":
        for k,f in defs.items():
            if ("root" in f)==("rules" in f):fail(defp(k),"exactly one root or rules")
    elif op=="binary":
        for k,v in pool.items():
            if type(v)==list and v[0]=="natural":
                if v[1]!=len(v[2]) or not re.fullmatch("[01]+",v[2]) or len(v[2])>1 and v[2][-1]!="1":fail(path("/pool",k),"binary width/digits noncanonical")
    elif op=="one-offered":
        if len(d["offered"])!=1:fail("/offered","expected one handle")
    elif op=="entry":
        if entry not in defs:fail("/program/entry","unknown definition")
    elif op=="entry-unary":
        if "root" not in defs[entry] or len(defs[entry]["parameters"])!=1:fail(defp(entry),"entry requires root and one parameter")
    elif op=="names":
        valid=lambda k:bool(k) and "." not in k
        for k,f in defs.items():
            if not valid(k):fail(defp(k),"definition name empty or dotted")
            for i,n in enumerate(f["parameters"]):
                if not valid(n) or n=="entry" or n in f["sites"] or f["parameters"].count(n)!=1:fail(path(defp(k)+"/parameters",i),"invalid or duplicate parameter")
            for n in f["sites"]:
                if not valid(n) or n=="entry":fail(path(defp(k)+"/sites",n),"invalid site name")
    elif op=="pool-refs":
        for k,v in d["admissions"].items():
            if v not in pool:fail(path("/admissions",k),"unknown pool label")
        for i,v in enumerate(d.get("builtin_pool",[])):
            if v not in pool:fail(path("/builtin_pool",i),"unknown reserved label")
    elif op in ("pool-children","pool-graph"):
        edges=lambda v:[] if type(v)==int or v[0]=="natural" else v[1] if v[0]=="tuple" else [v[4]]
        if op=="pool-children":
            for k,v in pool.items():
                if any(n not in pool for n in edges(v)):fail(path("/pool",k),"unknown child label")
        else:
            seen={};intern={}
            def signature(k,active):
                if k in active:fail(path("/pool",k),"cyclic catalogue")
                if k in seen:return seen[k]
                v=pool[k];a=active|{k}
                sig=("n",v) if type(v)==int else ("n",int(v[2][::-1],2)) if v[0]=="natural" else ("t",tuple(signature(n,a) for n in edges(v))) if v[0]=="tuple" else ("c",*v[1:4],signature(v[4],a))
                if sig in intern and intern[sig]!=k:fail(path("/pool",k),"duplicate catalogue content")
                intern[sig]=k;seen[k]=sig;return sig
            for k in pool:signature(k,set())
    elif op=="site-graph" and edition!="B8":
        for k,f in defs.items():
            sites=f["sites"];base=defp(k)+"/sites";roots=[f["root"]] if "root" in f else [x["body"] for x in f["rules"]];seen=set();pending=list(reversed(roots))
            while pending:
                n=pending.pop()
                if n not in sites:fail(path(base,n),"unknown child site")
                if n in seen:fail(path(base,n),"repeated or cyclic site")
                seen.add(n);children=child(sites[n],t)
                if edition=="E3" and sites[n][0]=="prim":children=list(dict.fromkeys(children))
                pending.extend(reversed(children))
            if set(sites)!=seen:fail(base,"unreached written site")
    elif op=="scope" and edition not in ("B8","FUELED") and "guard_mode" not in d:
        def vars_of(p):
            return [p[1]] if p[0]=="var" else [n for q in p[3] for n in vars_of(q)]
        for k,f in defs.items():
            sites=f["sites"];prefix=k+"."
            pending=[(f["root"],[prefix+n for n in f["parameters"]])] if "root" in f else [(row["body"],[prefix+"r"+str(i)+"."+n for p in row["patterns"] for n in vars_of(p)]) for i,row in enumerate(f["rules"])]
            while pending:
                n,scope=pending.pop();x=sites[n];loc=path(defp(k)+"/sites",n)
                if x[0]=="local" and scope.count(x[1])!=1:
                    # Duplicate variables are a separate report ground, not a tool fault solely by multiplicity.
                    if x[1] not in scope:fail(loc+"/1","unbound local "+x[1])
                elif x[0]=="let":pending.extend([(x[2],scope+[prefix+n]),(x[1],scope)])
                elif x[0]=="case_of":
                    if x[4] is not None:pending.append((x[4],scope))
                    pending.extend((row[1],scope+[prefix+n+".b"+str(i)]) for i,row in enumerate(x[3]))
                    pending.append((x[1],scope))
                else:pending.extend((c,scope) for c in dict.fromkeys(child(x,t)))
    elif op=="pattern-shape" and edition=="E3":
        for k,f in defs.items():
            for i,row in enumerate(f.get("rules",[])):
                pending=[(p,path(defp(k)+"/rules/"+str(i)+"/patterns",j)) for j,p in enumerate(row["patterns"])]
                while pending:
                    p,loc=pending.pop()
                    if p[0]=="var":
                        if not p[1] or "." in p[1]:fail(loc+"/1","invalid pattern variable")
                    elif len(p[3])>1:fail(loc+"/3","at most one subpattern")
                    else:pending.extend((q,loc+"/3/"+str(j)) for j,q in enumerate(p[3]))
    elif op in ("literal","call"):
        for k,f in defs.items():
            for n,x in f["sites"].items():
                p=path(defp(k)+"/sites",n)
                if op=="literal" and x[0]=="literal" and x[1] not in pool:fail(p+"/1","literal label absent")
                if op=="call" and x[0]=="call" and (x[1] not in defs or len(x[2])!=len(defs[x[1]]["parameters"]) or not x[2]):fail(p,"call target or arity invalid")
    elif op=="grant-ground":
        if set(d["grant"])!={"W","C"}:grounds.append((code,"/grant","missing-required-grant"))
    elif op=="offered-ground":
        if d["offered"][0] not in d["admissions"]:grounds.append((code,"/offered/0","unadmitted-handle"))
    elif op=="selection-ground" and observer=="linked-exact":
        k,n,v=d["selection"];known=k in defs and (n in defs[k]["sites"] or k==entry and n=="entry")
        if not v:grounds.append((code,"/selection/2","selection-visit-out-of-range"))
        if not known:grounds.append((code,"/selection","unknown-selection"))
        elif n!="entry" and defs[k]["sites"][n][0] in ("let","case_of"):grounds.append((code,"/selection","structural-selection"))
def check(raw,observer="ordinary",t=TABLE):
    try:
        d=Reader(raw,t["lexical"]).read();edition=route(d,t);r=t["routes"][edition]
        overlay=t["guard_overlay"];when=overlay["when"]
        if type(d)==dict and all(d.get(k)==v for k,v in when.items()):
            r=dict(r,nodes=dict(r["nodes"],**{overlay["node"]:overlay["arguments"]}))
        if type(d)==dict:
            for k in r["forbid"]:
                if k in d:fault("S-route",path("",k),"member outside "+edition)
            for k in r["required"]:
                if k not in d:fault("S-route",path("",k),"required for "+edition)
        form(d,"@document","",t,r)
        for p,v in r["values"].items():
            if at(d,p)!=v:fault("S-route",p,"expected "+repr(v))
        grounds=[]
        for row in t["relation_rules"]:rel(row,d,t,r,edition,observer,grounds)
        if len(grounds)>1:return dict(status="TOOL",rule="F13",path="",reason="multiple modeled grounds",grounds=grounds)
        if grounds:return dict(status="PRE",rule=grounds[0][0],path=grounds[0][1],reason=grounds[0][2])
        return dict(status="PASS",rule="unmodeled-rules-open",path="",reason="no listed fault; not admission")
    except Fault as e:return e.record
    except (RecursionError,MemoryError):return dict(status="LIMIT",rule="trial-resource",path="",reason="resource bound")
if __name__=="__main__":
    raw=pathlib.Path(sys.argv[1]).read_bytes();print(json.dumps(check(raw,sys.argv[2] if len(sys.argv)>2 else "ordinary"),ensure_ascii=False))
