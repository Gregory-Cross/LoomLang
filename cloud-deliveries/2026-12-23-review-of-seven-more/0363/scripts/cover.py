"""Choose few added tests that notice every exposable guard loss the author's inputs miss; confirm each on the reference evaluator with the guard removed."""
import json,copy,collections,sys
from lib import *
from spec import *
from guards import guards
def back(s):
    st=[[]]
    for z in s.replace('(',' ( ').replace(')',' ) ').replace('<',' < ').replace('>',' > ').split():
        if z in '(<':st.append([])
        elif z==')':a=tuple(st.pop());st[-1].append(a)
        elif z=='>':a=st.pop();st[-1].append(Case(([k for k,v in CHI.items() if v==a[0]][0],a[1],a[2])))
        else:st[-1].append(int(z))
    return st[0][0]
G=[g for g in json.load(open(B+'/guards.json')) if not g['noticed']]
cand={'p':{},'x':{}}
for f in('mutbank_p.jsonl','mutbank2.jsonl','mutbank_x.jsonl'):
    for g in map(json.loads,open(B+'/'+f)):
        for k in('first_false','first_nocode','first_outside'):
            if g[k]:cand[g['prog']][g[k][1]]=back(g[k][1])
def cx(M,n,d,wi,q,X=None,H=None,mode=4):
    X=extm(M,n) if X is None else X;return (n,tuple(vec(x,n) for x in M),d,mode,wi,(tuple(vec(x,n+1) for x in X),strong(dual(X,n+1) if H is None else H,n+1,q,(d+1-q)//2)))
for o in (cx([7],3,1,((1,),(1,0,0)),2),cx([7],3,1,((1,),(1,1,1)),2),cx([0b1111,0b1110],4,3,((0,1),(0,1,1,1)),4,None,[])):cand['x'][txt(o)]=o
o=(4,((1,1,1,0),(0,1,1,1)),3,2,((1,0),(1,1,1,0)),((),3,0,(((),0,0),),(0,)));cand['p'][txt(o)]=o   # q=3 is not closed under sums
for l in open(B+'/bank2_p.txt'):          # a sample of chain forgeries carried over to the extension: X rows even, code = X without last column
    if l.count('(')<60:
        o=back(l.split(' ',2)[2]);n=o[0]-1;X=[msk(r) for r in o[1]]
        if all(pc(x)%2==0 for x in X):
            M=[x&((1<<n)-1) for x in X];w=wit(M,n,o[2]-1)
            if w:q=(n,tuple(vec(x,n) for x in M),o[2]-1,4,w,(o[1],o[5]));cand['x'][txt(q)]=q
def cl(a):return int(a[0][4:]) if a[0].startswith('code') else None
sel=[];rest=[]
for w in 'px':
    C=sorted(cand[w],key=lambda k:(len(k),k));C=[c for c in C if spec(cand[w][c],w) is None];assert all(cl(a) is None for a in fast([cand[w][c] for c in C],w)),'real program'
    kill={}
    for g in (g for g in G if g['prog']==w):
        r=fast([cand[w][c] for c in C],w,g['file'],0,3000000);kill[g['site']]={C[i]:truth(cand[w][C[i]],cl(a)) for i,a in enumerate(r) if cl(a) is not None}
    need={s:({c for c,t in k.items() if t is False} or {c for c,t in k.items() if t is None} or set(k)) for s,k in kill.items() if k}
    for g in (g for g in G if g['prog']==w):
        if g['site'] not in need:rest.append((w,g['site'],g['kind'],g['what']))
    todo=set(need)
    while todo:
        c=max(C,key=lambda c:(sum(c in need[s] for s in todo),-len(c)));S=[s for s in sorted(todo) if c in need[s]];todo-=set(S)
        sel.append(dict(prog=w,input=c,claim={False:'false',None:'not a code',True:'true claim, evidence outside the format'}[kill[S[0]][c]],catches=S))
print(len(sel),'added inputs; guard losses they catch',sum(len(s['catches']) for s in sel),'; author-unnoticed',len(G),'; not exposed by anything:',len(rest))
def cut(P,d,s):   # the same loss as a document the evaluator accepts: replaced site literal, unreachable sites deleted
    P=copy.deepcopy(P);D=P['definitions'][d];D['sites'][s]=['literal','true'];seen=set()
    def go(k):
        if k in seen:return
        seen.add(k);x=D['sites'][k]
        def rec(y):
            if isinstance(y,str) and y in D['sites']:go(y)
            elif isinstance(y,list):[rec(z) for z in y]
        rec({'call':x[2:],'case':x[3:],'case_of':[x[1],[a[1] for a in x[3]] if x[0]=='case_of' else 0],'prim':x[2:],'let':x[1:],'length':x[1:],'get':x[1:]}.get(x[0],[]) if x[0] not in('local','literal') else [])
    go(D['root']);D['sites']={k:v for k,v in D['sites'].items() if k in seen};return P
c=collections.Counter()
for s in sel:
    o=cand[s['prog']][s['input']];e=evaluate(start(o,which=s['prog']));c['real program refuses' if e['exit']==0 and e['out'] in('truth.0(⟨⟩)','option.0(⟨⟩)') else 'REAL PROBLEM %s'%e]+=1;s['real']=[e['out']]+e['paid'];s['mutants']={}
    for m in s['catches']:
        e=evaluate(start(o,which=s['prog'],prog=cut(PR[s['prog']],*m.split(':'))));s['mutants'][m]=e['out'];c['loss accepted on the evaluator' if e['out'].startswith('code.') else 'NOT CONFIRMED %s %s %s'%(m,e['out'],e['err'])]+=1
print(dict(c));print(collections.Counter(s['claim'] for s in sel),collections.Counter(s['claim'] for s in sel for _ in s['catches']))
json.dump(sel,open('../ADDED-TESTS.json','w'),indent=1)
for r in rest:print('silent',*r)
