"""Reviewer's concrete model of E3 runs, from EDITION.md alone. Values: int | ('T',v..) | ('K',choice,j,v).
run() pays event by event and notes which row or structural form each step used."""
OPT0=('K','option',0,('T',))
def bits(n):
    k=1
    while n>=2: n//=2; k+=1
    return k
def nat(v): return isinstance(v,int)
def tup(v): return not nat(v) and v[0]=='T'
def h(v): return bits(v) if nat(v) else 1
class Fail(Exception): pass
class Cut(Exception): pass
class Big(Exception): pass
def pool(doc):
    P=doc['pool']; done={}
    def go(k):
        if k in done: return done[k]
        x=P[k]
        if isinstance(x,int): v=x
        elif x[0]=='natural': v=sum(1<<i for i,c in enumerate(x[2]) if c=='1')
        elif x[0]=='tuple': v=('T',)+tuple(go(c) for c in x[1])
        else: v=('K',x[1],x[3],go(x[4]))
        done[k]=v; return v
    return go
class M:
    def __init__(s,doc,ideal=False,cap=4000):
        s.d=doc['program']['definitions']; s.entry=doc['program']['entry']; s.v=pool(doc); s.w=s.c=s.e=0; s.seen={}; s.vis={}; s.cap=cap
        s.G=(None,None) if ideal else (doc['grant']['W'],doc['grant']['C'])
        z=doc['context']['schedule']; s.z=None if ideal or isinstance(z,str) else z
        s.log=[]
        s.inp=s.v(doc['admissions'][doc['offered'][0]])
    def note(s,x): s.seen[x]=s.seen.get(x,0)+1
    def pay(s,d,o,row,w,c):
        s.note(row); n=s.vis[d,o]=s.vis.get((d,o),0)+1; s.log.append((d,o,n))
        at=s.z['after'] if s.z and s.z['selection']==[d,o,n] else None
        if at=='before-quote': s.note('stop.before-quote'); raise Cut('host')
        if s.G[0] is not None and s.w+w>s.G[0]: s.note('cut.W@'+row); raise Cut('work')
        if s.G[1] is not None and s.c+c>s.G[1]: s.note('cut.C@'+row); raise Cut('construction')
        if at=='hold': s.note('stop.hold'); raise Cut('host')
        s.w+=w; s.c+=c; s.e+=1
        if at: s.note('stop.commit'); raise Cut('host')
        if s.e>s.cap: raise Big()
    def fit(s,p,v,env,pre):
        if p[0]=='var': env[pre+p[1]]=v; return True
        if nat(v) or v[0]!='K' or v[1]!=p[1] or v[2]!=p[2]: return False
        return s.fit(p[3][0],v[3],env,pre) if p[3] else v[3]==('T',)
    def enter(s,f,a):
        F=s.d[f]
        if 'root' in F: return s.x(f,F['root'],{f+'.'+p:v for p,v in zip(F['parameters'],a)})
        for i,r in enumerate(F['rules']):
            env={}
            if all([s.fit(p,v,env,f'{f}.r{i}.') for p,v in zip(r['patterns'],a)]):
                s.note('match.rule0' if i==0 else 'match.later'); return s.x(f,r['body'],env)
        s.note('match.unmatched'); raise Fail()
    def kid(s,d,o,env,form):
        try: return s.x(d,o,env)
        except Fail: s.note('fail-through.'+form); raise
    def x(s,d,o,env):
        n=s.d[d]['sites'][o]; k=n[0]
        if k=='local': s.pay(d,o,'local.read',1,0); return env[n[1]]
        if k=='literal': s.pay(d,o,'literal.read',1,0); return s.v(n[1])
        if k=='let':
            v=s.kid(d,n[1],env,'let-init'); s.note('let'); return s.x(d,n[2],{**env,d+'.'+o:v})
        if k=='case_of':
            v=s.kid(d,n[1],env,'subject')
            if nat(v) or v[0]!='K' or v[1]!=n[2]: s.note('analysis.outside'); return OPT0
            for i,(j,b) in enumerate(n[3]):
                if j==v[2]: s.note('analysis.branch'); return s.x(d,b,{**env,f'{d}.{o}.b{i}':v[3]})
            s.note('analysis.else'); return s.x(d,n[4],env)
        if k=='call':
            a=[]
            for c in n[2]:
                v=s.kid(d,c,env,'argument'); a.append(v)
                if s.d[d]['sites'][c][0]=='case_of' and v==OPT0: s.note('call.none-argument')
            s.pay(d,o,'call.ordinary',1,0)
            if n[1]==d: s.note('self-call')
            return s.enter(n[1],a)
        if k=='tuple':
            a=[s.kid(d,c,env,'field') for c in n[1]]; j=len(a)
            if j==0: s.note('tuple.empty')
            s.pay(d,o,'tuple.form',sum(h(v) for v in a)+j+1,j+1); return ('T',*a)
        if k=='case':
            v=s.kid(d,n[3],env,'payload'); s.pay(d,o,'case.form',h(v)+2,2); return ('K',n[1],n[2],v)
        if k=='length':
            v=s.kid(d,n[1],env,'length-operand')
            if tup(v): j=len(v)-1; s.pay(d,o,'length.tuple',1+bits(j),bits(j)); return j
            s.pay(d,o,'length.wrong-kind',h(v)+1,0); return OPT0
        A,B=(n[2] if k=='prim' else n[1:]); f='get-operand' if k=='get' else 'prim-operand'
        if A==B: s.note('repeated-child')
        x=s.kid(d,A,env,f); y=s.kid(d,B,env,f)
        if k=='get':
            if not(tup(x) and nat(y)): s.pay(d,o,'get.wrong-kind',h(x)+h(y)+1,0); return OPT0
            if y<len(x)-1: s.pay(d,o,'get.inside',2+bits(y),0); return x[1+y]
            s.pay(d,o,'get.outside',h(x)+h(y)+1,0); return OPT0
        op=n[1]
        if not(nat(x) and nat(y)): s.pay(d,o,op+'.wrong-kind',h(x)+h(y)+1,0); return OPT0
        a,b=bits(x),bits(y); m=a if a>b else b; p=bits(2*(a+b+2))
        if op=='add': s.pay(d,o,'add.natural',a+b+(m+1)+4*p+2*(m+1),bits(x+y)); return x+y
        if op=='sub': r=x-y if x>y else 0; s.pay(d,o,'sub.natural',a+b+a+4*p+2*(m+1),bits(r)); return r
        s.pay(d,o,'compare.same-width' if a==b else 'compare.different-width',a+b+3+4*p+1+(2*m if a==b else 0),2)
        return ('K','order',0 if x<y else 1 if x==y else 2,('T',))
    def go(s,inp=None):
        v=s.inp if inp is None else inp; r=None
        try: s.pay(s.entry,'entry','top.entry',1,0); r=s.enter(s.entry,[v]); st='return'
        except Fail: st='failure'
        except Cut: st='stop'
        return st,(s.w,s.c,s.e),(None if r is None else h(r)),r
