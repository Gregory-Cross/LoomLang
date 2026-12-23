"""Finite paper models only; no evaluator or native source imported."""
from itertools import product
from pathlib import Path
from collections import Counter
import json
D=Path(__file__).resolve().parent
def dump(name,v): (D/name).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def bits(x): return max(1,x.bit_length())
def h(x): return bits(x) if type(x) is int else 1
def case(name,j,v): return ('case',name,j,v)
def tup(*v): return ('tuple',v)
N=case('option',0,tup())
def is_tuple(x): return isinstance(x,tuple) and x[0]=='tuple'
def add(*qs): return tuple(sum(q[i] for q in qs) for i in (0,1))
def ineq(q,k): return q[0]<=k[0] and q[1]<=k[1]
def tariff(op,args):
    if op in ('add','sub','compare'):
        x,y=args
        if type(x) is not int or type(y) is not int: return op+'.wrong-kind',(h(x)+h(y)+1,0),N
        a,b=bits(x),bits(y); m=max(a,b); p=bits(2*(a+b+2))
        if op=='add': return 'add.natural',(a+b+3*(m+1)+4*p,bits(x+y)),x+y
        if op=='sub': return 'sub.natural',(a+b+a+4*p+2*(m+1),bits(max(x-y,0))),max(x-y,0)
        return 'compare.'+('same-width' if a==b else 'different-width'),(a+b+4+4*p+2*m*(a==b),2),case('order',0 if x<y else 1 if x==y else 2,tup())
    if op=='get':
        t,i=args; row='wrong-kind' if not is_tuple(t) or type(i) is not int else 'inside' if i<len(t[1]) else 'outside'
        return 'get.'+row,(h(t)+h(i)+1,0),t[1][i] if row=='inside' else N
    if op=='length':
        t=args[0]
        if not is_tuple(t): return 'length.wrong-kind',(h(t)+1,0),N
        j=len(t[1]);return 'length.tuple',(1+bits(j),bits(j)),j
    if op=='tuple': return 'tuple.form',(sum(map(h,args))+len(args)+1,len(args)+1),tup(*args)
    if op=='case': return 'case.form',(h(args[0])+2,2),case('list',1,args[0])
    return dict(entry='top.entry',local='local.read',literal='literal.read',call='call.ordinary')[op],(1,0),args[0]
def widthset(op,a,b):
    m=max(a,b)
    if op=='add': return [a+1] if a==b and a>=2 else [m,m+1]
    if a<b:return [1]
    if a==b:return list(range(1,max(1,a-1)+1))
    if a==b+1:return list(range(1,a+1))
    return [a-1,a]
def settle(row,q,v,K,args,schedule=None):
    w,c=q;W,C=K;ar=row in ('add.natural','sub.natural')
    first='WorkCheck' if ar or (c==0 and row.startswith(('get.','length.'))) else 'PairCheck'
    # E3-e's event_with_check includes entry/read/call and tuple; older pages
    # use logical WorkCheck for zero-C. Record logical phase not wire grammar.
    P=[]; result=None; paid=(0,0); held=(0,0); released=(0,0)
    req=None; deficit=None; image=None; status=None; measured=None
    if schedule=='before-quote': end='scheduled-before-quote'
    else:
        P=['Quote',first];req=[w,None if ar else c]
        if W<w:
            end='work-cut';deficit=[w-W,None if ar else max(0,c-C)]
            if ar:
                a,b=map(bits,args);image=sorted({max(0,s-C) for s in widthset(row.split('.')[0],a,b)})
                status='sufficient' if max(image)==0 else 'short' if min(image)>0 else 'undetermined'
                deficit[1]=image[0] if len(image)==1 else None
        else:
            if ar:
                P+=['WorkHold','SizePass','ConstructionCheck'];held=(w,0);measured=c;req=[w,c]
            deficit=[0,max(0,c-C)]
            if C<c:
                end='construction-cut'
                if ar:P+=['Release'];released=held;held=(0,0)
            else:
                P+=['PrepareStopBacking','FullHold'];held=(w,c)
                if schedule=='hold':
                    P+=['HostStop','Release'];end='scheduled-after-hold';released=held;held=(0,0)
                else:
                    if row.startswith('compare.') and not row.endswith('wrong-kind'): P+=['OrderWitnessUnderHold']
                    if row in ('get.inside','get.outside'): P+=['PositionCheckUnderHold']
                    P+=['Stage','Preflight','Commit'];paid=q;held=(0,0)
                    if schedule=='commit':end='scheduled-after-commit'
                    else:end='committed';result=v
    return dict(grant=K,ending=end,phases=P,request=req,deficit=deficit,width_deficit_image=image,construction_status=status,measured_size=measured,event_debit=paid,remaining=(W-paid[0],C-paid[1]),held_after=held,released=released,ordinary_result=result)
rows=[
('entry',[7],'main(x)=x',7,0),
('literal',[7],'main(x)=7',0,1),
('local',[7],'main(x)=x',7,1),
('call',[7],'main(x)=f(x); f(y)=y',7,2),
('tuple',[],'main(x)=tuple()',0,1),
('case',[2],'main(x)=list.1(x)',2,2),
('add',[1,1],'main(x)=add(x,1)',1,3),
('add',[N,0],'main(x)=add(x,0)',N,3),
('sub',[2,3],'main(x)=sub(x,3)',2,3),
('sub',[1,N],'main(x)=sub(x,N)',1,3),
('compare',[0,2],'main(x)=compare(x,2)',0,3),
('compare',[2,3],'main(x)=compare(x,3)',2,3),
('compare',[N,0],'main(x)=compare(x,0)',N,3),
('get',[tup(7),0],'main(x)=get(x,0)',tup(7),3),
('get',[tup(),0],'main(x)=get(x,0)',tup(),3),
('get',[case('list',0,tup()),0],'main(x)=get(x,0)',case('list',0,tup()),3),
('length',[tup()],'main(x)=length(x)',tup(),2),
('length',[0],'main(x)=length(x)',0,2)]
records=[];counts=Counter();state_checks=0
for op,args,program,input_value,prefix_w in rows:
    row,q,v=tariff(op,args);w,c=q
    kforms=[('F',q),('W',(w-1,c))]
    if c:kforms.append(('C',(w,c-1)))
    if c:kforms.append(('WC',(w-1,c-1)))
    cases={}
    for lbl,K in kforms:
        s=settle(row,q,v,K,args)
        assert s['ending']=={'F':'committed','W':'work-cut','C':'construction-cut','WC':'work-cut'}[lbl]
        assert tuple(s['remaining'])==(0,0) if lbl=='F' else tuple(s['remaining'])==K
        assert s['event_debit']==(q if lbl=='F' else (0,0))
        if lbl in ('W','WC') and row in ('add.natural','sub.natural'):
            assert s['measured_size'] is None and 'SizePass' not in s['phases']
            assert max(0,c-K[1]) in s['width_deficit_image']
        if lbl=='C' and row in ('add.natural','sub.natural'):assert s['released']==(w,0)
        if lbl in ('W','WC'):assert 'Stage' not in s['phases']
        s['root_grant']=(prefix_w+K[0],K[1]);s['committed_prefix_pair']=(prefix_w+s['event_debit'][0],s['event_debit'][1])
        cases[lbl]=s;counts[lbl]+=1
    if not c:cases['C']={'status':'IMPOSSIBLE','reason':'C=0; negative construction grant is not a natural'}
    for hook in ['before-quote','hold','commit']:
        s=settle(row,q,v,q,args,hook)
        assert s['ending']=={'before-quote':'scheduled-before-quote','hold':'scheduled-after-hold','commit':'scheduled-after-commit'}[hook]
        assert s['event_debit']==(q if hook=='commit' else (0,0))
        assert ('Commit' in s['phases'])==(hook=='commit')
        if hook=='hold':assert s['released']==q and 'Stage' not in s['phases']
        if hook=='before-quote':assert s['phases']==[] and s['request'] is None
        s['root_grant']=(prefix_w+w,c);cases['scheduled-'+hook]=s;counts[hook]+=1
    assert len(set(s['ending'] for s in cases.values() if 'ending' in s))==(6 if c else 5)
    # The row's F continuation is not necessarily the whole run's return.
    # Entry needs one body read and ordinary call needs one callee-body read.
    extra=1 if op in ('entry','call') else 0
    # Full root natural grant summary: exact total and one fewer work; if extra
    # the final body read cuts, else selected row cuts. Positive C rows end at root.
    total=(prefix_w+w+extra,c)
    records.append(dict(row=row,program=program,input=input_value,obtained=args,price=q,selected_value=v,prefix_work=prefix_w,after_commit_continuation=f'{extra} paid local body read(s)',cases=cases,
        full_run={'F':{'grant':total,'ending':'return','value':v},'W':{'grant':(total[0]-1,c),'ending':'work-cut','site':'body local' if extra else row},'C':{'grant':(total[0],c-1),'ending':'construction-cut','site':row} if c else {'status':'IMPOSSIBLE C=-1'}}))
assert len({r['row'] for r in records})==18
dump('CONTROLS.json',records)
print('18 priced rows',dict(counts),'zero-axis impossible',sum(r['price'][1]==0 for r in records))
# Independently enumerate width sets from actual small natural values, compare
# against formula, including zero and ordered unequal widths.
pairs=0;samples=0
for a,b in product(range(1,7),repeat=2):
    X=range(0 if a==1 else 2**(a-1),2**a);Y=range(0 if b==1 else 2**(b-1),2**b)
    for op in ('add','sub'):
        observed={bits(x+y if op=='add' else max(x-y,0)) for x,y in product(X,Y)}
        assert observed==set(widthset(op,a,b)),(op,a,b,observed,widthset(op,a,b))
        pairs+=1;samples+=len(X)*len(Y)
print('width-pair sets',pairs,'value-pair checks',samples)
# Explicit small phase acceptance predicates and controls independent of settle.
def validate_phase(e):
    p=e['phases'];debit=e['event_debit']
    if 'Commit' in p:return 'Stage' in p and 'FullHold' in p and p.index('FullHold')<p.index('Stage')<p.index('Commit') and debit!=(0,0)
    return 'Stage' not in p and debit==(0,0)
for r in records:
    for e in r['cases'].values():
        if 'phases' not in e:continue
        assert validate_phase(e);state_checks+=1
    e=dict(r['cases']['F']);e['phases']=list(e['phases']);j=e['phases'].index('Stage');k=e['phases'].index('Commit');e['phases'][j],e['phases'][k]=e['phases'][k],e['phases'][j];assert not validate_phase(e)
print('phase controls',state_checks,'all correct; 18 stage/commit inversions refused')
# New program event tapes vs independent recurrence
def A_H(x,y):return tariff('compare',[x,y])[1]
def getpair(i):return (2+bits(i),0)
def mx_tape(xs):
    tape=[(1,0),(1,0)] # entry and subject local
    if not xs:tape.append((1,0));return ('absent',),add(*tape)
    tape.extend([(1,0),(1,0),getpair(1),(1,0),(1,0),getpair(0),(1,0)])
    b=xs[0]
    for x in xs[1:]:
        tape.extend([(1,0),(1,0),(1,0),getpair(0),(1,0),(1,0),getpair(1),(1,0),(1,0),A_H(x,b),(1,0),(1,0),(1,0)])
        b=max(x,b)
    tape.extend([(1,0),(1,0),(bits(b)+2,2)])
    return ('some',b),add(*tape)
def mx_formula(xs):
    if not xs:return (3,0)
    W=13;C=0;b=xs[0]
    for x in xs[1:]:
        a,c=bits(x),bits(b);m=max(a,c)
        W+=16+a+c+4+4*bits(2*(a+c+2))+2*m*(a==c);C+=2
        b=x if x>b else b
    return (W+bits(b)+4,C+2)
def rev_tape(xs):
    tape=[(1,0)]*4;acc=()
    for x in xs:
        tape.extend([(1,0),(1,0),(1,0),getpair(0),(1,0),(1,0),getpair(1),(1,0),(1,0),(1,0),(bits(x)+4,3),(3,2),(1,0)])
        acc=(x,)+acc
    tape.extend([(1,0),(1,0)])
    return acc,add(*tape)
summary=[];count=0;tot=[0,0,0,0]
for alphabet in ((0,1,2),(0,128,255)):
    for j in range(6):
        for xs in product(alphabet,repeat=j):
            v,q=mx_tape(xs);rv,rq=rev_tape(xs)
            assert v==(('some',max(xs)) if xs else ('absent',)) and rv==xs[::-1]
            assert q==mx_formula(xs) and rq==(6+sum(22+bits(x) for x in xs),5*j)
            B=max([1]+[bits(x) for x in xs]);U=5*B+4*bits(4*B+4)+4
            assert ineq(q,(3,0) if not xs else (17+B+(j-1)*(16+U),2*j))
            assert ineq(rq,(6+j*(22+B),5*j))
            count+=1;tot=[u+v for u,v in zip(tot,(*q,*rq))]
            if xs in [(),(0,),(2,1,2),(0,128,255),(255,128,0)]:
                summary.append(dict(xs=xs,max=v,max_price=q,reverse=rv,reverse_price=rq))
assert count==728
dump('PROGRAM-SAMPLES.json',summary)
print('max/reverse lists',count,'program runs',count*2,'paired aggregate',tot)
