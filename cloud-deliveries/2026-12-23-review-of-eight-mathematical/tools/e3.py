"""Reviewer's own evaluator for edition 3, written from EDITION.md E3-b..d (no author code).
Values: int; Python tuple = Loom tuple; Case(choice,tag,payload).
  P = Prog(definitions, entry);  P.run(value, W, C) -> (kind, value, work, construction, events)
     kind: 'result' | 'stop-work' | 'stop-construction' | 'failure' ; W/C None = no limit
  start(program, declarations, value, W, C) -> start document (dict) ; decode(pool, ref)
  native(doc) -> same 5-tuple from the reference evaluator (value as rendered text), or ('refused', msg,...)
  show(v) -> text as the reference renders it.   Admission faults are NOT detected by Prog; use native().
"""
import json, os, subprocess, sys, threading
sys.setrecursionlimit(10**6)
class Case:
    __slots__=('c','t','v')
    def __init__(s,c,t,v): s.c=c; s.t=t; s.v=v
    def __eq__(s,o): return isinstance(o,Case) and (s.c,s.t)==(o.c,o.t) and s.v==o.v
    def __hash__(s): return hash((s.c,s.t,s.v))
    def __repr__(s): return f"{s.c}.{s.t}({s.v!r})"
NONE=Case('option',0,())
class Stop(Exception): pass
class Fail(Exception): pass
bits=lambda n:n.bit_length() or 1
h=lambda v:(v.bit_length() or 1) if type(v) is int else 1
def show(v):
    if type(v) is int: return str(v)
    if type(v) is tuple: return '⟨'+','.join(map(show,v))+'⟩'
    return f"{v.c}.{v.t}({show(v.v)})"
class Prog:
    def __init__(self, defs, entry, trace=False):
        self.src=[]; self.defs=defs; self.entry=entry; self.fn={d:f"f{i}" for i,d in enumerate(defs)}
        self.n=0; self.trace=trace
        env=dict(self.runtime()); 
        for d in defs: self.define(d)
        code='\n'.join(self.src); self.code=code
        exec(compile(code,'<loom>','exec'),env); self.go=env[self.fn[entry]]
    def runtime(self):
        m=self.m=[0,0,0,None,None]; self.sites={}
        def pay(w,c):
            if m[3] is not None and m[0]+w>m[3]: raise Stop('stop-work')
            if m[4] is not None and m[1]+c>m[4]: raise Stop('stop-construction')
            m[0]+=w; m[1]+=c; m[2]+=1
        def rd(v): pay(1,0); return v
        def prim(op,x,y):
            a=h(x); b=h(y)
            if type(x) is not int or type(y) is not int: pay(a+b+1,0); return NONE
            k=max(a,b); p=4*bits(2*(a+b+2))
            if op=='add': r=x+y; pay(a+b+3*(k+1)+p, bits(r)); return r
            if op=='sub': r=max(x-y,0); pay(2*a+b+2*(k+1)+p, bits(r)); return r
            if op=='compare':
                pay(a+b+4+p+(2*k if a==b else 0),2); return Case('order',0 if x<y else 1 if x==y else 2,())
            raise ValueError(op)
        def tup(*v): pay(sum(map(h,v))+len(v)+1,len(v)+1); return v
        def mk(c,t,v): pay(h(v)+2,2); return Case(c,t,v)
        def length(t):
            if type(t) is not tuple: pay(h(t)+1,0); return NONE
            b=bits(len(t)); pay(1+b,b); return len(t)
        def get(t,i):
            if type(t) is tuple and type(i) is int and i<len(t): pay(2+bits(i),0); return t[i]
            pay(h(t)+h(i)+1,0); return NONE
        def fail(d,*a): raise Fail(d,a)
        def is_(v,c): return type(v) is Case and v.c==c
        return dict(pay=pay,rd=rd,prim=prim,tup=tup,mk=mk,length=length,get=get,fail=fail,is_=is_,NONE=NONE,LIT=self.lit(),Case=Case,**{})
    def lit(self): self.L={}; return self.L
    def t(self): self.n+=1; return f"t{self.n}"
    def define(self,d):
        D=self.defs[d]; ps=[f"p{i}" for i in range(len(D['parameters']))]
        o=self.src; o.append(f"def {self.fn[d]}({','.join(ps)}):"); o.append("  while True:")
        S=D['sites']
        if 'rules' in D and D.get('rules') is not None:
            for r,R in enumerate(D['rules']):
                env={}; conds=[]
                def pat(p,e):
                    if p[0]=='var': env[f"{d}.r{r}.{p[1]}"]=e; return
                    conds.append(f"is_({e},{p[1]!r}) and {e}.t=={p[2]}")
                    if p[3]: pat(p[3][0],e+'.v')
                    else: conds.append(f"{e}.v==()")
                for i,p in enumerate(R['patterns']): pat(p,ps[i])
                o.append(f"    if {' and '.join(conds) or 'True'}:")
                binds=dict()
                for k,e in env.items(): v=self.t(); o.append(f"      {v}={e}"); binds[k]=v
                self.tail(d,S,R['body'],binds,3,ps)
            o.append(f"    fail({d!r},{','.join(ps)})")
        else:
            self.tail(d,S,D['root'],{f"{d}.{p}":ps[i] for i,p in enumerate(D['parameters'])},2,ps)
    def emit(self,ind,s): self.src.append('  '*ind+s)
    def tail(self,d,S,s,env,ind,ps):
        e=S[s]
        if e[0]=='let':
            v=self.ex(d,S,e[1],env,ind); self.tail(d,S,e[2],{**env,f"{d}.{s}":v},ind,ps)
        elif e[0]=='case_of':
            v=self.ex(d,S,e[1],env,ind); self.emit(ind,f"if not is_({v},{e[2]!r}): return NONE")
            for i,(tag,body) in enumerate(e[3]):
                self.emit(ind,f"if {v}.t=={tag}:"); w=self.t(); self.emit(ind+1,f"{w}={v}.v")
                self.tail(d,S,body,{**env,f"{d}.{s}.b{i}":w},ind+1,ps)
            if e[4] is not None: self.tail(d,S,e[4],env,ind,ps)
            else: self.emit(ind,"raise AssertionError('uncovered')")
        elif e[0]=='call' and e[1]==d:
            a=[self.ex(d,S,x,env,ind) for x in e[2]]; self.emit(ind,"pay(1,0)")
            self.emit(ind,f"{','.join(ps)},={','.join(a)},"); self.emit(ind,"continue")
        else: self.emit(ind,"return "+self.ex(d,S,s,env,ind))
    def ex(self,d,S,s,env,ind):
        e=S[s]; k=e[0]; r=self.t()
        if k=='local': self.emit(ind,f"{r}=rd({env[e[1]]})")
        elif k=='literal': self.emit(ind,f"{r}=rd(LIT[{e[1]!r}])")
        elif k=='let':
            v=self.ex(d,S,e[1],env,ind); return self.ex(d,S,e[2],{**env,f"{d}.{s}":v},ind)
        elif k=='call':
            a=[self.ex(d,S,x,env,ind) for x in e[2]]; self.emit(ind,"pay(1,0)"); self.emit(ind,f"{r}={self.fn[e[1]]}({','.join(a)})")
        elif k=='tuple': a=[self.ex(d,S,x,env,ind) for x in e[1]]; self.emit(ind,f"{r}=tup({','.join(a)})")
        elif k=='length': a=self.ex(d,S,e[1],env,ind); self.emit(ind,f"{r}=length({a})")
        elif k=='get': a=self.ex(d,S,e[1],env,ind); b=self.ex(d,S,e[2],env,ind); self.emit(ind,f"{r}=get({a},{b})")
        elif k=='case': a=self.ex(d,S,e[3],env,ind); self.emit(ind,f"{r}=mk({e[1]!r},{e[2]},{a})")
        elif k=='prim': a=self.ex(d,S,e[2][0],env,ind); b=self.ex(d,S,e[2][1],env,ind); self.emit(ind,f"{r}=prim({e[1]!r},{a},{b})")
        elif k=='case_of':
            v=self.ex(d,S,e[1],env,ind); self.emit(ind,f"if not is_({v},{e[2]!r}): {r}=NONE"); 
            for i,(tag,body) in enumerate(e[3]):
                self.emit(ind,f"elif {v}.t=={tag}:"); w=self.t(); self.emit(ind+1,f"{w}={v}.v")
                x=self.ex(d,S,body,{**env,f"{d}.{s}.b{i}":w},ind+1); self.emit(ind+1,f"{r}={x}")
            self.emit(ind,"else:")
            if e[4] is not None: x=self.ex(d,S,e[4],env,ind+1); self.emit(ind+1,f"{r}={x}")
            else: self.emit(ind+1,"raise AssertionError('uncovered')")
        else: raise ValueError(k)
        return r
    def run(self,v,W=None,C=None):
        m=self.m; m[:]=[0,0,0,W,C]
        try:
            if W is not None and W<1: raise Stop('stop-work')
            m[0]=1; m[2]=1
            r=self.go(v); return ('result',r,m[0],m[1],m[2])
        except Stop as x: return (x.args[0],None,m[0],m[1],m[2])
        except Fail as x: return ('failure',x.args,m[0],m[1],m[2])
def decode(pool,ref,memo=None):
    memo={} if memo is None else memo
    if ref in memo: return memo[ref]
    x=pool[ref]
    if type(x) is int: r=x
    elif x[0]=='tuple': r=tuple(decode(pool,y,memo) for y in x[1])
    else: r=Case(x[1],x[3],decode(pool,x[4],memo))
    memo[ref]=r; return r
def from_doc(doc):
    p=doc['program']; P=Prog(p['definitions'],p['entry']); memo={}
    for k in doc['pool']: P.L[k]=decode(doc['pool'],k,memo)
    inp=memo[doc['admissions'][doc['offered'][0]]]; g=doc['grant']
    return P,inp,g.get('W'),g.get('C')
def start(program,pool,declarations,value,W,C,name='s'):
    """pool = the program's own literal pool (raw document entries); value is encoded into it."""
    pool=dict(pool); memo={}; back={}
    for k in pool: back[decode(pool,k,memo)]=k
    cnt={c:n for c,n in declarations}; cnt.update(option=2,order=3,truth=2)
    def enc(v):
        if v in back: return back[v]
        if type(v) is int: x=v
        elif type(v) is tuple: x=['tuple',[enc(y) for y in v]]
        else: x=['case',v.c,cnt[v.c],v.t,enc(v.v)]
        k=f"zz{len(back)}"; pool[k]=x; back[v]=k; return k
    r=enc(value); enc(()); enc(NONE)
    return {"batch":"rev","start":name,"context":{"admission":"A0","admission_map":"M0","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"P0","schedule":"no-external-interruption","scope":"serial-root"},
      "pool":pool,"admissions":{"input":r},"offered":["input"],"grant":{"W":W,"C":C},"declarations":declarations,"program":program,"selection":[program['entry'],"none",1],"builtin_pool":[]}
EVAL=os.environ.get('LOOM_EVAL') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','loom-linux','evaluator')
def native(doc,timeout=120,events=False,observer='ordinary'):
    data=json.dumps(doc,ensure_ascii=False).encode(); key=doc.get('fixture_key') or doc['batch']+'/'+doc['start']
    import tempfile
    with tempfile.TemporaryFile() as ef:
        p=subprocess.Popen([EVAL,key,observer,'program-stdin',str(len(data))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=ef)
        def feed():
            try: p.stdin.write(data); p.stdin.close()
            except BrokenPipeError: pass
        th=threading.Thread(target=feed); th.start()
        last=None; paid=None; n=0; ev=[]
        kill=threading.Timer(timeout,p.kill); kill.start()
        for line in p.stdout:      # streamed, never held
            if b'"committed_pair"' in line and b'"event_debit"' in line:
                prev=line
                i=line.rfind(b'"committed_pair":['); 
                if events: r=json.loads(line); ev.append((r['event'],r['site'],r['visit'],tuple(r['event_debit'])))
                paid=line
                if b'"event_debit":[0,0]' not in line: n+=1
            last=line
        p.wait(); kill.cancel(); th.join(); ef.seek(0); err=ef.read().decode(errors='replace').strip()
    if p.returncode or last is None: return ('refused',err,p.returncode,None,None)
    L=json.loads(last)
    if L['kind']=='pre-entry': return ('pre-entry',L['report']['cause'],0,0,0)
    q=json.loads(paid); W,C=q['committed_pair']; E=n; x=L['projection']
    if 'result' in x: out=('result',str(x['result']),W,C,E)
    elif 'stop' in x: out=('stop-'+str(x['stop'].get('axis')),None,W,C,E)
    else: out=('failure',json.dumps(x['failure'],ensure_ascii=False),W,C,E)
    return out+(ev,) if events else out
