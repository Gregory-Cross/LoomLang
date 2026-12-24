#!/usr/bin/env python3
"""Post-reveal width-set/deficit audit, only aggregate differences are output."""
import collections,json,lzma,sys
bits=lambda x:max(1,x.bit_length())
def val(x):
    return (1<<x['power'])+x['plus']-x['minus'] if isinstance(x,dict) else x
def power(b,a,m):return dict(power=b,plus=a,minus=m)
def interval(l,u):return dict(kind='interval',lower=l,upper=u)
def point_interval(p,l,u):return dict(kind='point-interval',point=p,lower=l,upper=u)
def members(*v):return dict(kind='set',members=sorted(set(v)))
def bounds(s):
    if s['kind']=='set':return s['members'][0],s['members'][-1]
    return (s.get('point',s['lower']),s['upper'])
def exact(s):
    lo,hi=bounds(s);return val(lo) if val(lo)==val(hi) else None
def im(s,C):
    def f(x):
        if val(x)<=C:return 0
        if isinstance(x,dict):return {**x,'minus':x['minus']+C}
        return x-C
    if s['kind']=='set':return members(*(f(x) for x in s['members']))
    lo,hi=f(s['lower']),f(s['upper'])
    if s['kind']=='point-interval':
        p=f(s['point'])
        if p!=lo:return point_interval(p,lo,hi)
    return interval(lo,hi)
counts=collections.Counter();differences=collections.Counter()
def check(k,e,a):
    counts[k]+=1
    if e!=a:differences[k]+=1
for line in lzma.open(sys.argv[1],'rt'):
    name,observer,record=json.loads(line)
    for row in map(json.loads,record.splitlines()):
        fs=row.get('fragments',[])
        if not fs or 'e4_price' not in fs[0]:continue
        e=fs[0]['e4_price'];rt=e['route']
        if rt.endswith('.wrong-kind'):continue
        a,b=e['a'],e['b'];m=max(a,b);C=row['balances_before'][1]
        z=next((f['width_evidence'] for f in fs if 'width_evidence' in f),None)
        if z is None:continue
        l=0 if b==1 else 1<<(b-1);u=(1<<b)-1
        if rt=='mul.natural':s=members(1,m) if min(a,b)==1 else members(a+b-1,a+b)
        elif rt=='divmod.funded':s=interval(a+4,a+4) if b==1 else interval(max(5,a-b+4),a+4)
        elif rt=='shl.natural':
            cert='R' not in e
            lo,hi=(power(b-1,a,0),power(b,a,1)) if cert else (a+l,a+u)
            s=interval(lo,hi) if a>=2 or b==1 else point_interval(1,lo,hi)
        elif rt=='shr.natural':s=interval(1,1) if b>bits(a) else interval(max(1,a-u),max(1,a-l))
        elif rt=='and.natural':s=members(a) if a==b else interval(1,min(a,b))
        elif rt=='or.natural':s=members(m)
        elif rt=='xor.natural':s=members(m) if a!=b else interval(1,max(1,a-1))
        else:raise ValueError(rt)
        d=im(s,C);lo,hi=bounds(d);cl='sufficient' if val(hi)==0 else 'short' if val(lo)>0 else 'undetermined'
        for k,v in {'possible_widths':s,'deficit_image':d,'minimum':lo,'classification':cl,'exact_width':exact(s),'exact_deficit':exact(d)}.items():
            check(rt+' '+k,v,z.get(k))
        w=fs[0]['requested'][0]
        check(rt+' requested',[w,None if w is None else exact(s)],row['requested'])
        check(rt+' deficits',[None if w is None else w-row['balances_before'][0],exact(d)],row['deficits'])
print(json.dumps({'checked':dict(sorted(counts.items())),'differences':dict(sorted(differences.items())),'total':sum(counts.values())},indent=2))
