"""Independent desk-model text -> demonstrative E3-shaped JSON. Not a Loom reader."""
import json
import re
from dataclasses import dataclass

NAME = re.compile(r"[A-Za-z_][A-Za-z_0-9]*\Z")
NAT = re.compile(r"(?:0|[1-9][0-9]*)\Z")
TOKEN = re.compile(r"\s+|=>|[A-Za-z_][A-Za-z_0-9]*|[0-9]+|[.,;(){}=]|[^\s]")
PRIM = {"add":2,"sub":2,"compare":2,"length":1,"get":2}
RESERVED = set(PRIM)|{"tuple","entry","rules","input","literal","has","cases","let","case","of","else"}
BUILTINS = {"option":2,"order":3,"truth":2}
@dataclass(frozen=True)
class Tok:
    s: str
    line: int
    col: int
class Refusal(ValueError):
    def __init__(self,t,expected):
        self.t,self.expected=t,expected
        super().__init__(f"{t.line}:{t.col}: expected {expected}; found {t.s!r}")
def tokens(text):
    ans=[]
    for m in TOKEN.finditer(text):
        if not m.group().isspace():
            ans.append(Tok(m.group(),text.count("\n",0,m.start())+1,m.start()-text.rfind("\n",0,m.start())))
    ans.append(Tok("<eof>",text.count("\n")+1,len(text)-text.rfind("\n")))
    return ans

class Parser:
    def __init__(self,text):
        self.ts=tokens(text);self.i=0
        self.choices=dict(BUILTINS)
    def peek(self): return self.ts[self.i]
    def take(self):
        t=self.peek()
        if t.s=="<eof>": raise Refusal(t,"another token")
        self.i+=1
        return t
    def want(self,s):
        t=self.peek()
        if t.s!=s: raise Refusal(t,repr(s))
        return self.take()
    def name(self,special=False):
        t=self.peek()
        if not NAME.fullmatch(t.s) or (t.s in RESERVED and not (special and (t.s in PRIM or t.s=="tuple"))):
            raise Refusal(t,"unreserved name")
        return self.take()
    def nat(self):
        t=self.peek()
        if not NAT.fullmatch(t.s): raise Refusal(t,"canonical natural")
        self.take();return int(t.s)
    def seq(self,fn,allow_empty=True):
        self.want("("); out=[]
        if self.peek().s==")" and not allow_empty: raise Refusal(self.peek(),"at least one item")
        if self.peek().s!=")":
            out.append(fn())
            while self.peek().s==",":
                self.take();out.append(fn())
        self.want(")")
        return out
    def tag(self,n):
        self.want("."); t=self.peek(); j=self.nat()
        if n.s not in self.choices: raise Refusal(n,"declared choice")
        if j>=self.choices[n.s]: raise Refusal(t,f"case number below {self.choices[n.s]}")
        return j
    def val(self):
        t=self.peek()
        if NAT.fullmatch(t.s): return ("nat",self.nat())
        if t.s=="tuple":
            self.take();return ("tuple",tuple(self.seq(self.val)))
        n=self.name();j=self.tag(n);self.want("(");p=self.val();self.want(")")
        return ("case",n.s,self.choices[n.s],j,p)
    def pat(self):
        n=self.name()
        if self.peek().s!=".":return ("var",n)
        j=self.tag(n);self.want("("); children=[]
        if self.peek().s!=")":children.append(self.pat())
        self.want(")");return ("con",n,j,children)
    def expr(self):
        t=self.peek()
        if NAT.fullmatch(t.s):return ("literal",t,("nat",self.nat()))
        if t.s=="literal":
            self.take();return ("literal",t,self.val())
        if t.s=="let":
            self.take();n=self.name();self.want("=");v=self.expr();self.want(";");b=self.expr()
            return ("let",t,n,v,b)
        if t.s=="case":
            self.take();subject=self.expr();self.want("of");choice=self.name()
            if choice.s not in self.choices:raise Refusal(choice,"declared choice")
            self.want("{");arms=[];seen=set()
            while self.peek().s not in ("else","}"):
                a=self.name()
                if a.s!=choice.s:raise Refusal(a,choice.s)
                jtok=self.ts[self.i+1] if self.peek().s=="." else self.peek()
                j=self.tag(a)
                if j in seen:raise Refusal(jtok,"case number not already listed")
                seen.add(j);self.want("(");n=self.name();self.want(")");self.want("=>")
                b=self.expr();self.want(";");arms.append((j,n,b))
            otherwise=None
            if self.peek().s=="else":
                self.take();self.want("=>");otherwise=self.expr();self.want(";")
            if otherwise is None and len(arms)!=self.choices[choice.s]:raise Refusal(self.peek(),"else or complete case coverage")
            self.want("}");return ("case_of",t,subject,choice.s,arms,otherwise)
        n=self.name(special=True)
        if self.peek().s==".":
            j=self.tag(n); self.want("(");p=self.expr();self.want(")")
            return ("case",n,n.s,j,p)
        if self.peek().s=="(":
            args=self.seq(self.expr)
            if n.s=="tuple":return ("tuple",n,args)
            if n.s in PRIM:
                if len(args)!=PRIM[n.s]:raise Refusal(n,f"{PRIM[n.s]} operand(s) for {n.s}")
                return ("prim",n,n.s,args)
            return ("call",n,n.s,args)
        if n.s in RESERVED:raise Refusal(n,"primitive followed by parentheses")
        return ("local",n,n.s)
    def distinct(self,ns):
        seen=set()
        for n in ns:
            if n.s in seen:raise Refusal(n,"fresh distinct name")
            seen.add(n.s)
    def program(self):
        decl=[]
        while self.peek().s!="input":
            n=self.name();self.want("has");k=self.nat();self.want("cases");self.want(";")
            if n.s in self.choices:raise Refusal(n,"fresh declared choice")
            self.choices[n.s]=k;decl.append([n.s,k])
        self.want("input");inputv=self.val();self.want(";");self.want("entry");en=self.name();self.want(";")
        defs=[]
        while self.peek().s!="<eof>":
            ruled=self.peek().s=="rules"
            if ruled:self.take()
            n=self.name();params=self.seq(self.name,False);self.distinct(params)
            for param in params:
                if re.fullmatch(r"s[0-9]+",param.s):raise Refusal(param,"parameter outside generated site namespace")
            if ruled:
                self.want("{");rs=[]
                while self.peek().s!="}":
                    pats=self.seq(self.pat,False)
                    if len(pats)!=len(params):raise Refusal(self.peek(),f"{len(params)} head pattern(s)")
                    self.want("=");b=self.expr();self.want(";");rs.append((pats,b))
                if not rs:raise Refusal(self.peek(),"at least one rule")
                self.want("}");defs.append((n,params,True,rs))
            else:
                self.want("=");b=self.expr();self.want(";");defs.append((n,params,False,b))
        self.distinct([d[0] for d in defs]);table={d[0].s:d for d in defs}
        if en.s not in table:raise Refusal(en,"defined entry")
        if table[en.s][2] or len(table[en.s][1])!=1:raise Refusal(en,"plain unary entry")
        return decl,inputv,en.s,defs,table

def encode(doc):
    return (json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8")
def compile_text(text):
    decl,inputv,entry,defs,table=Parser(text).program()
    pool={}; labels={}
    def intern(v):
        if v in labels:return labels[v]
        kind=v[0]
        if kind=="nat": stored=v[1]
        elif kind=="tuple":stored=["tuple",[intern(w) for w in v[1]]]
        else:stored=["case",v[1],v[2],v[3],intern(v[4])]
        label=f"p{len(pool)}";pool[label]=stored;labels[v]=label;return label
    inp=intern(inputv);definitions={}
    for dn,ps,ruled,body in defs:
        d=dn.s;sites={}
        def lower(e,env):
            k,t,*v=e
            sid=f"s{len(sites)}";sites[sid]=None
            if k=="literal":node=["literal",intern(v[0])]
            elif k=="local":
                if v[0] not in env:raise Refusal(t,"lexically bound local")
                node=["local",env[v[0]]]
            elif k=="let":
                n,init,b=v
                node=["let",lower(init,env),lower(b,{**env,n.s:f"{d}.{sid}"})]
            elif k=="case_of":
                subject,choice,arms,otherwise=v
                s=lower(subject,env);a=[]
                for i,(j,n,b) in enumerate(arms):
                    a.append([j,lower(b,{**env,n.s:f"{d}.{sid}.b{i}"})])
                node=[k,s,choice,a,None if otherwise is None else lower(otherwise,env)]
            elif k=="tuple":node=[k,[lower(a,env) for a in v[0]]]
            elif k=="case":node=[k,v[0],v[1],lower(v[2],env)]
            elif k=="call":
                f,args=v
                if f not in table:raise Refusal(t,"defined function")
                if len(args)!=len(table[f][1]):raise Refusal(t,f"{len(table[f][1])} argument(s) for {f}")
                node=[k,f,[lower(a,env) for a in args]]
            elif k=="prim":
                op,args=v
                for a in args:
                    q=a
                    while q[0]=="let":q=q[4]
                    if q[0]=="case_of":raise Refusal(q[1],"named analysis result before primitive")
                a=[lower(x,env) for x in args]
                node=["prim",op,a] if op in ("add","sub","compare") else [op,*a]
            else:raise AssertionError(k)
            sites[sid]=node;return sid
        definition={"parameters":[p.s for p in ps],"sites":sites}
        if ruled:
            rules=[]
            for i,(pats,b) in enumerate(body):
                env={}
                def pattern(p):
                    if p[0]=="var":
                        n=p[1]
                        if n.s in env:raise Refusal(n,"head variable not already used")
                        env[n.s]=f"{d}.r{i}.{n.s}";return ["var",n.s]
                    return ["con",p[1].s,p[2],[pattern(c) for c in p[3]]]
                pp=[pattern(p) for p in pats]
                rules.append({"patterns":pp,"body":lower(b,env)})
            definition["rules"]=rules
        else:definition["root"]=lower(body,{n.s:f"{d}.{n.s}" for n in ps})
        definitions[d]=definition
    doc={"batch":"dot0229","start":"trial","context":{"admission":"trial-unbound","admission_map":"trial-unbound","build":"trial-unbound","descriptors":{"canonical":"trial-unbound","hash":"e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e","profile":"a3b-pair"},"export":"b","program":"trial-unbound","schedule":"no-external-interruption","scope":"serial-root"},"pool":pool,"admissions":{"H0":inp},"offered":["H0"],"grant":{"W":10000,"C":10000},"declarations":decl,"program":{"entry":entry,"definitions":definitions},"selection":[entry,"entry",1],"builtin_pool":[]}
    return encode(doc)
