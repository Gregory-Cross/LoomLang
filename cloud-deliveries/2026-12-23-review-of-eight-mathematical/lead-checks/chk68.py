import json,glob,copy,sys; from e3 import *
A=sys.argv[1]+'/'; g=json.load(open(''+sys.argv[2]+'/0368/guard-tests.json'))
n=0
for x in g:
    p=json.load(open(A+x['graph'])); 
    prog=p.get('program',p)
    if n==0: print(list(p)[:8], prog['definitions']['main']['sites'][x['site']] if 'main' in prog['definitions'] else list(prog['definitions']))
    P=Prog(prog['definitions'],prog['entry']); pool={f'n{i}':i for i in range(200)}
    n+=1
    if not pool: print('pool?',list(p)); break
    def L(P):
        m={}
        for k in pool: P.L[k]=decode(pool,k,m)
        return P
    v=tuple(x['values']); a=L(P).run(v)[1]
    q=copy.deepcopy(prog); d=q['definitions'][q['entry']]; s=d['sites'][x['site']]
    body=[b for t,b in s[3] if t==1][0]; o=x['site']
    def sub(e): return [sub(y) if isinstance(y,list) else (body if y==o else y) for y in e]
    d['sites']={k:sub(e) for k,e in d['sites'].items() if k!=o}
    if d['root']==o: d['root']=body
    b=L(Prog(q['definitions'],q['entry'])).run(v)[1]
    x['r']=(a,b)
from collections import Counter; print(Counter(x.get('r') for x in g))
