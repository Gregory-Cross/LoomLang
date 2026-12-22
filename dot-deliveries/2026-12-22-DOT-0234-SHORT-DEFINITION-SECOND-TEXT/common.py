"""A small pre-admitted logical document convention. Not a Loom reader."""
from collections import Counter
EMPTY=('tuple',())
NONE=('case','option',0,EMPTY)
YES=('case','truth',1,EMPTY)
NO=('case','truth',0,EMPTY)
def tup(*xs): return ('tuple',tuple(xs))
def tag(t,j,x=EMPTY): return ('case',t,j,x)
def iscase(v): return type(v)==tuple and v[0]=='case'
def istuple(v): return type(v)==tuple and v[0]=='tuple'
def pretty(v):
    if type(v)==int: return v
    if istuple(v): return '⟨'+','.join(str(pretty(x)) for x in v[1])+'⟩'
    return v[1]+'.'+str(v[2])+'('+str(pretty(v[3]))+')'
def to_json(x):
    if isinstance(x,tuple): return [to_json(v) for v in x]
    if isinstance(x,list): return [to_json(v) for v in x]
    if isinstance(x,dict): return {k:to_json(v) for k,v in x.items()}
    return x
def children(v):
    if type(v)==int: return ()
    if istuple(v): return v[1]
    return (v[3],)
def seed_a(s):
    roots={s['input'],*s['roots']}
    def closure(v):
        roots.add(v)
        for x in children(v): closure(x)
    for v in list(roots): closure(v)
    a={}
    for k,v in s['pool'].items():
        if v in roots or type(v)==int:
            a[v]=('canonical','natural-zero') if v==0 else ('pool',k)
    a.setdefault(EMPTY,('builtin','empty-tuple'))
    a.setdefault(NONE,('builtin','none'))
    return a
def origin(p): return p if type(p)==int else p[-1]
class End(Exception):
    def __init__(self,kind,**kw): self.record={'kind':kind,**kw}
def observation(end,remaining,sample):
    if end['kind']=='outside': return None,None
    if end['kind']=='return': public={'result':pretty(end['value'])}
    elif end['kind']=='cut': public={'stop':{'axis':end['axis']}}
    else:
        failure={'definition':end['definition'],'arguments':[pretty(v) for v in end['args']],'held':[]}
        if end['kind']=='guard-failure': failure['guard']=end['guard']
        public={'failure':failure}
    public.update(public_actions=[],later_readable_state={})
    debit,available=sample or ((0,0),remaining)
    return public,{**public,'selected_debit':debit,'available':available}
