"""Static maximum counts along paths in bound 0572 P08 constructor expression.
No evaluation of input values. Grammar for the exact generated expression subset.
"""
import re, json, sys
from collections import Counter
from pathlib import Path
def tokens(s):
    return re.findall(r'"(?:[^"\\]|\\.)*"|«[^»]*»|[()\[\]⟨⟩,]|\.?[A-Za-z_][A-Za-z_0-9]*|[0-9]+',s)
def parse(ts):
    t=next(ts)
    if t not in ('(','[','⟨'): return t
    end={'(':')','[':']','⟨':'⟩'}[t]; out=[]
    for u in ts:
        if u==end: return out
        if u==',': continue
        if u in ('(','[','⟨'): out.append(parse_iter(u,ts))
        else: out.append(u)
    raise ValueError('unclosed')
def parse_iter(u,ts):
    # consume recursively, preserving original iterator
    end={'(':')','[':']','⟨':'⟩'}[u];out=[]
    for t in ts:
        if t==end:return out
        if t==',':continue
        out.append(parse_iter(t,ts) if t in ('(','[','⟨') else t)
    raise ValueError('unclosed')
def load(path):
    s=Path(path).read_text()
    return {name:parse(iter(tokens(x))) for name,x in re.findall(r'def «body_(.*?)» : Expr :=\n  (.*?)\n\n',s,re.S)}
def maxc(*cs):
    return Counter({k:max(c[k] for c in cs) for k in set().union(*cs)}) if cs else Counter()
def count(e,restrict={}):
    assert isinstance(e,list)
    op=e[0]
    if op in ('.loc','.lit'):return Counter(read=1)
    if op=='.prim':return count(e[3],restrict)+count(e[4],restrict)+Counter({e[2][1:]:1})
    if op=='.get':return count(e[2],restrict)+count(e[3],restrict)+Counter(get=1)
    if op=='.len':return count(e[2],restrict)+Counter(length=1)
    if op=='.call':return sum((count(x,restrict) for x in e[3]),Counter())+Counter(call=1, **{'call'+e[2]:1})
    if op=='.letIn':return count(e[2],restrict)+count(e[3],restrict)
    if op=='.caseOf':
        assert e[5]=='none'
        site=json.loads(e[1][1])
        return count(e[2],restrict)+maxc(*(count(a[1],restrict) for a in e[4] if site not in restrict or a[0]==restrict[site]))
    raise ValueError(op)
def summarize(e,env,indent=''):
    op=e[0];site=json.loads(e[1][1])
    if op=='.loc':return env[int(e[2])]
    if op=='.lit':return repr(e[2])
    if op=='.prim':return e[2][1:]+'('+summarize(e[3],env)+','+summarize(e[4],env)+')'
    if op=='.get':return 'get('+summarize(e[2],env)+','+summarize(e[3],env)+')'
    if op=='.len':return 'len('+summarize(e[2],env)+')'
    if op=='.call':return 'call'+e[2]+'('+','.join(summarize(x,env) for x in e[3])+')'
    if op=='.letIn':return 'let '+site+'='+summarize(e[2],env)+' in\n'+indent+summarize(e[3],[site]+env,indent)
    if op=='.caseOf':
        return 'case '+summarize(e[2],env)+' of\n'+indent+'\n'.join(indent+a[0]+'=> '+summarize(a[1],[site+'.'+a[0]]+env,indent+'  ') for a in e[4])
    raise ValueError(op)
if __name__=='__main__':
    bodies=load(sys.argv[1])
    print(json.dumps({name:dict(count(e)) for name,e in bodies.items()},indent=2,sort_keys=True))
    if len(sys.argv)>2: print(summarize(bodies[sys.argv[2]],['a'+str(i) for i in range(20)]))
