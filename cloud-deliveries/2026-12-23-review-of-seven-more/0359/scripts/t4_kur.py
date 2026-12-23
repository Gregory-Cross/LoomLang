"""Modes 1,2, evidence = one hole (every E3 value): exact set of accepted witnesses, compared with an independent count
of branch assignments x path systems x edge ids. Graphs: K5, K33, K5 minus/plus edges, extra loop, doubled edge, one subdivided edge, ..."""
from common import *;from indep import *;import time
def kcount(n,E,mode):
    k,pairs=(5,P5) if mode==1 else (6,P33); mult={}
    for u,v in E:
        if u!=v: mult[frozenset((u,v))]=mult.get(frozenset((u,v)),0)+1
    adj={v:[w for w in range(n) if frozenset((v,w)) in mult] for v in range(n)}
    def rec(i,B,free):
        if i==len(pairs):return 1
        a,b=pairs[i]
        def walk(x,free,w):
            t=0;e=mult.get(frozenset((x,B[b])))
            if e:t+=w*e*rec(i+1,B,free)
            for y in adj[x]:
                if y in free:t+=walk(y,free-{y},w*mult[frozenset((x,y))])
            return t
        return walk(B[a],free,1)
    return sum(rec(0,B,frozenset(range(n))-set(B)) for B in permutations(range(n),k))
K5=list(P5);K33=list(P33)
sub=[(0,5),(5,1)]+K5[1:]; sub33=[(0,6),(6,3)]+K33[1:]
CASES=dict(K5=(5,K5),K33=(6,K33),K5_minus=(5,K5[1:]),K33_minus=(6,K33[1:]),K5_loop=(5,[(2,2)]+K5),K5_double=(5,K5+[(1,0)]),K33_reversed_double=(6,[(3,0)]+K33),
 K5_subdivided=(6,sub),K33_subdivided=(7,sub33),K5_isolate=(6,K5),K5_pendant=(6,K5+[(4,5)]),K33_extra=(6,K33+[(0,1)]),octahedron=(6,[e for e in combinations(range(6),2) if e not in((0,1),(2,3),(4,5))]),K5_two_subdivided_sharing=(6,[(0,5),(5,1),(5,2)]+K5[2:]),prism=(6,[(0,1),(1,2),(0,2),(3,4),(4,5),(3,5),(0,3),(1,4),(2,5)]),empty=(0,[]),one=(1,[(0,0)]))
if __name__=='__main__':
    e=Eng();e.cmd('lcap 9');bad=0;t=time.time()
    for k in (sys.argv[1:] or CASES):
        n,E=CASES[k]
        for mode in (1,2):
            r=e.lazy('( %d %s %d ? )'%(n,tx(tuple(E)),mode),1);w=kcount(n,E,mode);got=r['out'].get('planar.%d'%mode,0);allp=sum(v for q,v in r['out'].items() if q[:6]=='planar')
            good=got==w==allp and not r['slack'] and not r['unhandled'];bad+=not good
            print(k,'mode',mode,'leaves',r['leaves'],'accepted',got,'independent',w,'capped',r['capped'],'slack',r['slack'],'unhandled',r['unhandled'],'OK' if good else 'BAD',round(time.time()-t,1),flush=True)
    print('bad',bad)
