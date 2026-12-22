"""Independent minimal paper controls, not emitted program documents."""

from audit_model import Replay, encode


def start(sites, pool, admitted, params, grant, selection, choice=None, call_args=()):
    main = {'read': ['local', 'main.x']}
    for i, v in enumerate(call_args): main['seed' + str(i)] = ['literal', v]
    main['start'] = ['call', 'f', ['read', *['seed' + str(i) for i in range(len(call_args))]]]
    return {'declarations': [] if choice is None else [choice],
            'pool': pool, 'builtin_pool': [], 'admissions': {'h': admitted}, 'offered': ['h'],
            'selection': selection, 'grant': dict(zip(('W','C'),grant)),
            'program': {'entry':'main', 'definitions': {
                'main': {'root':'start','parameters':['x'],'sites':main},
                'f': {'root':'select','parameters':params,'sites':sites},
            }}}


def tagged(n,kind,g):
    pool={'zero':0, 'stop':['case','line',2,0,'zero']}
    a='stop'
    for i in range(1,n+1):
        b='spine'+str(i)
        pool[b]=['case','line',2,1,a]
        a=b
    s={'sel':['local','f.s'],
       'select':['case_of','sel','line',[[0,'answer'],[1,'again']],None],
       'base':['local','f.select.b0'], 'next':['local','f.select.b1']}
    params=['s'];extra=()
    if kind=='swap':
        extra=('zero','one');pool['one']=1
        params+=['a','b'];del s['base']
        s.update({'ra':['local','f.a'],'rb':['local','f.b'],
                  'swap0':['local','f.b'],'swap1':['local','f.a'],
                  'answer':['tuple',['ra','rb']], 'again':['call','f',['next','swap0','swap1']]})
    elif kind=='tuple-continuation':
        s['select'][3][0][1]='base'
        s.update({'again':['tuple',['recur']], 'recur':['call','f',['next']]})
    else:
        s.update({'answer':['tuple',['base']], 'again':['call','f',['next']]})
    return start(s,pool,a,params,g,['f','again' if kind!='tuple-continuation' else 'recur',2],('line',2),extra)


def countdown(n,g):
    p={'zero':0,'one':1};a='zero' if n==0 else 'one' if n==1 else 'input'
    p[a]=n
    s={'left':['local','f.n'],'right':['literal','zero'],'cmp':['prim','compare',['left','right']],
       'select':['case_of','cmp','order',[[1,'answer']],'again'], 'zero':['literal','zero'],
       'answer':['tuple',['zero']], 'sub_left':['local','f.n'], 'sub_right':['literal','one'],
       'dec':['prim','sub',['sub_left','sub_right']], 'again':['call','f',['dec']]}
    return start(s,p,a,['n'],g,['f','again',2])


def closed(k,n):
    if k=='tagged': return (8+3*n,2),6+3*n,9+5*n,{'tuple':[0]}
    if k=='swap': return (13+5*n,3),9+5*n,12+7*n,{'tuple':[1,0] if n%2 else [0,1]}
    if k=='tuple-continuation':
        out=0
        for _ in range(n): out={'tuple':[out]}
        return (5+6*n,2*n),5+4*n,8+6*n,out
    assert k=='natural-else'
    w,c=33,4
    for i in range(1,n+1):
        a=i.bit_length(); p=(2*(a+3)).bit_length()
        w+=5+(a+1+4+4*p+(2 if a==1 else 0))+(2*a+1+4*p+2*(a+1))
        c+=2+max(1,(i-1).bit_length())
    return (w,c),8+7*n,11+9*n,{'tuple':[0]}


def control(k,n):
    g,paid,records,ans=closed(k,n)
    doc=countdown(n,g) if k=='natural-else' else tagged(n,k,g)
    full=Replay(doc).run()
    old=Replay(doc,'let-only').run()
    assert (full['used'],full['paid'],full['modeled_records'],full['answer'])==(list(g),paid,records,ans), (k,n)
    assert old['peak']==n+2, (k,n,old['peak'])
    assert full['peak']==(n+2 if k=='tuple-continuation' else 2), (k,n,full['peak'])
    assert [full[x] for x in ('used','answer','sample','modeled_records')]==[old[x] for x in ('used','answer','sample','modeled_records')]
    capped=Replay(doc,'let-only',frame_limit=64).run()
    assert (capped['status']=='CAPPED')==(n>=63), (k,n,capped)
    shadow=Replay(doc,'all-self').run()
    assert shadow['peak']==2, (k,n,shadow['peak'])
    if n>=2:
        visits=Replay(doc,mutation='reset-visits').run()
        assert full['sample']['debit']==[1,0] and visits['sample']=={'debit':[0,0],'available':[0,0]}, (k,n)
        assert visits['answer']==full['answer'] and visits['used']==full['used']
    if k=='swap' and n%2:
        overwrite=Replay(doc,mutation='argument-overwrite').run()
        assert overwrite['answer']=={'tuple':[1,1]} and overwrite['used']==list(g), (k,n)
    for j,p in enumerate(('work','construction')):
        fuel=tuple(x-(i==j) for i,x in enumerate(g))
        z={**doc,'grant':dict(zip(('W','C'),fuel))}
        cut=Replay(z).run()
        # In the non-tail control the unwinding finishes at the wrapper-most tuple.
        site='again' if k=='tuple-continuation' else 'answer'
        assert cut['status']=='allowance-stop' and cut['cut']['phase']==p, (k,n,p,cut)
        assert cut['cut']['site']==['f',site] and cut['paid']==paid-1, (k,n,p)
    label={'kind':k,'n':n,'hand':[list(g),paid,records],'branch_last':full,
           'let_only':old,'let_only_64_status':capped['status'],
           'deliberate_overpermissive_frame_metric':shadow['peak']}
    return label


if __name__=='__main__':
    for k,ns in [('tagged',(1,2,62,63)),('swap',(1,2,63)),('natural-else',(1,2,63)),('tuple-continuation',(1,2,63))]:
        for n in ns:print(encode(control(k,n)))
