"""Answers of every public operation on the real evaluator (a4-pair) against own arithmetic.
Equality is of the printed value, so a second form of an integer would show as a difference."""
import sys,random,math
from fractions import Fraction
from harness import *
L=lib('LIBRARY.json');M=lib('OFFSET-LIBRARY.json');R=random.Random(395)
order=lambda a,b:case('order',0 if a<b else 1 if a==b else 2,())
pair=lambda a,b:tuple(map(Z,euclid(a,b)))
W=[0,1,2,3,5,6,7,2**31-1,2**31,2**32-1,2**32,2**33-1,2**63-1,2**63,2**64-1,2**64,2**65-1]
def wide(): 
    w=R.choice([1,2,3,8,31,32,33,63,64,65,100,128]); return R.choice([1,-1])*(R.getrandbits(w)|1<<(w-1))
def division():
    s=[]
    for a in range(-9,10):
        for b in range(-4,5): s.append((a,b,'grid'))
    for a in W:
        for b in (1,3,2**31,2**32-1,2**33-1,2**64-1,2**64):
            for x,y in((1,1),(1,-1),(-1,1),(-1,-1)): s.append((x*a,y*b,'border'))
        s+=[(a,0,'zero divisor'),(-a,0,'zero divisor')]
    for _ in range(60):
        b=wide();k=wide(); s+=[(k*b,b,'exact'),(k*b+1,b,'exact+1'),(k*b-1,b,'exact-1'),(b,b,'equal'),(-b,b,'opposite'),(k,b,'random')]
    return s
def main(which):
    if which=='div':
        for lb,op in((L,'div'),(M,'div_offset')):
            t=Tally()
            for a,b,k in division(): t.see((a,b),run(lb,op,(Z(a),Z(b)))[0],text(pair(a,b)),k)
            t.show('division '+op)
    if which=='ops':
        prs=[(a,b) for a in range(-5,6) for b in range(-5,6)]+[(wide(),wide()) for _ in range(60)]+[(x*a,y*b) for a in W[7:] for b in (0,1,a) for x in(1,-1) for y in(1,-1)]
        T={k:Tally() for k in('add','sub','mul','cmp','gcd')}
        for a,b in prs:
            for op,v in(('add',Z(a+b)),('sub',Z(a-b)),('mul',Z(a*b)),('cmp',order(a,b)),('gcd',Z(math.gcd(a,b)))): T[op].see((a,b),run(L,op,(Z(a),Z(b)))[0],text(v))
        for k in T: T[k].show(k)
        one=list(range(-12,13))+[s*w for w in W[7:] for s in(1,-1)]
        t=Tally();u=Tally();f=Tally();p=Tally()
        for a in one:
            t.see(a,run(L,'neg',(Z(a),))[0],text(Z(-a)));u.see(a,run(L,'size',(Z(a),))[0],str(abs(a)));f.see(a,run(L,'fromnat',(abs(a),))[0],text(Z(abs(a))))
        for a in [0,1,-1,2,-2,-3,7,2**33-1,-2**32]:
            for n in (0,1,2,3,5,8): p.see((a,n),run(L,'power',(Z(a),n))[0],text(Z(a**n)))
        t.show('neg');u.show('size');f.show('fromnat');p.show('power')
        t=Tally()
        for a,b,k in R.sample(division(),120):
            q,r=euclid(a,b)
            for dq,dr in((0,0),(0,1),(1,0),(1,-b),(-1,b)): t.see((a,b,q+dq,r+dr),run(L,'check',tuple(map(Z,(a,b,q+dq,r+dr))))[0],str(int((q+dq,r+dr)==(q,r))),'right' if (q+dq,r+dr)==(q,r) else 'wrong')
        t.show('check')
    if which=='frac':
        ok=lambda v:text(case('qout',0,v)); bad=text(case('qout',2,())); nul=text(case('qout',1,()))
        fr=lambda x:F(x.numerator,x.denominator)
        rnd=lambda:Fraction(R.choice([R.randint(-9,9),wide()]),abs(R.choice([R.randint(1,9),wide()])))
        T={}
        see=lambda op,args,want:T.setdefault(op,Tally()).see(args,run(L,op,args)[0],want)
        for _ in range(70):
            a,b=rnd(),rnd()
            if R.random()<.1:b=Fraction(0)
            see('frac_add',(fr(a),fr(b)),ok(fr(a+b)));see('frac_sub',(fr(a),fr(b)),ok(fr(a-b)));see('frac_mul',(fr(a),fr(b)),ok(fr(a*b)))
            see('frac_div',(fr(a),fr(b)),ok(fr(a/b)) if b else nul);see('frac_inv',(fr(b),),ok(fr(1/b)) if b else nul);see('frac_neg',(fr(a),),ok(fr(-a)));see('frac_cmp',(fr(a),fr(b)),ok(order(a,b)))
            n,d=wide(),abs(R.choice([0,wide(),R.randint(1,20)])); see('frac_read',(F(n,d),),ok(fr(Fraction(n,d))) if d else nul)
            see('frac_fromint',(Z(n),),ok(F(n,1)))
            if d>1: see('frac_add',(F(n*d,d),fr(b)),bad)     # an unreduced fraction is refused
        for _ in range(15):
            m=[Fraction(R.randint(-6,6),R.randint(1,5)) for _ in range(6)]; a,b,c,d,e,f=m; det=a*d-b*c
            x=run(L,'frac_solve',tuple(map(fr,m)))[0]
            T.setdefault('frac_solve',Tally()).see(m,x,ok((fr((e*d-b*f)/det),fr((a*f-e*c)/det),1)) if det else text(case('qout',3,())))
        for _ in range(20):
            a,b=rnd(),rnd()
            for op,c in(('frac_checkadd',a+b),('frac_checkmul',a*b)):
                n,d=c.numerator,c.denominator; u=pow(n,-1,d) if d>1 else 0; v=(1-u*n)//d
                see(op,(fr(a),fr(b),F(n,d),Z(u),Z(v)),'1');see(op,(fr(a),fr(b),F(n,d),Z(u),Z(v+1)),'0');see(op,(fr(a),fr(b),F(2*n+1,2*d),Z(u),Z(v)),'0')
        for k in range(0,7): see('frac_harmfinal',(k,),ok(fr(sum((Fraction(1,i) for i in range(1,k+1)),Fraction(0)))))
        for k in T: T[k].show(k)
    if which=='bad':
        t=Tally(); N=case('option',0,()); junk=[5,(),(1,2),N,case('zrow',0,()),case('zrow',1,()),case('zrow',0,Z(1)),case('zrow',1,(3,)),case('order',1,())]
        for op in('add','sub','mul','cmp','div','gcd'):
            for j in junk: t.see((op,j,'left'),run(L,op,(j,Z(2)))[0],NONE,'left'); t.see((op,j,'right'),run(L,op,(Z(-2),j))[0],NONE,'right'); t.see((op,j,'both'),run(L,op,(j,j))[0],NONE,'both')
        for j in junk:
            t.see(('div_offset',j),run(M,'div_offset',(j,Z(0)))[0],NONE,'offset');t.see(('div_offset',j),run(M,'div_offset',(Z(0),j))[0],NONE,'offset')
            for op in('neg','size'): t.see((op,j),run(L,op,(j,))[0],NONE,'one')
            t.see(('power',j),run(L,'power',(j,2))[0],NONE,'one')
            if j!=5: t.see(('fromnat',j),run(L,'fromnat',(j,))[0],NONE,'one'); t.see(('power n',j),run(L,'power',(Z(2),j))[0],NONE,'one')
            for i in range(4):
                x=[Z(7),Z(3),Z(2),Z(1)];x[i]=j; t.see(('check',i,j),run(L,'check',tuple(x))[0],'0','check')
            t.see(('frac_read',j),run(L,'frac_read',(j,))[0],text(case('qout',2,())),'frac');t.see(('frac_add',j),run(L,'frac_add',((j,1),F(1,2)))[0],text(case('qout',2,())),'frac')
        t.see('power neg exponent',run(L,'power',(Z(2),Z(-1)))[0],NONE,'one')
        t.show('malformed')
    if which=='plant':
        import copy
        def site(lb,d,frm,to,n=1):
            x=copy.deepcopy(lb);c=0
            for k,v in x['program']['definitions'][d]['sites'].items():
                if v[:len(frm)]==frm and c<n: v[:len(frm)]=to;c+=1
            assert c;return x
        P=[('divnp remainder keeps s','div',site(L,'divnp',['case','zrow',1],['case','zrow',0],9)),
           ('packneg zero row made negative','div',site(L,'packneg',['case','zrow',0],['case','zrow',1])),('mulmix zero row negative','mul',site(L,'mulmix',['case','zrow',0],['case','zrow',1]))]
        for n,op,x in P:
            t=Tally()
            for a in range(-6,7):
                for b in range(-3,4): t.see((a,b),run(x,op,(Z(a),Z(b)))[0],text(pair(a,b) if op=='div' else Z(a*b)))
            print('PLANT',n,'->','CAUGHT' if t.bad else 'MISSED',len(t.bad),'of',t.n,'first',t.bad[0][:1] if t.bad else '')
        # the expected side: floor division must not pass for Euclid
        t=Tally()
        for a in range(-6,7):
            for b in(-3,3): t.see((a,b),run(L,'div',(Z(a),Z(b)))[0],text(tuple(map(Z,divmod(a,b)))))
        print('PLANT floor instead of Euclid in the oracle ->','CAUGHT' if t.bad else 'MISSED',len(t.bad),'of',t.n)
        x=copy.deepcopy(L);f=x['program']['definitions']['z_isnat'];f['sites']={'l':['literal','one']};f['root']='l'
        print('PLANT guard that always says yes -> ','CAUGHT' if any(run(x,'add',(j,Z(2)))[0]!=NONE for j in[case('zrow',0,())]) else 'MISSED')
main(sys.argv[1])
