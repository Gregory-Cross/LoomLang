"""Independent reconstruction of the sealed 0221 run.py generator from its text.
All documents here are pre-admitted desk syntax, not E3 purchase documents."""
from common import EMPTY,NONE,YES,NO,tup,tag
def local(o,name='d.p'):return (o,'local',name)
def lit(o,label):return (o,'literal',label)
def call(o,target,args,checks=()):return (o,'call',target,tuple(args),tuple(checks))
def ana(o,subject,choice,arms,otherwise):return (o,'analysis',subject,choice,tuple(arms),otherwise)
def form(o,*args):return (o,'tuple',args)
def con(o,name,j,payload):return (o,'case',name,j,payload)
def plain(body,params=('p',)):return {'params':params,'body':body}
def ruled(rules,params=('p',)):return {'params':params,'rules':rules}
def var(x):return ('var',x)
def pat(c,j,*kids):return ('con',c,j,kids)
def doc(body,others=None,pool=None,grant=(100,20),select=('d','entry',1),root='x'):
    values={'e':EMPTY,'none':NONE,**(pool or {'x':2})};defs={'d':plain(body),**(others or {})}
    # Collect written literal labels from the pre-admitted expression objects.
    roots=[EMPTY,NONE]
    def walk(x):
        if isinstance(x,tuple):
            if len(x)==3 and x[1]=='literal':roots.append(values[x[2]])
            else:
                for item in x:walk(item)
        elif isinstance(x,dict):
            for v in x.values():walk(v)
        elif isinstance(x,list):
            for v in x:walk(v)
    walk(defs)
    return dict(defs=defs,pool=values,roots=tuple(roots),input=values[root],grant=tuple(grant),select=tuple(select))
def family(f,x,y):
    vals={'x':x,'y':y,'z':0,'one':1}
    if x==1:vals.pop('one')
    k='x' if x==1 else 'one'
    i,j=lit('i','x'),lit('j','y');others={};sel=('d','r',1)
    if f==0:body=('r','compare',i,j)
    elif f==1:body=form('r',con('a0','a',x%2,i),j)
    elif f==2:
        subject=con('s','a' if y%3 else 'b',x%2,i)
        body=ana('r',subject,'a',[(y%2,local('b','d.r.b0'))],lit('else','y'))
        # Prior run.py 76 replaces selection on structural roots.
        sel=('d','entry',1)
    elif f==3:
        first=[pat('a',y%2,var('v')),pat('a',0)] if y%3 else [pat('a',y%2,var('v')),var('w')]
        others={'f':ruled([(first,local('q','f.r0.v')),([pat('a',0,var('u')),var('v')],local('z','f.r1.v'))],('p','q'))}
        body=call('r','f',[con('s','a',x%2,i),j])
    elif f==4:
        vals.update(yes=YES,no=NO);body=call('r','f',[lit('s','x'),j],[('membership(1)','test',(0,)),('condition(1)','condition',(1,))])
        test=ana('r',('cmp','compare',local('a','test.p'),lit('b','y')),'order',[(x%3,lit('yes','yes'))],lit('no','no'))
        others={'f':plain(local('r','f.q'),('p','q')),'condition':plain(lit('r','yes')),'test':plain(test)}
    elif f==5:
        body=call('r','f',[i]);sub=('sub','sub',local('u','f.p'),lit('one',k))
        others={'f':plain(ana('r',('c','compare',local('p','f.p'),lit('z','z')),'order',[(1,lit('done','y')),(2,call('again','f',[sub]))],lit('outside','y')))}
    elif f==6:
        vals['idx']=0 if x%2 else 2;label='idx'
        if vals['idx']==0:vals.pop('idx');label='z'
        if 'idx'in vals and x==2:vals.pop('idx');label='x'
        body=('r','let',form('t',i,j),('out','get',local('u','d.r'),lit('idx',label)));sel=('d','entry',1)
    else:
        body=('r','let',('s','add',i,j),form('q',local('read','d.r'),('t','sub',lit('a','y'),lit('b','x'))));sel=('d','entry',1)
    grants=[(2000,200),(2,200),(2000,0),(3,0),(70,4),(2000,5),(2000,200),(0,0)]
    return doc(body,others,vals,grants[(x*17+y*3+f)%8],sel)
def with_grant(d,W,C=100):
    return {**d,'grant':(W,C)}
def old_controls():
    """Reconstruction from run.py:113-142, not a replay of the unsealed logs."""
    v=[]
    def add(label,d,paid,end,axis=None):v.append((label,d,paid,end,axis))
    add('entry unpaid',doc(local('r'),grant=(0,8)),[0,0],'cut','work')
    add('tuple followed by paid read',doc(('r','let',form('t',local('i')),local('v','d.r')),grant=(7,2)),[7,2],'return')
    add('tuple C only',doc(form('r',local('i')),grant=(6,1)),[2,0],'cut','construction')
    add('case C only',doc(con('r','a',0,local('i')),grant=(6,1)),[2,0],'cut','construction')
    add('arithmetic C only',doc(('r','add',local('i'),lit('j','x')),pool={'x':1},grant=(27,1)),[3,0],'cut','construction')
    add('natural get decision',doc(('r','get',lit('t','e'),local('i')),pool={'x':0},grant=(6,0)),[6,0],'return')
    for label,f,x,y,end in [('guard accepts',4,3,21,'return'),('guard rejects',4,2,21,'guard-failure'),('tail replacement',5,2,21,'return'),('paid unmatched',3,1,22,'failure')]:
        add(label,with_grant(family(f,x,y),5000,500),None,end)
    return v
def new_cases():
    """Expected terminal/debits and matching/guard observations fixed by hand."""
    rows=[]
    def add(name,d,paid,end,value=None,state=None,match=None,formation=None):
        rows.append(dict(name=name,doc=d,paid=paid,end=end,value=value,state=state,match=match,formation=formation))
    # width(1)=1; sub=2+1+4*width(8)+4 =23, total W26 C1.
    body=('r','sub',local('a'),local('b'))
    add('zero-miss',doc(body,pool={'x':1},grant=(26,1),select=('d','r',1)),[26,1],'return',0,formation=['formed',1])
    add('zero-hit',doc(body,pool={'x':1,'z':0},grant=(26,1),select=('d','r',1)),[26,1],'return',0,formation=['canonical','natural-zero'])
    # Same subsequent price and ordinal rule: form zero then form tuple containing its later local.
    body=('r','let',('s','sub',local('a'),local('b')),form('t',local('v','d.r')))
    add('next-name-after-zero-miss',doc(body,pool={'x':1},grant=(30,3)),[30,3],'return',tup(0),formation=['formed',2])
    add('next-name-after-zero-hit',doc(body,pool={'x':1,'z':0},grant=(30,3)),[30,3],'return',tup(0),formation=['formed',1])
    # Same shape, nonempty payload and wrong tags separate constructor conditions.
    const=ruled([([pat('a',0)],lit('q','one')),([var('v')],lit('fallback','two'))])
    for name,x,index,out in [('empty-constructor',tag('a',0),0,1),('nonempty-constructor',tag('a',0,1),1,2),('different-ordinal',tag('a',1),1,2),('different-choice',tag('b',0),1,2)]:
        add(name,doc(call('r','f',[local('p')]),{'f':const},{'x':x,'one':1,'two':2},(4,0)),[4,0],'return',out,match=index)
    nested=ruled([([pat('a',0,pat('b',1,var('v')))],local('z','f.r0.v')),([var('v')],lit('fallback','two'))])
    for name,inner,index,val in [('nested-head',tag('b',1,4),0,4),('nested-head-different',tag('b',0,4),1,2)]:
        outer=tag('a',0,inner)
        add(name,doc(call('r','f',[local('p')]),{'f':nested},{'x':outer,'inner':inner,'four':4,'two':2},(4,0)),[4,0],'return',val,match=index)
    # Guard trial not E3. No additional fee for verdict/rejection.
    for label,truth,W,paid,end,state in [
        ('unpaid-test',YES,2,[2,0],'cut','unpaid'),
        ('cut-in-committed-test',YES,3,[3,0],'cut','cut-in-test'),
        ('rejected-condition',NO,4,[4,0],'guard-failure','reject'),
        ('accepted-then-unpaid-written',YES,4,[4,0],'cut','accept'),
        ('accepted-condition',YES,6,[6,0],'return','accept'),
        ('nontruth-unreached',7,3,[3,0],'cut','cut-in-test'),
        ('nontruth-completed',7,4,[4,0],'outside','outside')]:
        tests={'f':plain(local('p','f.p')),'g':plain(lit('r','v'))}
        d=doc(call('r','f',[local('p')],[('condition(1)','g',(0,))]),tests,{'x':1,'v':truth},(W,0))
        add(label,d,paid,end,1 if end=='return' else None,state)
    g=ruled([([pat('a',0)],lit('z','yes'))])
    d=doc(call('r','f',[local('p')],[('condition(1)','g',(0,))]),{'f':plain(local('p','f.p')),'g':g},{'x':1,'yes':YES},(3,0))
    add('test-unmatched',d,[3,0],'failure',state='test-failed')
    d=doc(call('r','f',[ana('a',local('subject'),'a',[(0,local('use','d.a.b0'))],lit('else','x'))]),{'f':plain(local('r','f.p'))},{'x':2},(4,0))
    add('bare-origin-call',d,[4,0],'return',NONE)
    # Nested propagated failure/cut and order: first check accepted then second cut.
    checks=[('membership(1)','g',(0,)),('condition(1)','g',(0,))]
    d=doc(call('r','f',[local('p')],checks),{'f':plain(local('p','f.p')),'g':plain(lit('r','yes'))},{'x':1,'yes':YES},(5,0))
    add('first-accept-second-test-cut',d,[5,0],'cut',state='cut-in-test')
    return rows
