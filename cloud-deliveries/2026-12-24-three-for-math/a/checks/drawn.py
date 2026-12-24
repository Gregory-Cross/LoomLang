"""Drawn systems: find.py finds, Python's fractions judge, the program must say the same; every second piece of evidence is damaged."""
import random,concurrent.futures as cf
from common import *
from fractions import Fraction as F
sys.path.insert(0,S+'/wA/examples/24-linear-inequalities'); import find
OPS={'<=':lambda a,b:a<=b,'<':lambda a,b:a<b,'=':lambda a,b:a==b,'>=':lambda a,b:a>=b,'>':lambda a,b:a>b}
dot=lambda a,x:sum((F(p)*F(q) for p,q in zip(a,x)),F(0))
def right(d):
    """is the evidence right? written from the page, without a look at the program"""
    q,e=d['question'],d['evidence'];rows=q['rows'];cl=q['claim'];ok=True
    if cl!='no solution': ok&=all(OPS[s](dot(a,e['point']),F(b)) for a,s,b in rows)
    if cl in('largest','smallest'): ok&=dot(q['of'],e['point'])==F(q['value'])
    if cl=='solution': return ok
    y=[F(v) for v in e['multipliers']]
    if cl=='smallest': y=[-v for v in y]
    ok&=all(v>=0 if '<' in s else v<=0 if '>' in s else True for v,(a,s,b) in zip(y,rows))
    c=[F(0)]*q['unknowns'];v=F(0)
    t=-1 if cl=='smallest' else 1
    if cl!='no solution': c=[t*F(x) for x in q['of']];v=t*F(q['value'])
    ok&=all(sum((y[i]*F(rows[i][0][j]) for i in range(len(rows))),F(0))==c[j] for j in range(q['unknowns']))
    r=sum((y[i]*F(rows[i][2]) for i in range(len(rows))),F(0))
    if cl=='no solution': return ok and (r<0 or r==0 and any(v and s in '<>' for v,(a,s,b) in zip(y,rows)))
    return ok and r<=v
def draw(k,rnd):
    n,m=rnd.randint(0,4),rnd.randint(0,6)
    num=lambda:rnd.choice([0,1,-1,2,-3,rnd.randint(-9,9),rnd.randint(-99,99),'%d/%d'%(rnd.randint(-9,9),rnd.randint(1,7)),'%.2f'%rnd.uniform(-3,3)])
    rows=[[[num() for _ in range(n)],rnd.choice(['<=','<=','<','=','>=','>']),num()] for _ in range(m)]
    R=[([F(x) for x in a],s,F(b)) for a,s,b in rows]; T=lambda v:[str(x) for x in v]
    w,x,y=find.solve(n,R); q={'unknowns':n,'rows':rows}; kind=w
    if w=='none': d={'question':{**q,'claim':'no solution'},'evidence':{'multipliers':T(y)}}
    else:
        d={'question':{**q,'claim':'solution'},'evidence':{'point':T(x)}}
        if rnd.random()<.6:
            c=[num() for _ in range(n)];t=rnd.choice([1,-1]);C=[F(v) for v in c]
            w,x,y=find.solve(n,R,[t*v for v in C]);kind=w
            if w=='best':
                v=dot(c,x);w2,x,_=find.solve(n,[*R,(C,'=',v)]);kind='best' if w2!='none' else 'not reached'
                if w2!='none': d={'question':{**q,'claim':'largest' if t>0 else 'smallest','of':c,'value':str(v)},'evidence':{'point':T(x),'multipliers':T([t*a for a in y])}}
    if k%2:
        d=json.loads(json.dumps(d)); e=d['evidence']; f=rnd.choice(list(e))
        if e[f]: i=rnd.randrange(len(e[f]));e[f][i]=str(F(e[f][i])+rnd.choice([1,-1,F(1,3),-2*F(e[f][i]) or 1]))
        elif m: d['question']['rows'][0][2]=str(F(rows[0][2])-rnd.randint(1,9))
    return kind,d
if __name__=='__main__':
    rnd=random.Random(657);todo=[draw(k,rnd) for k in range(int(sys.argv[1]))]
    def one(kd):
        k,d=kd;a,p,by,c=mine(d);return k,d['question']['claim'],a,right(d),a==(c if right(d) else 'truth.0(⟨⟩)'),d
    from collections import Counter
    with cf.ThreadPoolExecutor(2) as ex: res=list(ex.map(one,todo))
    bad=[r for r in res if not r[4]]
    print(len(res),'drawn;',dict(Counter((r[1],'right' if r[3] else 'wrong') for r in res)),'found',dict(Counter(r[0] for r in res)));print(len(bad),'judged otherwise');print(*bad[:3],sep='\n')
    sys.exit(bool(bad))
