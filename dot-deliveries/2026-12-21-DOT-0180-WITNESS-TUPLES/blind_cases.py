"""Phase-1 hand bills, authored without the frozen inputs or outputs."""
import json
from evaluator_v0 import evaluate

def start(sites, W, C, *, p=2, pool=None, label='BLIND', profile='a2-pair',
          sel='n0', visit=1, extra_defs=None):
    catalogue={'input':p, **(pool or {})}
    definitions={'d0':{'parameters':['x'],'root':'n0','sites':sites},
                 **(extra_defs or {})}
    return {'batch':'DESK', 'start':label, 'context':{'program':label,
            'export':'b','scope':'serial-root','schedule':'no-external-interruption',
            'descriptors':{'profile':profile}},
            'pool':catalogue,'offered':['h'],'admissions':{'h':'input'},
            'grant':{'W':W,'C':C},'declarations':{},'selection':['d0',sel,visit],
            'program':{'entry':'d0','definitions':definitions}}

def hand():
    none={'none':[]}
    deduced=[]
    def put(key, d, result, paid, balance, selected, *, stop=None, at=None, route=None,
            formed=None, note=''):
        d['start']=key; d['context']['program']=key
        pred={'class':'run','public':{'result':result} if stop is None else {'stop':stop},
              'paid':paid,'available':balance,
              'first_stop':None if at is None else ('d0',at,1,1)}
        pred['public']['sample']=selected
        if route is not None:
            pred['last_route']=route
        if formed is not None:
            pred['formed']=formed
        deduced.append({'id':key,'bill':note,'start':d,'expected':pred})
    e={'n0':['tuple',[]]}
    distinct={'n0':['tuple',['n1','n2']], 'n1':['local','d0.x'],'n2':['literal','five']}
    repeated={**distinct,'n2':['local','d0.x']}
    get={'n0':['get','n1','n2'],'n1':['local','d0.x'],'n2':['literal','index']}
    ln={'n0':['length','n1'],'n1':['local','d0.x']}
    ar={'n0':['add','n1','n2'],'n1':['local','d0.x'],'n2':['literal','five']}
    later={'n0':['tuple',['n1','n2','n3']], 'n1':['tuple',[]],
           'n2':['literal','five'],'n3':['literal','five']}
    put('unseeded-empty',start(e,2,1,profile='a2-tuple-pair'),[],2,(0,0),((1,1),(0,0)),
        formed=1,note='Top (1,0) then arity 0 (1,1), no rooted empty in A2a.')
    put('builtin-empty',start(e,2,1),[],2,(0,0),((1,1),(0,0)),formed=0,
        note='Same paid quote in A2b, but installed empty already names content.')
    put('unreached-root',start(e,0,1),None,0,(0,1),((0,0),(0,1)),stop='work',
        at='[entry]',note='Top fails before selected root; zero purchased debit.')
    for k,W,C,st in [('ordered-pair',11,3,None),('both-short',10,2,'work'),
                    ('pair-C-short',11,2,'construction')]:
        paid=4 if st is None else 3
        remaining=(0,0) if st is None else (W-3,C)
        debit=(8,3) if st is None else (0,0)
        put(k,start(distinct,W,C,pool={'five':5}),[2,5],paid,remaining,(debit,remaining),
            stop=st,at='n0' if st else None,note='Three (1,0); pair h=2+3; quote (8,3).')
    put('repeat-pays',start(repeated,10,3),[2,2],4,(0,0),((7,3),(0,0)),
        note='Both written reads pay; two slots and two equal contributions, quote (7,3).')
    cat={'two':2,'five':5}
    for k,i,a,W,result,route in [
        ('slot-one',1,['tuple',['two','five']],6,5,'inside'),
        ('slot-boundary',2,['tuple',['two','five']],7,none,'outside'),
        ('zero-arity-get',1,['tuple',[]],6,none,'outside'),
        ('wrong-kind-get',1,2,7,none,'wrong-kind')]:
        p=cat if not isinstance(a,int) else {'five':5}
        if i==2:
            c={'index':i,'five':5}
            c['two']=2
            # Unique catalogue names: name the existing natural 2 in the site.
            c.pop('index')
            gl={**get,'n2':['literal','two']}
        else:
            c={**p,'index':i}
            gl=get
        put(k,start(gl,W,0,p=a,pool=c),result,4,(0,0),((W-3,0),(0,0)),route=route,
            note='Three reads/entry work plus h(t)+h(i)+1; construction zero.')
    put('length-two',start(ln,5,2,p=['tuple',['two','five']],pool=cat),
        2,3,(0,0),((3,2),(0,0)),formed=0,
        note='Existing natural 2 still costs (3,2); entry and read (2,0).')
    put('length-empty',start(ln,4,1,p=['tuple',[]]),0,3,(0,0),((2,1),(0,0)),formed=1,
        note='Zero uses one digit. Tuple length uses arity header, not slots.')
    put('add-measured',start(ar,36,3,pool={'five':5}),7,4,(0,0),((33,3),(0,0)),
        note='Widths (2,3), p=4, q=(2+3+4+16+8,3).')
    put('sub-truncated',start({**ar,'n0':['sub','n1','n2']},34,1,pool={'five':5}),
        0,4,(0,0),((31,1),(0,0)),note='Same headers except R=a=2; result zero and c=1.')
    put('keep-earlier-sample',start(later,3,1,pool={'five':5},sel='n1'),
        None,3,(0,0),((1,1),(1,0)),stop='work',at='n3',
        note='Top and n1 pay; n2 pays from remaining (1,0); n3 cuts. Purchased n1 stays.')
    return deduced

def canonical(x):
    return json.loads(json.dumps(x))

def main():
    controls=hand()
    for c in controls:
        d=c['start']
        got=evaluate(d,'linked-exact')
        exp=c['expected']
        for k in exp.keys()-{'last_route'}:
            assert canonical(got[k])==canonical(exp[k]),(c['id'],k,got.get(k),exp[k])
        if 'last_route' in exp:
            assert got['events'][-1]['route']==exp['last_route']
        a=evaluate(d,'ordinary')
        assert a['public']=={k:v for k,v in exp['public'].items() if k!='sample'}
    print(json.dumps(controls,indent=2,ensure_ascii=False,sort_keys=True))

if __name__=='__main__':
    main()
