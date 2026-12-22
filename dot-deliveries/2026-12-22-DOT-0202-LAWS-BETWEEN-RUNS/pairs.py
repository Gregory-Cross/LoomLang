"""Frozen deterministic generated starts and metamorphic relations. Standard library only."""
import copy,hashlib,json,random
from evaluator import run,bits,h
N=1000
LAWS=[
('L01','larger completed grant'),('L02','exact completed expenditure'),('L03','one less work'),('L04','one less construction'),('L05','alpha definition/site/binder'),('L06','choice-name bijection'),('L07','reverse object-member order'),('L08','unused declared choice'),('L09','new irrelevant natural'),('L10','unrooted compound'),('L11','unreached plain definition'),('L12','wrap result in let/read'),('L13','wrap result in identity call'),('L14','replace computation by observed literal'),('L15','ordinary versus linked-exact'),('L16','common-form profile exchange'),('L17','separate repeated primitive occurrence'),('L18','Compare exchange'),('L19','Add exchange'),('L20','schedule prefix'),('L21','append repeated field'),('L22','preseed computed natural'),('L23','rename catalogue labels'),('L24','append unreachable matched rule'),('L25','length after adding repeated field'),('L26','get after permuting fields')]
def raw(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def digest(x):return hashlib.sha256(raw(x)).hexdigest()
def gr(d):return [d['grant']['W'],d['grant']['C']]
def grant(d,p):d['grant']={'W':p[0],'C':p[1]}
def e(d):return d['program']['definitions']['d']
def mk(seed,force=None,common=False):
    r=random.Random(202612220200+seed)
    x=r.randrange(0,64);y=x if seed%7==0 else r.randrange(0,64);z=r.randrange(0,64)
    p={}; 
    def nat(v):
        k='v'+str(v);p[k]=v;return k
    xn,yn,zn=map(nat,(x,y,z))
    p['empty']=['tuple',[]];p['none']=['case','option',2,0,'empty']
    d={'batch':'E3','start':'generated-'+str(seed),'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3a-pair' if common or seed%2==0 else 'a3b-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'program':{'entry':'d','definitions':{}},'pool':p,'admissions':{'h0':xn},'offered':['h0'],'grant':{'W':100000,'C':10000},'declarations':[['a',2],['b',2]],'selection':['d','entry',1],'builtin_pool':['empty','none']}
    sites={};defs=d['program']['definitions'];defs['d']={'parameters':['p'],'root':'n0','sites':sites}
    def leaf(id,k):sites[id]=['literal',k]
    def local(id):sites[id]=['local','d.p']
    shape=force if force is not None else seed%(13 if common or d['context']['descriptors']['profile']=='a3a-pair' else 17)
    if shape==0:local('n0')
    elif shape==1:leaf('n0',yn)
    elif shape in (2,3,4,17,18):
        op={2:'add',3:'sub',4:'compare',17:'add',18:'compare'}[shape];sites['n0']=['prim',op,['l','r']];local('l');leaf('r',yn)
    elif shape==5:sites['n0']=['tuple',['l','r','c']];local('l');leaf('r',yn);sites['c']=['case','a',seed%2,'v'];leaf('v',zn)
    elif shape==6:sites['n0']=['case','a',seed%2,'l'];local('l')
    elif shape in (7,8,9):
        sites['n0']=['length','t'] if shape==7 else ['get','t','i']
        sites['t']=['tuple',['l','r','s']];local('l');leaf('r',yn);local('s')
        if shape!=7:leaf('i',nat(seed%3 if shape==8 else 3+seed%10))
    elif shape==10:
        sites['n0']=['let','l','ret'];leaf('l',yn);sites['ret']=['local','d.n0']
    elif shape==11:
        sites['n0']=['call','f',['l','r']];local('l');leaf('r',yn)
        defs['f']={'parameters':['p','q'],'root':'f0','sites':{'f0':['tuple',['x','y']],'x':['local','f.p'],'y':['local','f.q']}}
    elif shape==12:
        sites['n0']=['prim',['add','sub','compare'][seed%3],['l','r']];sites['l']=['case','a',0,'j'];leaf('j',zn);local('r')
    elif shape==13:
        sites['n0']=['case_of','l','a',[[0,'ret']],'else'];sites['l']=['case','a',seed%2,'j'];leaf('j',yn);sites['ret']=['local','d.n0.b0'];local('else')
    elif shape in (14,15):
        sites['n0']=['call','f',['l']];local('l')
        rule={'patterns':[['var','v']] if shape==14 else [['con','a',0,[]]],'body':'ret'}
        defs['f']={'parameters':['p'],'rules':[rule],'sites':{'ret':['local','f.r0.v'] if shape==14 else ['literal',yn]}}
    elif shape==16:
        sites['n0']=['case_of','l','a',[[0,'ret']],'else'];local('l');sites['ret']=['local','d.n0.b0'];leaf('else',yn)
    elif shape==19:
        sites['n0']=['prim',['add','sub','compare'][seed%3],['l','l']];local('l')
    elif shape==20:
        sites['n0']=['tuple',['l','r']];sites['l']=['case','a',0,'j'];leaf('j',yn);local('r')
    elif shape==21:
        sites['n0']=['tuple',['l','r']];local('l');local('r')
    else:raise AssertionError(shape)
    return d
def mapped(o,m):
    if isinstance(o,list):return [mapped(x,m) for x in o]
    if isinstance(o,dict):return {m.get(k,k):mapped(v,m) for k,v in o.items()}
    return m.get(o,o) if isinstance(o,str) else o
def reverse_maps(x):
    return {k:reverse_maps(v) for k,v in reversed(list(x.items()))} if isinstance(x,dict) else [reverse_maps(v) for v in x] if isinstance(x,list) else x
def core(o):return {k:o[k] for k in ('terminal','events','timeline','paid')}
def delta_sample(a,b,da):
    return a is not None and b is not None and a[0]==b[0] and [a[1][i]+da[i] for i in range(2)]==b[1]
def val(o):return o['terminal'].get('value')
def ret(o):return o['terminal']['kind']=='return'
def complete(o):return o['terminal']['kind'] in ('return','failure')
def sumdebits(es):return [sum(x['debit'][i] for x in es) for i in range(2)]
def pred_sample(d,o):
    es=[r for r in o['events'] if r['site']==d['selection']]
    if es:return [es[0]['debit'],[gr(d)[i]-es[0]['prefix'][i] for i in range(2)]]
    return [[0,0],[gr(d)[i]-o['paid'][i] for i in range(2)]]
def caseh(v):return bits(v) if type(v) is int else 1
def pair(l,i,mut=0):
    n=int(l[1:]);seed=i+1000*n
    force={17:19,18:18,19:17,21:5 if i%2 else 21,22:17,24:14,25:7,26:8}.get(n)
    d=mk(seed,force,common=n in (12,13,14,16))
    if n==24:d['context']['descriptors']['profile']='a3b-pair'
    if n==6: # ensure a dynamic choice occurrence or argument in every base, and reverse sort from a to zz
        d=mk(seed,6)
    if n==5:d=mk(seed,seed%13)
    if n in (23,15):d['selection']=['d','n0',1] if e(d)['sites']['n0'][0] not in ('let','case_of') else ['d','entry',1]
    if n in (21,25):
        # one extra separately evaluated local: copied natural field contributes bits(x)
        pass
    a=run(d,mut=mut);b=copy.deepcopy(d);o2='linked-exact';inv=None;info={}
    # condition: exclude CAPPED/outside, only healthy completed runs for adaptive transformations.
    if not complete(a):return d,b,'linked-exact',a,a,False,False,'not completed'
    if n==1:grant(b,[gr(d)[0]+11+(i%97),gr(d)[1]+3])
    elif n==2:grant(b,a['paid'])
    elif n in (3,4):
        j=n-3
        if a['paid'][j]==0:return d,b,o2,a,a,False,False,'zero axis total'
        g=list(a['paid']);g[j]-=1;grant(b,g)
    elif n==5:
        # construct consistent maps on definition names, occurrence names, binder names and references,
        # but not operation names, context labels or declaration names. All cases generated use plain defs.
        mp={}
        for fn,df in d['program']['definitions'].items():
            mp[fn]='z'+fn
            for p in df['parameters']:mp[p]='k'+p
            for s in df['sites']:mp[s]='z'+s
        # names and binder prefixes on local nodes; no scope change
        for fn,df in d['program']['definitions'].items():
            for node in df['sites'].values():
                if node[0]=='local':
                    old=node[1];f,part=old.split('.')
                    mp[old]=mp[f]+'.'+mp[part]
        b['program']=mapped(b['program'],mp);b['selection']=[mp.get(x,x) if isinstance(x,str) else x for x in b['selection']]
        inv={v:k for k,v in mp.items()}
    elif n==6:
        b=mapped(b,{'a':'zz'});inv={'zz':'a'}
    elif n==7:b=reverse_maps(b)
    elif n==8:b['declarations'].append(['A-unused',1])
    elif n==9:b['pool']['unused-nat']=2**20+i  # greater than any generated arithmetic/length output
    elif n==10:
        # only a compound added, not rooted. Same contents as a possible formation is intentional.
        b['pool']['unused-tuple']=['tuple',[d['admissions']['h0']]]
    elif n==11:b['program']['definitions']['unused']={'parameters':['p'],'root':'s','sites':{'s':['local','unused.p']}}
    elif n==12:
        if not ret(a):return d,b,o2,a,a,False,False,'non-return'
        df=e(b);df['root']='outerlet';df['sites']['outerlet']=['let','n0','outread'];df['sites']['outread']=['local','d.outerlet']
    elif n==13:
        if not ret(a):return d,b,o2,a,a,False,False,'non-return'
        df=e(b);df['root']='outercall';df['sites']['outercall']=['call','identity',['n0']];b['program']['definitions']['identity']={'parameters':['arg'],'root':'idread','sites':{'idread':['local','identity.arg']}}
    elif n==14:
        if not ret(a) or type(val(a)) is not int:return d,b,o2,a,a,False,False,'non-natural return'
        v=val(a);label=next((k for k,x in b['pool'].items() if type(x) is int and x==v),None)
        if label is None:label='observed';b['pool'][label]=v
        b['program']['definitions']={'d':{'parameters':['p'],'root':'n0','sites':{'n0':['literal',label]}}};b['selection']=['d','entry',1]
    elif n==15:o2='ordinary'
    elif n==16:b['context']['descriptors']['profile']='a3b-pair' if d['context']['descriptors']['profile']=='a3a-pair' else 'a3a-pair'
    elif n==17:
        df=e(b);df['sites']['r']=['local','d.p'];df['sites']['n0'][2][1]='r'
    elif n in (18,19):
        df=e(b);df['sites']['n0'][2].reverse()
    elif n==20:
        k=a['events'][i%len(a['events'])]['site'];phase=('before-quote','hold','commit')[i%3]
        b['context']['schedule']={'selection':k,'after':phase,'cause':'desk-stop'}
        info={'site':k,'phase':phase}
    elif n==21:
        e(b)['sites']['n0'][1].append('extra');e(b)['sites']['extra']=['local','d.p']
    elif n==22:
        if not ret(a) or type(val(a)) is not int or val(a) in [v for v in d['pool'].values() if type(v) is int]:return d,b,o2,a,a,False,False,'result already seeded'
        b['pool']['seeded-result']=val(a)
    elif n==23:
        mp={k:'z'+k for k in d['pool']};b['pool']=mapped(b['pool'],mp);b['admissions']=mapped(b['admissions'],mp);b['builtin_pool']=mapped(b['builtin_pool'],mp)
        for f in b['program']['definitions'].values():
            for node in f['sites'].values():
                if node[0]=='literal':node[1]=mp[node[1]]
        inv={v:k for k,v in mp.items()}
    elif n==24:
        f=b['program']['definitions']['f'];f['rules'].append({'patterns':[['var','v']],'body':'dead'});f['sites']['dead']=['literal',next(k for k in b['pool'] if type(b['pool'][k]) is int and b['pool'][k]!=b['pool'][d['admissions']['h0']])] if any(type(v) is int and v!=d['pool'][d['admissions']['h0']] for v in b['pool'].values()) else ['tuple',[]]
    elif n==25:
        e(b)['sites']['t'][1].append('extra');e(b)['sites']['extra']=['local','d.p']
    elif n==26:
        # inside index i; swap two of three fields then remap index to preserve selected field position
        ix=d['pool'][e(d)['sites']['i'][1]];rev=2-ix;e(b)['sites']['t'][1].reverse();label='v'+str(rev);b['pool'].setdefault(label,rev);e(b)['sites']['i']=['literal',label]
    c=run(b,o2,mut);ok=False
    if n in (1,2):ok=core(a)==core(c) and delta_sample(a['sample'],c['sample'],[gr(b)[j]-gr(d)[j] for j in range(2)])
    elif n in (3,4):
        j=n-3;k=max(k for k,r in enumerate(a['events']) if r['debit'][j]>0);expected=a['events'][k];t=c['terminal']
        ok=t['kind']=='cut' and t.get('axis')==('W','C')[j] and t.get('site')==expected['site'] and c['events']==a['events'][:k] and c['paid']==sumdebits(a['events'][:k])
    elif n in (5,6,23):
        z=mapped(c,inv);ok=core(a)==core(z) and a['sample']==z['sample']
        if n==23 and 0 in [v for v in d['pool'].values() if type(v) is int]:ok=ok and all(r['result']!=['pool','v0'] for r in a['events'])
    elif n in (7,8,9,10,11,16,24):ok=core(a)==core(c) and a['sample']==c['sample']
    elif n==12:ok=val(a)==val(c) and a['terminal']['name']==c['terminal'].get('name') and c['events'][:-1]==a['events'] and c['events'][-1]['row']=='local' and c['paid']==[a['paid'][0]+1,a['paid'][1]]
    elif n==13:ok=val(a)==val(c) and a['terminal']['name']==c['terminal'].get('name') and c['events'][:-2]==a['events'] and [r['row'] for r in c['events'][-2:]]==['call','local'] and c['paid']==[a['paid'][0]+2,a['paid'][1]]
    elif n==14:ok=val(a)==val(c) and c['paid']==[2,0] and [r['row'] for r in c['events']]==['entry','literal']
    elif n==15:ok=core(a)==core(c) and c['sample'] is None and a['sample']==pred_sample(d,a)
    elif n==17:
        aa=a['events'];cc=copy.deepcopy(c['events'])
        if len(cc)==4:cc[2]['site']=['d','l',2]
        ok=len(aa)==4 and aa[1]['site']==['d','l',1] and aa[2]['site']==['d','l',2] and aa==cc and a['paid']==c['paid'] and a['terminal']==c['terminal']
    elif n==18:
        va,vb=val(a),val(c);ok=va[:2]==['case','order'] and vb[:2]==['case','order'] and va[2]+vb[2]==2 and a['paid']==c['paid']
    elif n==19:ok=val(a)==val(c) and a['paid']==c['paid']
    elif n==20:
        k=next(k for k,r in enumerate(a['events']) if r['site']==info['site']);incl=1 if info['phase']=='commit' else 0;want=a['events'][:k+incl]
        ok=c['terminal'].get('kind')=='host' and c['terminal'].get('phase')==info['phase'] and c['terminal'].get('site')==info['site'] and c['events']==want and c['paid']==sumdebits(want) and c['sample']==pred_sample(b,c)
    elif n==21:
        v=d['pool'][d['admissions']['h0']];ok=val(c)==val(a)+[v] and c['paid']==[a['paid'][0]+bits(v)+2,a['paid'][1]+1]
    elif n==22:
        ok=val(a)==val(c) and a['paid']==c['paid'] and a['events'][:-1]==c['events'][:-1] and a['events'][-1]['interned'] is False and c['events'][-1]['interned'] is True and c['terminal']['name']==['pool','seeded-result']
    elif n==25:ok=val(c)==val(a)+1
    elif n==26:ok=val(a)==val(c)
    return d,b,o2,a,c,True,ok,None
