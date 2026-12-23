"""Damaged copies of a written Loom program, one fault each. all_faults(prog) yields (definition, site, kind, text, new definition).
Every site is an expression. Kinds:
 const   the site becomes one of the 12 written constants
 shift   the site x becomes x+1 or x-1 (moves a threshold of a comparison by one)
 drop    an analysis becomes one of its arms, always (a guard or conjunct is gone)
 force   as drop, but the examined value must still be of the right choice
 swap    two arms are exchanged
 op      add, sub, compare are exchanged
 order   two operands (of a prim, a call, a tuple, a get) are exchanged
 part    a node becomes one of its own operands (a recursion or a helper is skipped)
 local   a name is replaced by another name that is in scope there
 callee  a call goes to another definition with the same number of parameters"""
import copy, json
CONSTS=['zero','one','two','three','four','empty','true','false','none','prime','composite','unknown']
def kids(n):
    k=n[0]
    if k in('local','literal'): return []
    if k=='let': return [n[1],n[2]]
    if k=='case_of': return [n[1]]+[b for _,b in n[3]]
    if k in('call','prim'): return list(n[2])
    if k=='tuple': return list(n[1])
    if k=='length': return [n[1]]
    if k=='get': return [n[1],n[2]]
    raise ValueError(k)
def scopes(d,df):
    out={};S=df['sites']
    def go(s,sc):
        out[s]=sc;n=S[s]
        if n[0]=='let': go(n[1],sc);go(n[2],sc+[f'{d}.{s}'])
        elif n[0]=='case_of':
            go(n[1],sc)
            for j,(_,b) in enumerate(n[3]): go(b,sc+[f'{d}.{s}.b{j}'])
        else:
            for c in kids(n): go(c,sc)
    go(df['root'],[f'{d}.{p}' for p in df['parameters']]);return out
def uses(S,s,name):
    n=S[s];return n==['local',name] or any(uses(S,c,name) for c in kids(n))
def show(S,s,d=0):
    x=S[s];k=x[0];R=lambda z:show(S,z,d+1)
    if d>4: return '..'
    if k=='local': return x[1].split('.',1)[1]
    if k=='literal': return x[1]
    if k=='prim': return x[1]+'('+','.join(map(R,x[2]))+')'
    if k=='call': return x[1]+'('+','.join(map(R,x[2]))+')'
    if k=='length': return 'len('+R(x[1])+')'
    if k=='get': return R(x[1])+'['+R(x[2])+']'
    if k=='case_of' and x[2]=='order' and all(S[b][0]=='literal' for _,b in x[3]): return R(x[1])+' in {'+','.join(['<','=','>'][t] for t,b in x[3] if S[b]==['literal','true'])+'}'
    if k=='case_of': return 'case '+R(x[1])
    if k=='let': return 'let '+R(x[1])
    return 'tuple('+','.join(map(R,x[1]))+')'
def prune(df):
    """only the sites that can be reached; the edition wants no orphan"""
    S=df['sites'];keep=set()
    def go(s):
        keep.add(s)
        for c in kids(S[s]): go(c)
    go(df['root']);df['sites']={s:n for s,n in S.items() if s in keep};return df
def all_faults(prog,only=None):
    D=prog['definitions'];reach=set()
    def go(d):
        if d in reach: return
        reach.add(d)
        for n in D[d]['sites'].values():
            if n[0]=='call': go(n[1])
    go(prog['entry'])
    for d in D:
        if d not in reach or only and d not in only: continue
        df=D[d];S=df['sites'];sc=scopes(d,df)
        def mk(s,node,extra=None):
            q=copy.deepcopy(df);q['sites'][s]=copy.deepcopy(node);q['sites'].update(extra or {});return prune(q)
        def to(s,b):
            """site s is replaced by its own descendant b; b keeps its name, since names of binders depend on it"""
            q=copy.deepcopy(df)
            if q['root']==s: q['root']=b;return prune(q)
            for x,m in S.items():
                if s in kids(m):
                    f=lambda z:[f(y) for y in z] if type(z) is list else b if z==s else z
                    q['sites'][x]=[m[0]]+[f(z) if m[0]!='call' or i else z for i,z in enumerate(m[1:])]
            return prune(q)
        for s,n in S.items():
            t=show(S,s)[:90];k=n[0]
            for c in CONSTS:
                if n!=['literal',c]: yield d,s,'const',f'{t} := {c}',mk(s,['literal',c])
            for op in('add','sub'): yield d,s,'shift',f'{t} := {op}({t},1)',mk(s,['prim',op,['x1','x2']],{'x1':n,'x2':['literal','one']})if k not in('let','case_of') else None
            if k=='case_of':
                m=len(n[3])
                for j,(tag,b) in enumerate(n[3]):
                    me=f'{d}.{s}.b{j}'
                    if not uses(S,b,me): yield d,s,'drop',f'{t}: always arm {tag}',to(s,b)
                    if not kids(S[b]) and not uses(S,b,me):   # for longer arms, 'const' at the examined value does the same
                        ex={f'{b}c{i}':S[b] for i in range(m)}
                        yield d,s,'force',f'{t}: arm {tag} for every tag',mk(s,['case_of',n[1],n[2],[[tg,f'{b}c{i}'] for i,(tg,_) in enumerate(n[3])],None],ex)
                for i in range(m):
                    for j in range(i):
                        bi,bj=n[3][i][1],n[3][j][1]
                        if S[bi]==S[bj]: continue
                        a=copy.deepcopy(n);a[3][i][1],a[3][j][1]=bj,bi;q=mk(s,a);ni,nj=f'{d}.{s}.b{i}',f'{d}.{s}.b{j}'
                        def ren(x,frm,to):
                            if q['sites'][x]==['local',frm]: q['sites'][x]=['local',to]
                            for c in kids(q['sites'][x]): ren(c,frm,to)
                        ren(bi,ni,nj);ren(bj,nj,ni)
                        yield d,s,'swap',f'{t}: arms {n[3][j][0]} and {n[3][i][0]}',q
            if k=='prim':
                for op in('add','sub','compare'):
                    if op!=n[1]: yield d,s,'op',f'{t}: {op}',mk(s,['prim',op,n[2]])
            if k in('prim','call','tuple','get'):
                ar=n[2] if k in('prim','call') else n[1] if k=='tuple' else n[1:3]
                for i in range(len(ar)):
                    for j in range(i):
                        if S[ar[i]]==S[ar[j]]: continue
                        b=list(ar);b[i],b[j]=b[j],b[i]
                        yield d,s,'order',f'{t}: operands {j},{i}',mk(s,[k,n[1],b] if k in('prim','call') else [k,b] if k=='tuple' else [k]+b)
            if k in('prim','call','tuple','get','length'):
                for i,c in enumerate(kids(n)): yield d,s,'part',f'{t} := its operand {i}',to(s,c)
            if k=='local':
                for o in sc[s]:
                    if o!=n[1]: yield d,s,'local',f'{t} := {o.split(".",1)[1]}',mk(s,['local',o])
            if k=='call':
                for o in D:
                    if o!=n[1] and o in reach and len(D[o]['parameters'])==len(n[2]): yield d,s,'callee',f'{t}: calls {o}',mk(s,['call',o,n[2]])
def faults(prog,only=None):
    seen=set()
    for d,s,k,t,q in all_faults(prog,only):
        if q is None: continue
        key=d+json.dumps(canon(q['sites'],q['root'],d))
        if key in seen: continue
        seen.add(key);yield d,s,k,t,q
def canon(S,s,d,env=None):
    """the expression without site names, so that equal damaged programs count once"""
    n=S[s];env=env or {};k=n[0]
    if k=='local': return env.get(n[1],n[1])
    if k=='literal': return [k,n[1]]
    if k=='let': return [k,canon(S,n[1],d,env),canon(S,n[2],d,{**env,f'{d}.{s}':len(env)})]
    if k=='case_of': return [k,n[2],canon(S,n[1],d,env)]+[[t,canon(S,b,d,{**env,f'{d}.{s}.b{j}':len(env)})] for j,(t,b) in enumerate(n[3])]
    return [k,n[1] if k in('call','prim') else '']+[canon(S,c,d,env) for c in kids(n)]
