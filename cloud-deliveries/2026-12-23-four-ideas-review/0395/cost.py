"""What the sign costs: a signed operation against the bare natural operation on the same
magnitudes, in the same envelope; split by the kind of paid event. And a fair comparison of
the two divisions: the primary one with and without its product by weight one."""
import sys,copy,random
from harness import *
L=lib('LIBRARY.json');M=lib('OFFSET-LIBRARY.json');R=random.Random(7)
PRIM={'add':'add','sub':'sub','mul':'mul','cmp':'compare','div':'divmod'}
KER=('add','sub','mul','divmod','compare')
def split(lb,op,x,y):
    """events by definition and site: guard / calls / reads / forming+get / arithmetic"""
    doc=document(lb,op,(Z(x),Z(y))); ds=doc['program']['definitions']; b=json.dumps(doc).encode()
    p=subprocess.run([EXE['a4-pair'],'R/s','ordinary','program-stdin',str(len(b))],input=b,capture_output=True,preexec_fn=lim)
    guard=set()
    for d in ds:
        if d.startswith('z_'): guard|={(d,None)}
        for s,v in ds[d].get('sites',{}).items():
            if v[:2]==['prim','compare']:
                c=ds[d]['sites'][v[2][0]]
                if c[:2]==['call','z_isint']: guard|={(d,s),(d,v[2][0]),(d,v[2][1]),(d,c[2][0])}
    o=dict(envelope=0,guard=0,calls=0,reads=0,forming=0,arithmetic=0); W=C=0
    for l in p.stdout.splitlines()[:-1]:
        e=json.loads(l)
        if e.get('kind')!='private-event': continue
        w,c=e['event_debit'];W+=w;C+=c;d,s,k=e['definition'],e['occurrence'],e['event']
        q='guard' if (d,None) in guard or (d,s) in guard else 'envelope' if d=='main' and k!='call' else 'calls' if k=='call' else 'reads' if k in('local','literal') else 'arithmetic' if k in KER else 'forming'
        o[q]+=w
    assert sum(o.values())==W
    return W,C,o
def direct(lb):
    """primary division with ladder(n,d,1) replaced by the bare divmod(n,d)"""
    x=copy.deepcopy(lb); s=x['program']['definitions']['div']['sites']
    for k in list(s):
        if k in s and s[k][:2]==['call','ladder']: n,d,w=s[k][2]; s[k]=['prim','divmod',[n,d]]; del s[w]
    return x
def payload(lb):
    """offset division that hands on the stored payload v = D-1 of a negative divisor"""
    x=copy.deepcopy(lb); ds=x['program']['definitions']; s=ds['div_offset']['sites']
    for k,v in list(s.items()):
        if k in s and v[:2]==['call','offset_b1']: a=s[v[2][1]]; assert a[:2]==['prim','add']; old=v[2][1]; v[2][1]=a[2][0]; del s[old],s[a[2][1]]
    for n in('offset01','offset11'):
        s=ds[n]['sites']
        for k,v in list(s.items()):
            if v[:2]==['prim','divmod']: d=v[2][1]; s['one']=['literal','one'];s['plus']=['prim','add',[d,'one']]; v[2][1]='plus'
        for k,v in list(s.items()):
            if k in s and v[:2]==['prim','sub'] and s[v[2][0]][:2]==['prim','sub']:
                i=v[2][0]; v[2][0]=s[i][2][0]; del s[s[i][2][1]],s[i]
    return x
def main(which):
    if which=='sign':
        print('op digits signs | signed W,C | bare W,C | extra W: guard calls reads forming arithmetic')
        for op in PRIM:
            for w in(3,64,128):
                x=(1<<w)-1; y=(1<<(w-1))+1 if op!='div' else (1<<max(1,w//2))+1
                bw=run(L,'prim:'+PRIM[op],(x,y))
                for n,(p,q) in zip(('++','+-','-+','--'),((1,1),(1,-1),(-1,1),(-1,-1))):
                    W,C,o=split(L,op,p*x,q*y); core=bw[1]-o['envelope']
                    e=dict(o); e['arithmetic']-=core
                    assert W-bw[1]==e['guard']+e['calls']+e['reads']+e['forming']+e['arithmetic']
                    print('%s %d %s | %d,%d | %d,%d | %d: %d %d %d %d %d'%(op,w,n,W,C,bw[1],bw[2],W-bw[1],e['guard'],e['calls'],e['reads'],e['forming'],e['arithmetic']))
        a=split(L,'mul',7,-5);b=split(L,'mul',7,5); print('PLANT same split asked of the other sign ->','CAUGHT' if a!=b else 'MISSED')
    if which=='offset':
        V=[('primary',L,'div'),('primary-direct',direct(L),'div'),('offset',M,'div_offset'),('offset-payload',payload(M),'div_offset')]
        t={n:Tally() for n,_,_ in V}
        def row(a,b):
            r=[]
            for n,lb,op in V:
                g=run(lb,op,(Z(a),Z(b))); t[n].see((a,b),g[0],text(tuple(map(Z,euclid(a,b))))); r.append(g[1:])
            return r
        print('W,C in the order',[v[0] for v in V])
        for a,b in((7,3),(7,-3),(-7,3),(-7,-3),(-6,3),(-6,-3)): print((a,b),row(a,b))
        for w in(16,32,64,128):
            x,y=(1<<w)-1,(1<<(w-1))+1; h=(1<<w//2)+1
            for n,a,b in(('NP',-x,y),('NN',-x,-y),('NP half divisor',-x,h),('NN half divisor',-x,-h),('-1 by wide',-1,x),('-1 by -wide',-1,-x),('exact -b/b',-x,x)): print(w,n,row(a,b))
        c={}
        for a in range(-12,13):
            for b in range(-12,13):
                r=row(a,b)
                k=('a<0' if a<0 else 'a>=0'); z=c.setdefault(k,[0,0,0,0]); z[0]+=1
                z[1]+=r[2][0]<r[0][0]; z[2]+=r[2][0]<r[1][0]; z[3]+=r[2][0]==r[1][0]
        print('grid -12..12: sign of a -> [pairs, offset<primary, offset<primary-direct, equal to primary-direct]',c)
        first=None
        for k in range(1,30):
            for a,b in((-1,(1<<k)-1),(-1,1<<k),(1-(1<<k),(1<<k)-1)):
                r=row(a,b)
                if first is None and r[2][0]>r[0][0]: first=(a,b,r[0],r[2])
        print('first pair in the search where the offset division costs more than the primary:',first)
        n=0;m=0
        for _ in range(150):
            w=R.choice([32,64,128]); a=-(R.getrandbits(w)|1); b=R.getrandbits(w)|1<<(w-1); r=row(a,b); n+=1; m+=r[2][0]>r[0][0]
        print('random a<0, b>0 of 32/64/128 digits: offset dearer than primary in',m,'of',n)
        for x in V: t[x[0]].show('answers of '+x[0])
        p=copy.deepcopy(M); s=p['program']['definitions']['offset10']['sites']
        for k,v in s.items():
            if v[:2]==['prim','sub'] and s[v[2][0]][:2]==['prim','sub']: i=v[2][0]; v[2][0]=s[i][2][0]; break
        s.pop(s[i][2][1]);s.pop(i)
        print('PLANT D-s instead of D-1-s in the offset division ->','CAUGHT' if run(p,'div_offset',(Z(-7),Z(3)))[0]!=text((Z(-3),Z(2))) else 'MISSED')
main(sys.argv[1])
