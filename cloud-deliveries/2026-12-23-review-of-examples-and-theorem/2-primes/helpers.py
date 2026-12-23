"""usage: helpers.py DELIVERY. Exhaustive test of the helpers against Python integers; then planted faults that search.py did not see."""
import json,sys,copy
from interp import *
def errs(p,ed,stop=False):
    f=Fast(p).f;e={};tried=0
    def bad(k,x): e.setdefault(k,[0,x]);e[k][0]+=1
    for a in range(150):
        for b in range(150):
            tried+=1
            if f['mul'](a,b)!=a*b: bad('mul',(a,b))
    for n in range(2,61):
        for a in range(n):
            for b in range(n):
                tried+=2
                if f['addmod'](a,b,n)!=(a+b)%n: bad('addmod',(a,b,n))
                if f['mmul'](a,b,n)!=a*b%n: bad('mmul',(a,b,n))
    for n in range(2,41):
        for g in range(n):
            for k in range(0,2*n+2):
                tried+=1
                if f['pow'](g,k,n)!=pow(g,k,n): bad('pow',(g,k,n))
    for lim in range(1,70):
        for acc in range(1,8):
            for q in range(1,8):
                for k in range(0,8):
                    v=acc*q**k;tried+=1
                    if v>lim and k==0: continue            # accumulator already too large: never called so
                    if f['prod'](lim,acc,q,k)!=(v if v<=lim else 0): bad('prod',(lim,acc,q,k))
    return tried,e
d=sys.argv[1];P={ed:json.load(open(f'{d}/PROGRAM-E{ed}.json')) for ed in(3,4)}
for ed in 3,4: print('E%d'%ed,*errs(P[ed],ed))
for df,s in(('mulstep','s32'),('mmstep','s34'),('mul','s32'),('mmul','s32')):
    q=copy.deepcopy(P[3]);n=q['definitions'][df]['sites'][s]
    if n[0]=='prim': n[1]='add'
    else: n[3][0][1],n[3][2][1]=n[3][2][1],n[3][0][1]
    print('planted',df,s,errs(q,3)[1])
q=copy.deepcopy(P[3])                                   # g >= n: what E3 and E4 compute then
for ed in 3,4:
    f=Fast(P[ed]).f['pow'];c=[(g,e,n) for n in range(3,31) for g in range(n,4*n) for e in range(1,n) if f(g,e,n)==1]
    print(f'E{ed}: g >= n, results equal to 1 for n 3..30, g < 4n, e < n:',len(c),c[:3])
