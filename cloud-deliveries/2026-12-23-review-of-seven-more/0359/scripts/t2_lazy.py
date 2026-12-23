"""Exhaust ALL evidence values (any E3 value at all; only tuple lengths compared with each other are capped at LCAP)
for every small graph and every claim; compare number of accepted certificates with an independent count."""
from common import *;from indep import *;import time
def main(boxes,lcapf=lambda m:2*m+1,ml=10**12):
    e=Eng();tot=dict(graphs=0,leaves=0,accepted=0,capped=0,slack=0,unhandled=0,bad=0,limit=0);t=time.time()
    for n,m in boxes:
        sub=dict(tot)
        for G in multigraphs(n,m):
            e.cmd('lcap %d'%lcapf(m)); want=count_certs(n,list(G))
            for mode in (0,1,2):
                r=e.lazy('( %d %s %d ? )'%(n,tx(G),mode),1,ml);got=sum(v for k,v in r['out'].items() if k.startswith('planar.'));w=want if mode==0 else 0
                assert all(k.startswith('planar.%d'%mode) for k in r['out'] if k.startswith('planar'))
                tot['leaves']+=r['leaves'];tot['accepted']+=got;tot['capped']+=r['capped'];tot['slack']+=r['slack'];tot['unhandled']+=r['unhandled'];tot['limit']+=r['limit']
                if got!=w or r['slack'] or r['unhandled']: tot['bad']+=1;print('MISMATCH',n,G,mode,got,w,r)
            tot['graphs']+=1
        print('box',n,m,{k:tot[k]-sub[k] for k in tot},round(time.time()-t,1),flush=True)
    print('TOTAL',tot)
if __name__=='__main__': main([tuple(map(int,a.split(','))) for a in sys.argv[1:]])
