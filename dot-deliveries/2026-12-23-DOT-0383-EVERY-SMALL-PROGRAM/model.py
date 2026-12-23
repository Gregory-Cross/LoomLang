"""Independent page-derived normalized model. No evaluator source imports."""
from collections import Counter
EMPTY=('t',()); NONE=('c','option',0,EMPTY)
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x)is int else 1
def txt(x):
    if type(x)is int:return str(x)
    if x[0]=='t':return '⟨'+','.join(map(txt,x[1]))+'⟩'
    return x[1]+'.'+str(x[2])+'('+txt(x[3])+')'
def out(x):return x if type(x)is int else txt(x)
def model(d,obs,mut=''):
    defs=d['program']['definitions']; profile=d['context']['descriptors']['profile']
    W=d['grant'].get('W');C=d['grant'].get('C')
    grounds=[];sel=d['selection'];schedule=d['context']['schedule']
    if W is None or C is None:grounds.append('missing-required-grant')
    if obs=='linked-exact':
        if sel[2]==0:grounds.append('visit-zero')
        if sel[0] not in defs or sel[1]!='entry' and sel[1] not in defs[sel[0]]['sites']:grounds.append('unknown-occurrence')
    for f in defs.values():
        for n in f['sites'].values():
            if n==['local','main.absent']:return {'class':'diagnostic'}
            if n[0]=='case' and n[2]>=2:grounds.append('case-number-out-of-range')
            if profile=='a3a-pair' and n[0]=='case_of':grounds.append('missing-operation-row')
        if profile=='a3a-pair' and 'rules'in f:grounds.append('missing-operation-row')
    if grounds:return {'class':'ground','cause':grounds[0]} if len(grounds)==1 else {'class':'diagnostic'}
    for f in defs.values():
        S=f['sites']
        for n in S.values():
            for a in n[2] if n[0]=='prim' else n[1:] if n[0] in ('length','get') else []:
                while S[a][0]=='let':a=S[a][2]
                if S[a][0]=='case_of' and mut!='ignore-B14':return {'class':'diagnostic'}
    bal=[W,C];events=[];records=[];visits=Counter();sv=Counter();sample=None
    class Halt(Exception):
        def __init__(self,p):self.p=p
    def structure(f,s,transition,v=None,select=None):
        records.append(['s',f+'.'+s,transition,v,select])
    def pay(f,s,op,w,c,S=None):
        nonlocal sample
        visits[f,s]+=1;v=visits[f,s];before=bal[:]
        target=schedule!='no-external-interruption' and schedule['selection']==[f,s,v]
        phase=schedule['after'] if target else None
        req=[w,c];defi=[max(0,w-bal[0]),max(0,c-bal[1])];debit=[0,0];stop=None;committed=False
        if phase=='before-quote':req=None;defi=None;stop={'cause':schedule['cause']};stage='HostStop'
        elif defi[0]:
            if S is not None:
                vals={max(0,x-bal[1]) for x in S};req=[w,next(iter(S)) if len(S)==1 else None];defi[1]=next(iter(vals)) if len(vals)==1 else None
            stop={'axis':'work'};stage='WorkCheck' if S is not None or c==0 and op in ('entry','literal','local','call') else 'PairCheck'
        elif defi[1] and mut!='ignore-C':stop={'axis':'construction'};stage='ConstructionCheck' if S is not None else 'PairCheck'
        elif phase=='hold' and mut!='charge-hold':stop={'cause':schedule['cause']};stage='HostStop'
        else:
            debit=[w,c];bal[0]-=w;bal[1]-=c;stage='Commit';committed=True
            if [f,s,v]==sel:sample=[debit,bal[:]]
            if phase in ('commit','hold') and mut!='ignore-commit-stop':stop={'cause':schedule['cause']}
        ev=['e',f+'.'+s,v,op,req,defi,debit,before,bal[:],committed,stop]
        events.append(ev);records.append(ev)
        if stop:raise Halt({'stop':stop})
    def val(label):return {'z':0,'one':1,'two':2,'empty':EMPTY,'none':NONE}[label]
    def evalx(f,s,e):
        n=defs[f]['sites'][s];op=n[0];E=lambda a:evalx(f,a,e)
        if op=='literal':pay(f,s,op,0 if mut=='free-literal' else 1,0);return val(n[1])
        if op=='local':pay(f,s,op,0 if mut=='free-local' else 1,0);return e[n[1]] if mut!='local-input' else 2
        if op=='let':
            a=E(n[1]);structure(f,s,'let-extension');return evalx(f,n[2],dict(e,**{f+'.'+s:2 if mut=='let-input' else a}))
        if op=='tuple':
            xs=tuple(E(x) for x in n[1]);j=len(xs);pay(f,s,op,sum(map(h,xs))+j+(0 if mut=='tuple-no-header' else 1),j+1)
            return ('t',xs[::-1] if mut=='reverse-tuple' else xs)
        if op=='case':
            x=E(n[3]);pay(f,s,op,h(x)+2,1 if mut=='case-one-cell' else 2);return ('c',n[1],0 if mut=='case-tag-zero' else n[2],x)
        if op=='length':
            x=E(n[1]);good=type(x)is tuple and x[0]=='t'
            if good:
                j=len(x[1]);pay(f,s,op,1+bits(j),bits(j));return j+1 if mut=='length-plus' else j
            pay(f,s,op,h(x)+1,0);return 0 if mut=='wrong-zero' else NONE
        if op=='get':
            x=E(n[1]);i=E(n[2]);inside=type(x)is tuple and x[0]=='t' and type(i)is int and i<len(x[1]);pay(f,s,op,2+bits(i) if inside else h(x)+h(i)+1,0)
            return x[1][0 if mut=='get-first' else i] if inside else NONE
        if op=='prim':
            a,b=n[2];x=E(a);y=x if a==b and mut=='reuse-prim' else E(b);p=n[1]
            if type(x)is not int or type(y)is not int:
                pay(f,s,p,h(x)+h(y)+1,0);return 0 if mut=='wrong-zero' else NONE
            A,B=bits(x),bits(y);m=max(A,B);q=bits(2*(A+B+2))
            if p=='add':
                v=x+y+(mut=='add-one');S={A+1} if A==B and A>=2 else {m,m+1};pay(f,s,p,A+B+3*(m+1)+4*q,bits(v),S);return v
            if p=='sub':
                v=abs(x-y) if mut=='sub-absolute' else max(x-y,0)
                S={1} if A<B else set(range(1,max(1,A-1)+1)) if A==B else set(range(1,A+1)) if A==B+1 else {A-1,A}
                pay(f,s,p,A+B+A+4*q+2*(m+1),bits(v),S);return v
            j=0 if x<y else 1 if x==y else 2;pay(f,s,p,A+B+4+4*q+(2*m if A==B and mut!='compare-no-scan' else 0),2);return ('c','order',2-j if mut=='reverse-compare' else j,EMPTY)
        if op=='case_of':
            sv[f,s]+=1;v=sv[f,s];structure(f,s,'analysis-enter',v)
            try:x=E(n[1])
            except Halt:structure(f,s,'analysis-subject-cut',v);raise
            if type(x)is not tuple or x[0]!='c' or x[1]!=n[2]:
                structure(f,s,'analysis-select',v,'Q-CaseNone')
                return E(n[4]) if mut=='outside-else' and n[4] else NONE
            for i,(j,b) in enumerate(n[3]):
                if j==x[2]:
                    structure(f,s,'analysis-select',v,'branch:'+str(i));return evalx(f,b,dict(e,**{f+'.'+s+'.b'+str(i):x[3]}))
            structure(f,s,'analysis-select',v,'else');return E(n[4])
        if op=='call':
            x=E(n[2][0]);g=n[1];F=defs[g]
            pay(f,s,op,0 if mut=='free-call' else 1,0)
            if 'root'in F:return evalx(g,F['root'],{g+'.p':x})
            for j,r in enumerate(F['rules']):
                p=r['patterns'][0];match=p[0]=='var' or type(x)is tuple and x[:3]==('c','c',0)
                if match:
                    structure(f,s,'rule-selection',visits[f,s],'matched')
                    return evalx(g,r['body'],{g+'.r'+str(j)+'.x':x if p[0]=='var' else x[3]})
            structure(f,s,'rule-selection',visits[f,s],'unmatched');raise Halt({'failure':{'held':[],'payload':{'definition':g,'arguments':[out(x)]}}})
        raise ValueError(n)
    try:pay('main','entry','entry',1,0);x=evalx('main',defs['main']['root'],{'main.p':2});p={'result':out(x)}
    except Halt as stop:p=stop.p
    p.update(public_actions=[],later_readable_state={})
    if obs=='linked-exact':
        s=sample or [[0,0],bal[:]];p.update(selected_debit=s[0],available=s[1])
    return {'class':'run','records':records,'projection':p}
MUTANTS=('free-literal','free-local','local-input','let-input','tuple-no-header','reverse-tuple','case-one-cell','case-tag-zero','length-plus','wrong-zero','get-first','reuse-prim','add-one','sub-absolute','compare-no-scan','reverse-compare','outside-else','free-call','ignore-B14','charge-hold','ignore-C','ignore-commit-stop')
