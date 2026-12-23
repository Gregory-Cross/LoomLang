"""usage: plant.py PROGRAM.json LABEL drop|flip|swap NMAX [DEFS]
drop: remove one guard (an analysis of a truth value whose other branch is the literal false): always go on.
flip: exchange true and false at one literal place. swap: exchange the arms 0 and 2 of one comparison, or in helpers the operator add/sub.
Each planted copy goes through search.py (box) and mutate.py."""
import json,sys,copy,time
import search,mutate,spec
from interp import *
def show(D,s,d=0):
    x=D['sites'][s];k=x[0];R=lambda z:show(D,z,d+1)
    if d>5: return '..'
    if k=='local': return x[1].split('.',1)[1]
    if k=='literal': return x[1]
    if k=='prim': return x[1]+'('+','.join(map(R,x[2]))+')'
    if k=='call': return x[1]+'('+','.join(map(R,x[2]))+')'
    if k=='length': return 'len('+R(x[1])+')'
    if k=='get': return R(x[1])+'['+R(x[2])+']'
    if k=='case_of' and x[2]=='order': return R(x[1])+' in {'+','.join(['<','=','>'][t] for t,b in x[3] if D['sites'][b]==['literal','true'])+'}'
    if k=='case_of': return 'if '+R(x[1])
    return k
def redirect(sites,a,b):
    for s,n in sites.items():
        def f(z): return [f(y) for y in z] if type(z) is list else b if z==a else z
        sites[s]=[n[0]]+[f(z) if i or n[0] not in('call',) else z for i,z in enumerate(n[1:])]
def plants(p,kind,only):
    for d,df in p['definitions'].items():
        if d=='power_demo' or only and d not in only: continue
        S=df['sites']
        for s,n in S.items():
            q=copy.deepcopy(p);Q=q['definitions'][d]
            if kind=='drop' and n[0]=='case_of' and n[2]=='truth' and S[n[3][0][1]]==['literal','false']:
                redirect(Q['sites'],s,n[3][1][1])
                if Q['root']==s: Q['root']=n[3][1][1]
                yield d,s,'drop '+show(df,n[1]),q
            if kind=='drop' and (d,s)==(('prime',[t for t,m in S.items() if m[0]=='case_of' and m[2]=='order' and S[m[1]][0]=='prim' and S[S[m[1]][2][0]][0]=='call'][0]) if d=='prime' else ()):
                Q['sites'][s]=['literal','true'];yield d,s,'drop the last test '+show(df,s),q
            if kind=='drop' and d=='rows' and n[0]=='case_of' and n[2]=='order' and show(df,s)=='compare(acc,lim) in {=}':
                Q['sites'][s]=['literal','true'];yield d,s,'drop the last test '+show(df,s),q
            if kind=='flip' and n[0]=='literal' and n[1] in('true','false'):
                Q['sites'][s]=['literal','false' if n[1]=='true' else 'true'];pa=[(t,m) for t,m in S.items() if m[0]=='case_of' and s in [b for _,b in m[3]]][0]
                yield d,s,f"flip arm {[t for t,b in pa[1][3] if b==s][0]} of {show(df,pa[0])}",q
            if kind=='swap' and n[0]=='prim' and n[1] in('add','sub'):
                Q['sites'][s]=['prim','sub' if n[1]=='add' else 'add',n[2]];yield d,s,'exchange operator of '+show(df,s),q
            if kind=='swap' and n[0]=='case_of' and n[2]=='order' and len({json.dumps(S[b]) for _,b in n[3]})>1 and d in('addmod','mul','mmul','prod','pow','powstep','mulstep','mmstep') and S[n[3][0][1]]!=S[n[3][2][1]]:
                Q['sites'][s][3][0][1],Q['sites'][s][3][2][1]=n[3][2][1],n[3][0][1];yield d,s,'exchange < and > in '+show(df,s),q
if __name__=='__main__':
    p=json.load(open(sys.argv[1]));N=int(sys.argv[4]);only=sys.argv[5].split(',') if len(sys.argv)>5 else None
    sys.setrecursionlimit(2500)
    tot={}
    for d,s,what,q in plants(p,sys.argv[3],only):
        res=[]
        try:
            st,c,w=search.search(q,N,first=True,deadline=time.time()+25)
            comp=[n for n in c if not spec.is_prime(n)];miss=[n for n in range(N+1) if spec.is_prime(n) and n not in c]
            if comp: res.append(f'HOLE in the box: composite {comp[0]} gets prime, {c[comp[0]]}')
            if miss and not comp: res.append(f'primes lost {miss[:6]}')
            if w and not comp: res.append(f'box: accepts a non-canonical certificate of the prime {w[0][0]}: {w[0][1]}')
        except (RecursionError,OverflowError,ValueError) as e: res.append('box: no end ('+type(e).__name__+')')
        except TimeoutError as e: res.append(f'box CAPPED at n={e}')
        try:
            c,ex=mutate.test(Fast(q),19)
            res+=[f'one-change: {k} x{c[k]}, e.g. {ex[k]}' for k in ex if k.startswith('WRONG')] or [f'one-change: {k} x{c[k]}, e.g. {ex[k]}' for k in ex][:2]
            if c['no end']: res.append(f"one-change: no end x{c['no end']}")
        except Exception as e: res.append('one-change: '+type(e).__name__)
        cls='HOLE' if any('HOLE' in r or 'WRONG' in r for r in res) else 'changed' if any('CAPPED' not in r for r in res) else 'capped' if res else 'NO CHANGE SEEN'
        tot[cls]=tot.get(cls,0)+1
        print(sys.argv[2],d,s,'|',what,'|',cls,'|',' ; '.join(res)[:420],flush=True)
    print(sys.argv[2],sys.argv[3],'n <=',N,tot)
