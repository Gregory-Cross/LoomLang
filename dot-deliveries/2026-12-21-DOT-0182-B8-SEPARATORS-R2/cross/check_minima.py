"""Rekey the bound R1 threshold census and find source-equation controls, no evaluator import."""
import itertools
import json
import re
import sys
from pathlib import Path

ROOT=Path(sys.argv[1]) if len(sys.argv)==2 else Path('q0182/inputs')
SOURCE=ROOT/'docs/spec/evaluator/CASES-DIVMOD-COMPARE.md'
OLD=ROOT/'dot-deliveries/2026-12-21-DOT-0177-B8-SEPARATORS-R1/evidence'
def dec(s):return json.loads(s.strip('`'))
def bw(n):return max(1,n.bit_length())
def wp(a,b):
    return a+b+3+4*bw(2*(a+b+2))+(1 if a!=b else 1+2*a),2
def prices(op,l,r):
    if l is None:return 'wrong',(bw(r)+2,0)
    a,b=bw(l),bw(r)
    if op=='compare':return 'compare',wp(a,b)
    if r==0:return 'zero',(a+b+4,3)
    K=max(1,a-b+1); L=min(a,b); R=3+K+L
    p=bw(2*(a+b+2))
    c=3+sum(map(bw,divmod(l,r)))
    if a<b:return 'short',(a+b+3*R+8*p,c)
    return 'funded',(a+b+3*R+b+1+8*p+8*a*(b+1),c)

P={}; G={}; val={}; A={}
for line in SOURCE.read_text().splitlines():
    c=[s.strip() for s in line.strip().strip('|').split('|')]
    k=c[0]
    if re.fullmatch('P[0-9]{2}',k):P[k]=dec(c[6])
    if re.fullmatch('A[0-9]{2}',k):A[k]=dec(c[1])
    if re.fullmatch('v[0-9]',k):val[k]=int(c[2])
    if re.fullmatch('G[0-9]{2}',k):G[k]=(c[1],c[2],c[3],dec(c[4]),None if c[5]=='—' else dec(c[5]))
assert len(G)==51 and len(P)==13
T=json.loads((OLD/'THRESHOLDS.json').read_text())
CAN={}
n=0
for gid,(p,offers,a,grant,sched) in G.items():
    t=T['rows'][gid]
    assert grant==t['original'] and offers=='h0'
    domain=(grant,) if not set(grant)=={'W','C'} else tuple({'W':w,'C':c} for w,c in itertools.product(t['W'],t['C']))
    for z in domain:
        n+=1
        key=(p,a,json.dumps(sched,sort_keys=True),z.get('W'),z.get('C'))
        CAN.setdefault(key,[]).append(gid)
assert n==T['raw_candidate_labels']==2126
assert len(CAN)==T['canonical_candidates']==915
def order(k):
    p,a,s,w,c=k
    return (len(P[p]),10**18 if w is None or c is None else w+c,10**18 if w is None else w,p,CAN[k][0])
def candidates():
    for r,k in enumerate(sorted(CAN,key=order),1):
        p,a,s,w,c=k
        if w is None or c is None or 'h0' not in A[a]:continue
        yield r,p,a,json.loads(s),(w,c),CAN[k]

first={}
def add(label,rank,prog,a,sched,g,ids,observer):
    first.setdefault(label,{'candidate_rank':rank,'program':prog,'map':a,
                            'schedule':None if sched is None else sched['stage'],
                            'grant':g,'source_keys':ids,'observer':observer})
for rank,p,a,sched,grant,ids in candidates():
    w,c=grant
    vals=P[p]; sel=vals['n0']; left,right=map(vals.__getitem__,sel[2])
    x=val[A[a]['h0']] if left[0]=='local' else None
    y=val[A[a]['h0'] if right[0]=='local' else right[1]]
    f=lambda label,obs:add(label,rank,p,a,sched,grant,ids,obs)
    if p in ('P01','P02','P03','P04','P05','P08','P09','P11','P13') and w==2:
        f('prefix-loss-of-first-paid-local','P')
    if p=='P12' and w>=5 and c>=3:
        f('unused-n4-ordinal','P')
    prefix=(7,3) if p=='P12' else (3,1) if x is None else (3,0)
    if w<prefix[0] or c<prefix[1]:continue
    W,C=w-prefix[0],c-prefix[1]
    arm,bill=prices(sel[1],x,y)
    paid=W>=bill[0] and C>=bill[1]
    if arm=='zero' and paid:
        f('child-cell-as-extra-in-original-quote','O' if C==3 else 'X')
    if arm=='wrong':
        if paid:f('wrong-add-one-construction','O' if C==0 else 'X')
        else:f('wrong-no-hold-or-no-stage-separate','P')
    if arm in ('zero','short','compare'):
        f('paired-order-in-ordered-subcheck-instrumentation','P')
    if arm=='funded' and W<bill[0]:
        f('funded-pure-phase-work-refusal','P')
    if paid and (sched is None or sched['stage']=='after_commit'):
        f('purchased-debit-only','X')
        if sched is not None:
            f('after-commit-sample-or-record-retention','X/P')
assert first['child-cell-as-extra-in-original-quote']['grant']==(9,3)
assert first['child-cell-as-extra-in-original-quote']['program']=='P05'
assert first['wrong-add-one-construction']['grant']==(6,1)
assert first['after-commit-sample-or-record-retention']['grant']==(71,7)
assert first['funded-pure-phase-work-refusal']['grant']==(3,0)
print(json.dumps(first,indent=2,sort_keys=True))
