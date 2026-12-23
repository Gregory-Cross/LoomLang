"""Bounded paper evaluator: logical values, reach, invoice and stop only."""
from collections import Counter
EMPTY=('tuple',()); NONE=('case','option',0,EMPTY)
def bits(n): return max(1,n.bit_length())
def h(x):return bits(x) if type(x) is int else 1
class End(Exception):
    def __init__(self,status,detail=None):self.status=status;self.detail=detail
def run(doc,alt=None):
    envdoc=doc['program']['definitions']; grant=doc['grant']
    events=[]; reach=set(); visits=Counter(); paid=[0,0]; formed=set(); steps=0
    def mark(*xs):reach.update(xs)
    def event(d,s,row,w,c):
        visits[(d,s)]+=1;v=visits[d,s]; mark('potential-row:'+row,'event:reached')
        z={'site':[d,s],'visit':v,'row':row,'w':w,'c':c,'prefix':paid.copy(),'status':'attempt'};events.append(z)
        if v>8 or len(events)>128:raise End('cap')
        sched=doc['context']['schedule'];target=sched!='no-external-interruption' and sched['selection']==[d,s,v]
        def interrupt(phase):
            if target and sched['after']==phase:
                if alt=='hold-charged' and phase=='hold':paid[0]+=w;paid[1]+=c
                mark('stop:'+phase);z['status']=phase;raise End('stop:'+phase)
        interrupt('before-quote')
        mark('row:'+row,'quote')
        wd=paid[0]+w>grant['W'];cd=paid[1]+c>grant['C']
        if wd or cd:
            if wd and row in ('add.natural','sub.natural'):cd=False;mark('arithmetic-width-only')
            axis='both' if wd and cd else 'work' if wd else 'construction'
            mark('refused:'+axis,'primary:'+('work' if wd else 'construction'));z['status']=axis;raise End('cut:'+axis)
        mark('hold');interrupt('hold')
        paid[0]+=w;paid[1]+=c;z['status']='commit';mark('commit','paid:'+row)
        interrupt('commit')
    def value(ref):
        p=doc['pool'][ref]
        if type(p) is int:return p
        if p[0]=='natural':return int(p[2][::-1],2)
        if p[0]=='tuple':return ('tuple',tuple(value(x) for x in p[1]))
        return ('case',p[1],p[3],value(p[4]))
    def form(v):
        if v in formed:mark('equal-formation')
        formed.add(v)
        return v
    def match(p,v,b,d,i):
        mark('pattern:'+p[0])
        if p[0]=='var':b[d+'.r'+str(i)+'.'+p[1]]=v;return True
        if type(v) is int or v[0]!='case' or v[1:3]!=(p[1],p[2]):return False
        if not p[3]:mark('pattern:empty-payload');return v[3]==EMPTY
        if p[3][0][0]=='con':mark('pattern:nested')
        return match(p[3][0],v[3],b,d,i)
    def call(d,args):
        definition=envdoc[d];mark('transfer')
        if 'root' in definition:
            mark('call:plain')
            return evalx(d,definition['root'],dict(zip((d+'.'+p for p in definition['parameters']),args)),'callee-root')
        mark('call:ruled');order=list(enumerate(definition['rules']))
        if alt=='last-rule':order.reverse()
        if len(order)>1:mark('rules:multiple-heads')
        for i,r in order:
            binds={};mark('rule:tested')
            if len(r['patterns'])>1:mark('rule:multiple-tests')
            if all(match(p,v,binds,d,i) for p,v in zip(r['patterns'],args)):
                mark('rule:selected','rule:index-'+str(i));return evalx(d,r['body'],binds,'rule-body')
            mark('rule:rejected')
        mark('unmatched');raise End('unmatched',[d,args])
    def evalx(d,s,e,place):
        nonlocal steps
        steps+=1
        if steps>128:raise End('cap')
        n=envdoc[d]['sites'][s];k=n[0]
        mark('form:'+k,'place:'+place)
        child=lambda i,p:evalx(d,i,e,p)
        if k=='literal':
            v=value(n[1]);event(d,s,'literal.read',1,0)
            if type(v) is int and bits(v)>32:mark('long-natural')
            return v
        if k=='local':
            event(d,s,'local.read',1,0);return e[n[1]]
        if k=='let':
            v=child(n[1],'let-init');mark('let:extended');return evalx(d,n[2],{**e,d+'.'+s:v},'let-body')
        if k=='tuple':
            vals=tuple(child(x,'tuple-'+('only' if len(n[1])==1 else 'first' if i==0 else 'last' if i==len(n[1])-1 else 'interior')) for i,x in enumerate(n[1]))
            event(d,s,'tuple.form',sum(map(h,vals))+len(vals)+1,len(vals)+1)
            if not vals:mark('empty-tuple')
            if alt=='reverse-tuple':vals=vals[::-1]
            return form(('tuple',vals))
        if k=='case':
            v=child(n[3],'case-payload');event(d,s,'case.form',h(v)+2,2);mark('tag:'+n[1]+'.'+str(n[2]));return form(('case',n[1],n[2],v))
        if k=='case_of':
            v=child(n[1],'analysis-subject')
            if type(v) is int or v[0]!='case' or v[1]!=n[2]:
                mark('analysis:outside','analysis:wrong-kind' if type(v) is int or v[0]!='case' else 'analysis:wrong-choice');return NONE
            for i,(tag,a) in enumerate(n[3]):
                if tag==v[2]:
                    mark('analysis:arm','analysis:written-'+str(i))
                    if alt=='arm-value':return 0
                    return evalx(d,a,{**e,d+'.'+s+'.b'+str(i):v[3]},'analysis-arm')
            mark('analysis:else');return child(n[4],'analysis-else')
        if k=='call':
            vals=[child(x,'call-'+('only' if len(n[2])==1 else 'first' if i==0 else 'last' if i==len(n[2])-1 else 'interior')) for i,x in enumerate(n[2])]
            event(d,s,'call.ordinary',1,0)
            if d==n[1]:mark('self-tail')
            return call(n[1],vals)
        if k=='length':
            t=child(n[1],'length-operand')
            if type(t) is not int and t[0]=='tuple':
                j=len(t[1]);event(d,s,'length.tuple',1+bits(j),bits(j));return form(j)
            event(d,s,'length.wrong-kind',h(t)+1,0);return NONE
        if k=='get':
            t=child(n[1],'get-subject');i=child(n[2],'get-index')
            good=type(t) is not int and t[0]=='tuple' and type(i) is int
            if good and i<len(t[1]):
                event(d,s,'get.inside',2+bits(i),0);return t[1][0 if alt=='get-first' else i]
            event(d,s,'get.'+('outside' if good else 'wrong-kind'),h(t)+h(i)+1,0);return NONE
        if k=='prim':
            a=child(n[2][0],n[1]+'-left');b=child(n[2][1],n[1]+'-right')
            if n[2][0]==n[2][1]:mark('repeat-prim')
            op=n[1]
            if type(a) is not int or type(b) is not int:
                event(d,s,op+'.wrong-kind',h(a)+h(b)+1,0);return NONE
            A,B=bits(a),bits(b);m=max(A,B);p=bits(2*(A+B+2))
            if op=='add':
                r=a+b+(1 if alt=='add-one' else 0);event(d,s,'add.natural',A+B+3*(m+1)+4*p,bits(r));return form(r)
            if op=='sub':
                r=abs(a-b) if alt=='sub-absolute' else max(a-b,0);event(d,s,'sub.natural',A+B+A+4*p+2*(m+1),bits(r));return form(r)
            r=('case','order',0 if a<b else 1 if a==b else 2,EMPTY)
            if alt=='compare-reverse':r=('case','order',2-r[2],EMPTY)
            mark('order:'+str(r[2]))
            same=A==B;event(d,s,'compare.'+('same-width' if same else 'different-width'),A+B+4+4*p+(2*m if same else 0),2);return form(r)
        raise ValueError(k)
    detail=None;result=None
    if doc['offered'][0] not in doc['admissions']:status='pre-entry:unadmitted-handle';mark(status)
    elif 'W' not in grant or 'C' not in grant:status='pre-entry:missing-required-grant';mark(status)
    else:
        try:
            mark('admitted')
            d=doc['program']['entry'];event(d,'entry','top.entry',1,0)
            definition=envdoc[d];result=evalx(d,definition['root'],{d+'.'+definition['parameters'][0]:value(doc['admissions'][doc['offered'][0]])},'entry-root');status='return'
        except End as f:status=f.status;detail=f.detail
    mark('ending:'+status)
    return {'status':status,'result':result,'detail':detail,'paid':paid,'events':events,'reach':sorted(reach)}
