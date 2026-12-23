"""Stated prices: every W/C/E of the author's 7016 direct rows recomputed; one-line figures; size of the 'bound'; my own table of maxima."""
import json,sys,math
from interp import *;from oracle import *;from gen import G
from mut import unpack
def main():
    L=json.load(open('L.json'));m=M(L)
    def wrap(op,x):   # get(input,i) wrapper: entry 1, root call 1 counted inside call
        m.W=m.C=m.E=0;m.pay(1,0);t=tuple(x);a=[]
        for i in range(len(x)): m.pay(1,0);m.pay(1,0);m.pay(2+bw(i),0);a.append(t[i])
        m.pay(1,0);return m.fn(op)(a)
    for f in('new','distinct'):
        R=json.load(open('auth_%s.json'%f));bad=0
        for r in R:
            v=wrap(r['op'],unpack(r['args']));bad+=[m.W,m.C,m.E]!=[r['W'],r['C'],r['E']] or show(v)!=str(r['shown'])
        print(f,len(R),'price or value differs',bad)
    A=[(r['op'],json.dumps(r['args'])) for f in('new','distinct') for r in json.load(open('auth_%s.json'%f))]
    print('distinct in new',len(set(A[:5000])),'in all',len(set(A)))
    print('EXAMPLE add(2,3)',show(wrap('add',[Z(2),Z(3)])),m.W,m.C,m.E)
    D=L['program']['definitions'];S=sum(len(d['sites']) for d in D.values());F_=len(D);k=(F_+2)*math.log10(S+1);print('S',S,'F',F_,'K = (S+1)^(F+2) ~ 10^%.0f'%k,'; H = 2^K*... has about 10^%.0f digits'%(k-0.52))
    print('op\twidth 8\t32\t128\t512   (largest W / largest C over 6 seeded inputs of exactly that width, call body only)')
    import random
    r=random.Random(4)
    for op in ARITY:
        row=[]
        for w in(8,32,128,512):
            if op=='frac_solve' and w>128 or op[:9]=='frac_harm': row.append('-');continue
            mw=mc=0
            for _ in range(6 if w<512 else 3):
                n=lambda:(r.getrandbits(w)|1<<(w-1))*r.choice([1,-1]);q=lambda:fr(F(n(),abs(n())))
                if op in('fromnat',):x=[abs(n())]
                elif op=='frac_gcdpublic':x=[abs(n()),abs(n())]
                elif op=='check':a,b=n(),n()>>(w//2);x=[Z(a),Z(b),*map(Z,euclid(a,b))]
                elif op=='div':x=[Z(n()),Z(n()>>r.choice([0,w//2,w-2]))]
                elif op=='frac_read':x=[(Z(n()),abs(n()))]
                elif op[:5]!='frac_' or op=='frac_fromint':x=[Z(n()) for _ in range(ARITY[op])]
                elif op[5:10]=='check':a,b=q(),q();c=val(a)+val(b) if op.endswith('add') else val(a)*val(b);x=[a,b,fr(c),*map(Z,bez(c.numerator,c.denominator))]
                else:x=[q() for _ in range(ARITY[op])]
                m.call(op,x);mw=max(mw,m.W);mc=max(mc,m.C)
            row.append('%d / %d'%(mw,mc))
        print(op,*row,sep='\t')
    for op in('frac_harmeach','frac_harmfinal'):
        row=[]
        for n in(5,10,20,40,80): m.call(op,[n]);row.append('n=%d: %d / %d'%(n,m.W,m.C))
        print(op,*row,sep='\t')
if __name__=='__main__': big(main)
