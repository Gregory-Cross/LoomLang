"""Value-only evaluator of a written program: each definition becomes a Python function. No memo; a depth and a call bound.
Stop is raised when a bound is reached. Compared with the plain walk (interp.priced) and with the reference evaluator."""
import sys
from interp import K,CONST,NONE,compare,add,sub,length,get
DEPTH=3000; CALLS=400000
class Stop(Exception): pass
sys.setrecursionlimit(DEPTH)
def source(d,df,arm=None,root=None):      # arm, root: for reach.py only
    S=df['sites'];names={};out=[];c=[0]
    nm=lambda b:names.setdefault(b,'v%d'%len(names))
    for p in df['parameters']: nm(d+'.'+p)
    def tmp(e,ind):
        r='t%d'%c[0];c[0]+=1;out.append('    '*ind+f'{r}={e}');return r
    def ex(s,ind):
        n=S[s];k=n[0]
        if k=='local': return nm(n[1])
        if k=='literal': return 'c_'+n[1]
        if k=='prim': a=ex(n[2][0],ind);b=ex(n[2][1],ind);return tmp(f'{n[1]}({a},{b})',ind)
        if k=='length': return tmp(f'length({ex(n[1],ind)})',ind)
        if k=='get': a=ex(n[1],ind);b=ex(n[2],ind);return tmp(f'get({a},{b})',ind)
        if k=='tuple': return tmp('('+''.join([ex(x,ind)+',' for x in n[1]])+')',ind)
        if k=='call': a=','.join([ex(x,ind) for x in n[2]]);return tmp(f'f_{n[1]}({a})',ind)
        if k=='let': v=ex(n[1],ind);out.append('    '*ind+f'{nm(d+"."+s)}={v}');return ex(n[2],ind)
        v=ex(n[1],ind);r='t%d'%c[0];c[0]+=1;p='    '*ind
        out.append(f'{p}if type({v}) is not K or {v}.ch!={n[2]!r}: {r}=c_none')
        for j,(t,b) in enumerate(n[3]):
            out.append(f'{p}elif {v}.t=={t}:');out.append(f'{p}    {nm(f"{d}.{s}.b{j}")}={v}.v')
            if arm: out.extend(f'{p}    hit({x!r})' for x in arm(b))
            out.append(f'{p}    {r}={ex(b,ind+1)}')
        return r
    r=ex(df['root'],1)
    return f"def f_{d}({','.join(nm(d+'.'+p) for p in df['parameters'])}):\n    n=left[0]-1\n    left[0]=n\n    if n<0: raise Stop\n"+''.join(f'    hit({x!r})\n' for x in root or [])+'\n'.join(out)+f'\n    return {r}\n'
class Quick:
    def __init__(s,prog):
        s.codes={d:compile(source(d,df),d,'exec') for d,df in prog['definitions'].items()};s.entry=prog['entry'];s.load(s.codes)
    def load(s,codes):
        s.left=[0];ns={'K':K,'Stop':Stop,'left':s.left,'compare':compare,'add':add,'sub':sub,'length':length,'get':get}
        ns.update({'c_'+k:v for k,v in CONST.items()})
        for c in codes.values(): exec(c,ns)
        s.ns=ns;s.main=ns['f_'+s.entry]
    def damaged(s,d,df):
        q=object.__new__(Quick);q.codes={**s.codes,d:compile(source(d,df),d,'exec')};q.entry=s.entry;q.load(q.codes);return q
    def run(s,x,calls=CALLS):
        """value, number of calls; ('stop',..) when a bound is reached"""
        s.left[0]=calls
        try: v=s.main(x)
        except (Stop,RecursionError): return 'stop',calls-s.left[0]
        return v,calls-s.left[0]
def label(v):
    if type(v) is K and v.v==() and v.t==0 and v.ch in('prime','composite','unknown'): return v.ch
    if v=='stop': return 'stop'
    return 'refused' if type(v) is K and v.v==() and (v.ch,v.t) in(('truth',0),('option',0)) else 'odd'
