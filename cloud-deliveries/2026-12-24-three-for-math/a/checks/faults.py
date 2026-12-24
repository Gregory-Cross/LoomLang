"""Faults planted in the text from which the program is written, so that each gives a program that the edition lets in; the questions must notice each."""
from questions import *
import concurrent.futures as cf
src=open('gen.py').read()
F=[('a row with < holds on its border',"(None, CMP(p, q, yes, no, no))","(None, CMP(p, q, yes, yes, no))"),
('0 <= 0 counts as impossible',"CMP(V('t'), one, no, no, c())","CMP(V('t'), one, no, c(), c())"),
('a multiplier below 0 is let through on <=',"('u', C('signs', V('R'), V('y'), j, V('t'))), ('u', zero))","('u', C('signs', V('R'), V('y'), j, V('t'))), ('u', C('signs', V('R'), V('y'), j, V('t'))))"),
('the count of rows with < starts one too high',"n, m, K('no goal'), one)","n, m, K('no goal'), two)"),
('a denominator 0 is let through',"CMP(V('d'), zero, no, no, C('holds'","CMP(V('d'), zero, no, C('holds', A, R, V('w'), n, V('d'), m), C('holds'"),
('the denominator is forgotten',"('u', TWO(zero, P('mul', V('u'), V('d'))))","('u', TWO(zero, V('u')))"),
('columns: the product of two numbers below 0 is taken as below 0',"('u', ON(x, 'signed', ('v', go(p, P('add', q, t()))), ('v', go(P('add', p, t()), q))))","('u', ON(x, 'signed', ('v', go(p, P('add', q, t()))), ('v', go(p, P('add', q, t())))))"),
('the point need not reach the best value',"IF(C('row', V('g'), K('equal')","IF(C('row', V('g'), ('case', 'relation', 0, ('tuple', []))"),
('the sum may be larger than the best value',"c(), CMP(V('t'), one, no, no, c()), no)","c(), CMP(V('t'), one, no, no, c()), c())"),
('the last column is not looked at',"C('cancel', V('A'), V('y'), V('g'), V('m'), V('n'))","C('cancel', V('A'), V('y'), V('g'), V('m'), P('sub', V('n'), one))"),
('multipliers may be too few or too many',"('e', EQ(LEN(e), m, IF(","('e', EQ(m, m, IF("),
('rows may be too long',"EQ(LEN(G(V('A'), j)), V('w'), C('wide', V('A'), V('w'), j), no)","CMP(LEN(G(V('A'), j)), V('w'), no, C('wide', V('A'), V('w'), j), C('wide', V('A'), V('w'), j))"),
('a sign may be missing or too many',"EQ(LEN(R), m, IF(","EQ(m, m, IF(")]
def one(f):
    t,a,b=f; assert src.count(a)==1,(t,src.count(a)); s=src.replace(a,b)
    g={'__name__':'g'}; exec(s,g); p=g['program'](); a0,pr,_=mine(Q[1][1],prog=p)[:3]
    if isinstance(a0,tuple) and a0[0]=='exit': return 'NOT A PROGRAM',t,str(a0)
    said=[]; panel(p,lambda *a:said.append(' '.join(map(str,a)))); w=[l for l in said if l.startswith('WRONG')]
    return ('noticed' if w else 'MISSED'),t,len(w),w[0][:110] if w else ''
if __name__=='__main__':
    with cf.ProcessPoolExecutor(3) as ex: r=list(ex.map(one,F))
    for x in r: print(*x,sep=' | ')
    print(sum(x[0]=='noticed' for x in r),'of',len(r))
