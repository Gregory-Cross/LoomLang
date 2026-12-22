"""Proposed normalized-log verifier, not Loom's actual E3 evidence reader."""
import json

MAX_LINES, MAX_DEPTH, MAX_WIDTH, MAX_NODES, MAX_WORK = 10000, 120, 4096, 1000, 100000


class Outside(Exception):
    pass


class Capped(Exception):
    pass


class Cut(Exception):
    def __init__(self, locus):
        self.locus = locus


class Refusal(Exception):
    def __init__(self, index, detail):
        self.index, self.detail = index, detail


def serial(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def bits(n):
    return max(1, n.bit_length())


def natural(x):
    if type(x) is not int or x < 0:
        raise Outside("not a supported natural")
    if bits(x) > MAX_WIDTH:
        raise Capped("natural width")
    return x


def req(condition, message):
    if not condition:
        raise Outside(message)


class Verifier:
    def __init__(self, start, lines, observer):
        self.st, self.lines, self.observer = start, lines, observer
        self.i, self.prefix, self.activation, self.fresh = 0, 0, 1, 1
        self.visits, self.assigned, self.sample = {}, set(), None
        self.names, self.keys, self.catalogue = {}, {}, {}
        self.validate()
        self.install_pool()

    def validate(self):
        st = self.st
        if len(self.lines) > MAX_LINES:
            raise Capped("record line count")
        req(self.observer in ("ordinary", "linked-exact"), "observer")
        ctx = st["context"]
        req(ctx["descriptors"]["profile"] in ("a3a-pair", "a3b-pair"),
            "scope profile")
        req(ctx["scope"] == "serial-root" and ctx["export"] == "b" and
            ctx["schedule"] == "no-external-interruption", "scope or schedule")
        req(not any(k in st for k in ("admission_mode", "reading", "rule_mode",
                                     "guard_mode", "fixture_key")), "outside profile")
        req(set(st["grant"]) == {"W", "C"}, "grant incomplete")
        self.k = [natural(st["grant"]["W"]), natural(st["grant"]["C"])]
        if self.k[0] > MAX_WORK:
            raise Capped("work")
        req(len(st["offered"]) == 1 and st["offered"][0] in st["admissions"],
            "handle absent")
        self.offer = st["admissions"][st["offered"][0]]
        self.ds = st["program"]["definitions"]
        self.entry = st["program"]["entry"]
        self.choices = {"option": 2, "order": 3, "truth": 2}
        for name, count in st["declarations"]:
            req(name not in self.choices, "declaration not unique")
            self.choices[name] = natural(count)
        req(self.entry in self.ds and len(self.ds[self.entry]["parameters"]) == 1,
            "entry not unary")
        req(all("root" in d and "rules" not in d for d in self.ds.values()),
            "ruled definition")
        if sum(len(d["sites"]) for d in self.ds.values()) > MAX_NODES:
            raise Capped("program size")
        self.literal_roots, graph = [], {}
        for d, desc in self.ds.items():
            graph[d] = set()
            sites = desc["sites"]
            params = desc["parameters"]
            req(params and len(set(params)) == len(params) and
                all(p and p != "entry" for p in params), "parameter scope")
            seen = set()
            def walk(o, scope, depth):
                if depth > MAX_DEPTH: raise Capped("syntax depth")
                req(o in sites and o != "entry" and o not in seen, "tree")
                seen.add(o)
                row = sites[o]
                op = row[0]
                if op == "local":
                    req(len(row) == 2 and row[1] in scope, "local binder")
                    return
                if op == "literal":
                    req(len(row) == 2, "literal shape")
                    self.literal_roots.append(row[1])
                    return
                if op == "let":
                    req(len(row) == 3 and d+"."+o not in scope, "let")
                    walk(row[1], scope, depth+1)
                    walk(row[2], scope|{d+"."+o}, depth+1)
                    return
                if op == "call":
                    req(len(row) == 3 and row[1] in self.ds and
                        row[2] and len(row[2]) == len(self.ds[row[1]]["parameters"]),
                        "call arity")
                    graph[d].add(row[1])
                    children = row[2]
                elif op == "tuple":
                    req(len(row) == 2, "tuple shape")
                    children = row[1]
                elif op == "case":
                    req(len(row) == 4 and row[1] in self.choices and
                        natural(row[2]) < self.choices[row[1]], "case shape")
                    children = [row[3]]
                elif op == "prim":
                    req(len(row) == 3 and row[1] in ("add", "sub", "compare") and
                        len(row[2]) == 2, "primitive shape")
                    children = list(dict.fromkeys(row[2]))
                elif op in ("get", "length"):
                    req(len(row) == (3 if op == "get" else 2), "primitive arity")
                    children = row[1:]
                else:
                    raise Outside("form "+str(op))
                for ch in children: walk(ch, scope, depth+1)
            walk(desc["root"], {d+"."+p for p in params}, 0)
            req(seen == set(sites), "disconnected site")
        def acyclic(d, path):
            if len(path) > MAX_DEPTH: raise Capped("call depth")
            req(d not in path, "recursive call")
            for x in graph[d]: acyclic(x, path|{d})
        # Memoize completed DAG suffixes without unfolding shared callees.
        done = set()
        def dfs(d, path):
            req(d not in path, "recursive call")
            if d in done: return
            if len(path) > MAX_DEPTH: raise Capped("call depth")
            for x in graph[d]: dfs(x, path|{d})
            done.add(d)
        for d in graph: dfs(d, set())
        sel = st["selection"]
        req(len(sel) == 3 and sel[0] in self.ds and natural(sel[2]) > 0 and
            ((sel[0] == self.entry and sel[1] == "entry") or
             (sel[1] in self.ds[sel[0]]["sites"] and
              self.ds[sel[0]]["sites"][sel[1]][0] != "let")), "selection")

    def install_pool(self):
        pool = self.st["pool"]
        if len(pool) > MAX_NODES: raise Capped("pool size")
        content = {}
        def decode(label, path):
            req(label in pool and label not in path, "pool ref or cycle")
            if label in content: return content[label]
            if len(path)>MAX_DEPTH: raise Capped("pool depth")
            v = pool[label]
            if type(v) is int:
                key = ("nat", natural(v))
            elif v[0] == "natural":
                w, digits = natural(v[1]), v[2]
                req(1 <= w <= MAX_WIDTH and len(digits) == w and
                    set(digits) <= {"0","1"} and (w == 1 or digits[-1] == "1"), "bits")
                key = ("nat", int(digits[::-1], 2))
            elif v[0] == "tuple":
                # Canonical local IDs represent decoded content, not path expansion.
                key = ("tuple", tuple(decode(x,path|{label}) for x in v[1]))
            elif v[0] == "case":
                req(len(v) == 5 and v[1] in self.choices and
                    natural(v[2]) == self.choices[v[1]] and natural(v[3]) < v[2],
                    "case catalogue")
                key = ("case", v[1], v[3], decode(v[4], path|{label}))
            else: raise Outside("pool form")
            req(key not in content.values(), "duplicate content")
            content[label] = key
            return key
        for label in pool: decode(label, set())
        # Rooted closure plus all naturals. Use exact names, never content hash.
        def seed(label):
            if label in self.catalogue: return self.catalogue[label]
            val = pool[label]
            tag = content[label][0]
            if tag == "nat":
                key = content[label]
            elif tag == "tuple":
                key = ("tuple", tuple(seed(x) for x in val[1]))
            else:
                key = ("case", val[1], val[3], seed(val[4]))
            name = ("canonical","natural-zero") if key == ("nat",0) else ("pool",label)
            self.names[name] = key
            self.keys[key] = name
            self.catalogue[label] = name
            return name
        for label in pool:
            if content[label][0] == "nat": seed(label)
        for label in [self.offer, *self.literal_roots, *self.st["builtin_pool"]]:
            seed(label)
        empty = ("tuple", ())
        self.empty = self.keys.get(empty, ("builtin","empty-tuple"))
        self.names[self.empty] = empty; self.keys[empty] = self.empty
        none = ("case", "option", 0, self.empty)
        self.none = self.keys.get(none, ("builtin","none"))
        self.names[self.none] = none; self.keys[none] = self.none

    def expect(self, fields):
        # Strict JSON equality, not Python's bool/int equality. Check keys too.
        if self.i >= len(self.lines): raise Refusal(self.i+1, "missing line")
        line = self.lines[self.i]
        self.i += 1
        if type(line) is not dict: raise Refusal(self.i,"object")
        for field in fields:
            if field not in line or serial(line[field]) != serial(fields[field]):
                raise Refusal(self.i, field)
        if set(line) != set(fields): raise Refusal(self.i,"extra field")
        return line

    def width(self, name):
        k = self.names[name]
        return bits(k[1]) if k[0] == "nat" else 1

    def expand(self, name, depth=0, counter=None):
        if counter is None: counter = [0]
        counter[0] += 1
        if counter[0] > MAX_LINES or depth > MAX_DEPTH:
            raise Capped("expanded projection")
        k = self.names[name]
        if k[0] == "nat": return k[1]
        if k[0] == "tuple": return ["tuple", [self.expand(n,depth+1,counter) for n in k[1]]]
        return ["case", k[1], k[2], self.expand(k[3],depth+1,counter)]

    def event(self, d, o, a, kind, operands, source, price, result=None,
              key=None, arith=None):
        self.visits[d,o] = self.visits.get((d,o),0)+1
        v = self.visits[d,o]
        pre=self.k[:]
        w,c=price
        interval=deficit_max=None
        if arith and w>pre[0]:
            lo,hi=arith["interval"]
            interval=[lo,hi]
            c=lo if lo==hi else None
            low=max(0,lo-pre[1])
            deficit_max=max(0,hi-pre[1])
            deficits=[w-pre[0],low]
            phase="WorkCheck"
        else:
            if arith:
                # Work funded: read proposed result's relation, exactly determine width.
                x,y=arith["xy"]
                z=x+y if kind=="add" else max(x-y,0)
                natural(z)
                c=bits(z)
                key=("nat",z)
            deficits=[max(0,w-pre[0]),max(0,c-pre[1])]
            phase=("WorkCheck" if arith and deficits[0] else
                   "ConstructionCheck" if arith and deficits[1] else
                   "WorkCheck" if deficits[0] and c==0 else
                   "PairCheck" if any(deficits) else "Commit")
        if arith is None and c==0 and any(deficits):
            phase="WorkCheck"
        row=dict(kind=kind,definition=d,site=o,visit=v,activation=a,
                 operands=[dict(name=n,origin=s) for n,s in operands],source=source,
                 pre=pre,request=[w,c],phase=phase,deficits=deficits,
                 width_interval=interval,debit=[0,0],post=pre,prefix=self.prefix,
                 name=None,interned=None,deficit_max=deficit_max)
        if phase!="Commit":
            self.expect(row)
            raise Cut(dict(definition=d,site=o,visit=v,axis="work" if deficits[0] else "construction"))
        name=result
        hit=None
        if key is not None:
            hit=key in self.keys
            name=self.keys[key] if hit else ("formed", self.fresh)
        post=[pre[0]-w,pre[1]-c]
        row.update(debit=[w,c],post=post,prefix=self.prefix+1,name=name,interned=hit)
        self.expect(row)
        self.k=post; self.prefix+=1
        if key is not None and not hit:
            self.names[name]=key; self.keys[key]=name; self.fresh+=1
        if self.st["selection"]==[d,o,v]:
            self.sample=([w,c], post[:])
        return name,self.prefix

    def body(self, d, o, a, env, depth=0):
        if depth>MAX_DEPTH: raise Capped("evaluation depth")
        row=self.ds[d]["sites"][o]; op=row[0]
        if op=="literal":
            return self.event(d,o,a,op,[],row[1],(1,0),self.catalogue[row[1]])
        if op=="local":
            return self.event(d,o,a,op,[],row[1],(1,0),env[row[1]][0])
        if op=="let":
            name,origin=self.body(d,row[1],a,env,depth+1)
            binder=d+"."+o
            self.expect(dict(kind="let-extension",definition=d,site=o,activation=a,
                             binder=binder,name=name,origin=origin,prefix=self.prefix))
            return self.body(d,row[2],a,{**env,binder:(name,origin)},depth+1)
        if op=="call":
            target, children=row[1:]; params=self.ds[target]["parameters"]
            args=[self.body(d,ch,a,env,depth+1) for ch in children]
            origins=[origin for name,origin in args]
            if (len(set(origins))!=len(origins) or set(origins)&self.assigned or
                any(not 0<x<=self.prefix for x in origins)):
                raise Refusal(self.i+1,"call origin assignment")
            self.assigned.update(origins)
            new_env={target+"."+p:v for p,v in zip(params,args)}
            _, origin=self.event(d,o,a,op,args,{"target":target,"binders":list(new_env)},(1,0))
            self.activation+=1
            name,_=self.body(target,self.ds[target]["root"],self.activation,new_env,depth+1)
            return name,origin
        if op=="tuple":
            args=[self.body(d,ch,a,env,depth+1) for ch in row[1]]
            names=tuple(n for n,_ in args); j=len(names)
            return self.event(d,o,a,op,args,None,(sum(map(self.width,names))+j+1,j+1),
                              key=("tuple",names))
        if op=="case":
            arg=self.body(d,row[3],a,env,depth+1)
            return self.event(d,o,a,op,[arg],[row[1],row[2]],(self.width(arg[0])+2,2),
                              key=("case",row[1],row[2],arg[0]))
        if op=="length":
            arg=self.body(d,row[1],a,env,depth+1); k=self.names[arg[0]]
            if k[0]=="tuple":
                j=len(k[1]); c=bits(j)
                return self.event(d,o,a,op,[arg],None,(c+1,c),key=("nat",j))
            return self.event(d,o,a,op,[arg],None,(self.width(arg[0])+1,0),self.none)
        kind=row[1] if op=="prim" else op
        children=row[2] if op=="prim" else row[1:]
        args=[self.body(d,ch,a,env,depth+1) for ch in children]
        left,right=[self.names[n] for n,_ in args]
        u,v=[self.width(n) for n,_ in args]
        if kind=="get":
            out=self.none
            if left[0]=="tuple" and right[0]=="nat" and right[1]<len(left[1]):
                out=left[1][right[1]]
            return self.event(d,o,a,kind,args,None,(u+v+1,0),out)
        if left[0]!="nat" or right[0]!="nat":
            return self.event(d,o,a,kind,args,None,(u+v+1,0),self.none)
        x,y=left[1],right[1]; m=max(u,v); p=bits(2*(u+v+2))
        if kind=="compare":
            order=0 if x<y else 1 if x==y else 2
            price=(u+v+4+4*p+(2*m if u==v else 0),2)
            return self.event(d,o,a,kind,args,None,price,key=("case","order",order,self.empty))
        if kind=="add":
            w=u+v+3*(m+1)+4*p
            interval=(u+1,u+1) if u==v>=2 else (m,m+1)
        else:
            w=u+v+u+4*p+2*(m+1)
            interval=((1,1) if u<v else (1,max(1,u-1)) if u==v else
                      (1,u) if u==v+1 else (u-1,u))
        return self.event(d,o,a,kind,args,None,(w,None),arith={"xy":(x,y),"interval":interval})

    def run(self):
        try:
            param=self.entry+"."+self.ds[self.entry]["parameters"][0]
            name=self.catalogue[self.offer]
            _, origin=self.event(self.entry,"entry",1,"entry",[],{"binder":param,"input":name},(1,0))
            name,_=self.body(self.entry,self.ds[self.entry]["root"],1,{param:(name,origin)})
            result=dict(name=name,content=self.expand(name))
            stop=None
        except Cut as exc:
            result=None; stop=exc.locus
        sample=self.sample or ([0,0],self.k)
        self.expect(dict(kind="projection",observer=self.observer,result=result,stop=stop,
                         public_actions=[],later_readable_state={},prefix=self.prefix,
                         selected_debit=sample[0] if self.observer=="linked-exact" else None,
                         available=sample[1] if self.observer=="linked-exact" else None))
        if self.i!=len(self.lines): raise Refusal(self.i+1,"extra line")


def verify(start, lines, observer="linked-exact"):
    try:
        Verifier(start,lines,observer).run()
        return ("YES",None,None)
    except Refusal as e: return ("NO",e.index,e.detail)
    except Outside as e: return ("OUTSIDE",None,str(e))
    except (Capped,RecursionError,MemoryError) as e: return ("CAPPED",None,str(e))
    except (KeyError,TypeError,ValueError,IndexError) as e: return ("NOT ESTABLISHED",None,type(e).__name__)
