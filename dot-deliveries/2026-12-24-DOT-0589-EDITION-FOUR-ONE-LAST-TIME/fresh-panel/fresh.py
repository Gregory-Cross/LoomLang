"""Frozen fresh public math/evaluator corpus. No dependence on either evaluator."""
import hashlib,json,random
from collections import Counter
OPS=('add','sub','compare','mul','divmod','shl','shr','and','or','xor')
OBS=('ordinary','linked-exact')
def enc(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
def basic(pool,sites,root,grant=(20000,1500),defs=None,schedule='no-external-interruption',sel=None,choice=None,built=None):
    entry={'parameters':['p'],'root':root,'sites':sites}
    return {'batch':'dot589','start':'pending','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':schedule,'scope':'serial-root'},'pool':pool,'admissions':{'h':'x'},'offered':['h'],'builtin_pool':built or [],'grant':dict(zip(('W','C'),grant)),'declarations':choice or [],'program':{'entry':'d','definitions':{'d':entry,**(defs or {})}},'selection':sel or ['d',root,1]}
def opdoc(op,x,y,arm,grant=(20000,1500)):
    pool={'x':x};sites={'a':['local','d.p']}
    choice=[]
    if arm=='wrong-left':
        pool={'e':['tuple',[]],'x':['tuple',['e']]}
        if y==0:pool['y']=0
        else:pool['y']=y
        sites['b']=['literal','y']
    elif arm=='wrong-right':
        pool['e']=['tuple',[]];pool['t']=['case','leaf',1,0,'e'];choice=[['leaf',1]]
        sites['b']=['literal','t']
    elif arm=='shared':
        sites['r']=['prim',op,['a','a']]
        return basic(pool,sites,'r',grant)
    else:
        label='x' if x==y else 'y'
        if label=='y':pool[label]=y
        sites['b']=['literal',label]
    sites['r']=['prim',op,['a','b']]
    return basic(pool,sites,'r',grant,choice=choice)
def structured(kind,z,arm):
    pool={'x':z,'e':['tuple',[]],'leaf':['case','leaf',1,0,'e']}
    # all roots/parameters/children follow exact page syntax
    f={'parameters':['q'],'root':'u','sites':{'u':['local','f.q']}}
    if kind=='call-chain':
        g={'parameters':['q'],'root':'r','sites':{'r':['call','f',['a']],'a':['local','g.q']}}
        return basic(pool,{'r':['call','g',['a']],'a':['local','d.p']},'r',defs={'f':f,'g':g},choice=[['leaf',1]])
    if kind=='let':
        return basic(pool,{'r':['let','a','b'],'a':['call','f',['p1']],'p1':['local','d.p'],'b':['tuple',['c','d1']],'c':['local','d.r'],'d1':['local','d.r']},'r',defs={'f':f},choice=[['leaf',1]])
    if kind=='analysis-tail':
        return basic(pool,{'r':['case_of','l','leaf',[[0,'u']],None],'l':['literal','leaf'],'u':['call','f',['a']],'a':['local','d.p']},'r',defs={'f':f},choice=[['leaf',1]])
    if kind=='matched':
        f={'parameters':['q'],'rules':[{'patterns':[['con','leaf',0,[]]],'body':'u'},{'patterns':[['var','entry']],'body':'v'}],'sites':{'u':['literal','x'],'v':['local','f.r1.entry']}}
        return basic(pool,{'r':['call','f',['a']],'a':['literal','leaf' if arm%2 else 'x']},'r',defs={'f':f},choice=[['leaf',1]])
    if kind=='unmatched':
        f={'parameters':['q'],'rules':[{'patterns':[['con','leaf',0,[]]],'body':'u'}],'sites':{'u':['literal','x']}}
        return basic(pool,{'r':['prim','add',['c','a']],'c':['call','f',['l']],'l':['local','d.p'],'a':['literal','x']},'r',defs={'f':f},choice=[['leaf',1]])
    if kind=='get-length':
        pool['t']=['tuple',['x','x','e']];idx=0 if z!=0 else 1;pool['i']=idx
        return basic(pool,{'r':['length','a'],'a':['get','t','i'],'t':['literal','t'],'i':['literal','i']},'r',choice=[['leaf',1]])
    raise ValueError(kind)
def starts():
    rng=random.Random(58920261224)
    for i in range(600):
        op=OPS[i%10];j=i//10
        arm=('natural','shared','wrong-left','wrong-right','natural','natural')[j%6]
        x=0 if j%13==0 else rng.getrandbits(1+(j%64))
        y=0 if j%11==0 else rng.getrandbits(1+((2*j)%64))
        if op=='shl':
            # Keep all formed results small, including shared operand
            if arm=='shared':x=rng.randrange(0,8)
            elif x!=0:y=rng.randrange(0,8)
        grant=(20000,1500) if j%4==0 else (0,1500) if j%4==1 else (rng.randrange(1,170),1500) if j%4==2 else (20000,rng.randrange(0,20))
        d=opdoc(op,x,y,arm,grant)
        yield 'draw-'+op+'-'+arm,d
    KINDS=('call-chain','let','analysis-tail','matched','unmatched','get-length')
    for i in range(120):
        kind=KINDS[i%6]
        d=structured(kind,9+rng.randrange(64),i//6)
        if (i//6)%4==1:d['grant']['W']=rng.randrange(0,20)
        elif (i//6)%4==2:d['grant']['C']=rng.randrange(0,5)
        yield 'whole-'+kind,d
    for i in range(60):
        op=OPS[i%10];j=i//10
        d=opdoc(op,7,2,'natural')
        phase=('before-quote','hold','commit')[j%3];visit=1 if j<3 else 2
        d['context']['schedule']={'selection':['d','r',visit],'after':phase,'cause':'frozen scheduled'}
        yield 'schedule-'+phase+('-unreached' if visit==2 else ''),d
    for kind in ('call-chain','analysis-tail','matched','unmatched'):
        for phase in ('before-quote','hold','commit'):
            d=structured(kind,7,0)
            site='c' if kind=='unmatched' else 'u' if kind=='analysis-tail' else 'r'
            d['context']['schedule']={'selection':['d',site,1],'after':phase,'cause':'frozen scheduled'}
            yield 'schedule-'+kind+'-'+phase,d
    # Every W,C integer pair in these small rectangles: complete body price
    # is below the upper edge by source tariff calculation, not observed output.
    for op,Wmax,Cmax in [('add',50,4),('sub',50,4),('compare',50,4),('mul',80,4),('divmod',130,8),('shl',80,8),('shr',80,4),('and',80,4),('or',80,4),('xor',80,4)]:
        for w in range(Wmax+1):
            for c in range(Cmax+1):
                d=opdoc(op,1,1,'natural',(w,c))
                yield 'cuts-'+op,d
    # Hand canonical names: empty, zero, none used by builtin_pool or dead literal,
    # shared site vs separately written equal local and ordered late-call stops.
    for i in range(4):
        pool={'x':9,'z':0,'e':['tuple',[]],'n':['case','option',2,0,'e']}
        f={'parameters':['q'],'root':'r','sites':{'r':['literal','n' if i%2 else 'e']}}
        d=basic(pool,{'r':['prim','divmod',['a','b']],'a':['local','d.p'],'b':['literal','z']},'r',defs={'unused':f},built=['n','n'] if i>1 else [])
        yield 'hand-naming',d

def named():
    for i,(k,d) in enumerate(starts()):
        d['start']=f's{i:05d}'
        yield i,k,d
if __name__=='__main__':
    counts=Counter();h=hashlib.sha256()
    for i,k,d in named():
        h.update(enc(d)+b'\n');counts[k]+=1
    print('sha256',h.hexdigest(),'documents',sum(counts.values()),'offers',2*sum(counts.values()))
    for k,n in sorted(counts.items()):print(k,n)
