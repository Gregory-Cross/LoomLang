"""The study's published prices against the real evaluators. The width table was model-only
for widths 32 to 128; here every cell is run: draft on a4-pair, old on a3b-pair (E3)."""
import sys,re,itertools
from fractions import Fraction
from harness import *
L=lib('LIBRARY.json');M=lib('OFFSET-LIBRARY.json');Q=lib('OLD-LIBRARY.json')
def table():
    for l in open(D+'PRICE-COMPARISON.md'):
        m=re.match(r'\| (\d+) \| (\w+) \| '+r' \| '.join([r'(\d+)\D+(\d+)']*4),l)
        if m: g=m.groups(); yield int(g[0]),g[1],[(int(g[2+2*i]),int(g[3+2*i])) for i in range(4)]
def totals():
    for l in open(D+'PRICE-COMPARISON.md'):
        m=re.match(r'\| (\w+) \| (\d+) \| \[(\d+), (\d+)\] \| \[(\d+), (\d+)\]',l)
        if m: yield m[1],int(m[2]),(int(m[5]),int(m[6]))
def args(w,sa,sb): return Z(sa*((1<<w)-1)),Z(sb*((1<<(w-1))+1))
def main(which):
    if which=='table':
        t=Tally();u=Tally();p=Tally()
        for w,op,cells in table():
            for (o,n),(sa,sb) in zip(cells,((1,1),(1,-1),(-1,1),(-1,-1))):
                g=run(L,op,args(w,sa,sb))[1]; t.see((w,op,sa,sb),g,n,'w%d'%w); p.see(0,g+1,n)
                u.see((w,op,sa,sb),run(Q,op,args(w,sa,sb),profile='a3b-pair')[1],o,'w%d'%w)
        t.show('draft column');u.show('old column, E3 evaluator')
        print('PLANT one unit more on every measured price ->','CAUGHT' if len(p.bad)==p.n else 'MISSED')
    if which=='totals':
        x3=[(F(a.numerator,a.denominator),F(b.numerator,b.denominator)) for i in range(-5,6) for j in range(-5,6) for a,b in[(Fraction(i,3),Fraction(j,5))]]
        for op,n,want in totals():
            if op.startswith('frac_') and op!='frac_read': rows=x3
            elif op=='frac_read': rows=[(F(a,b),) for a in range(-10,11) for b in range(8)]
            elif op=='fromnat': rows=[(a,) for a in range(101)]
            else: continue
            g=[run(L,op,r) for r in rows]; got=(sum(x[1] for x in g),sum(x[2] for x in g))
            print('total %s: %d cases, claimed %s, measured %s %s'%(op,len(rows),want,got,'same' if (len(rows),got)==(n,want) else 'DIFFERENT'))
        t=Tally()
        for a,b,o,f in((-7,3,438,339),(7,3,349,282)): t.see((a,b),(run(L,'div',(Z(a),Z(b)))[1],run(M,'div_offset',(Z(a),Z(b)))[1]),(o,f))
        for a,n,v,w,c in((-3,5,-243,1985,149),(-3,4,81,1557,114),(0,0,1,215,16),(2,6,64,1784,127)): t.see((a,n),run(L,'power',(Z(a),n)),(text(Z(v)),w,c))
        t.show('single prices named in REPORT.md')
main(sys.argv[1])
