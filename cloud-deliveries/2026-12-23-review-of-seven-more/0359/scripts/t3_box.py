"""Box B: mode 0, rotation rows have as many entries as the vertex has darts, face rows have lengths >=1 with sum 2m;
every entry, every dart row, every forest row is a hole (any E3 value). All graphs of the box."""
from common import *;from indep import *;import time
def compositions(k):
    if k==0: yield ();return
    for a in range(1,k+1):
        for r in compositions(k-a): yield (a,)+r
def q(k): return '( '+'? '*k+')'
def boxes(n,G,m): 
    R='( '+' '.join(q(len(r)) for r in darts(n,G))+' )'
    for c in compositions(2*m): yield '( %d %s 0 ( %s ? ( %s ) ? ) )'%(n,tx(G),R,' '.join(map(q,c)))
def main(bx):
    e=Eng();T=dict(graphs=0,shapes=0,leaves=0,accepted=0,bad=0,capped=0);t=time.time()
    for n,m in bx:
        s=dict(T)
        for G in multigraphs(n,m):
            e.cmd('lcap %d'%(2*m+1));got=0
            for b in boxes(n,G,m):
                r=e.lazy(b,1);T['shapes']+=1;T['leaves']+=r['leaves'];T['capped']+=r['capped'];got+=r['out'].get('planar.0',0)
                if r['slack'] or r['unhandled']: T['bad']+=1;print('PROBLEM',n,G,r)
            w=count_certs(n,list(G));T['graphs']+=1;T['accepted']+=got
            if got!=w: T['bad']+=1;print('MISMATCH',n,G,got,w)
        print('box',n,m,{k:T[k]-s[k] for k in T},round(time.time()-t,1),flush=True)
    print('TOTAL',T)
def single(n,G):
    m=len(G);e=Eng();e.cmd('lcap %d'%(2*m+1));got=lv=bad=0;t=time.time()
    for b in boxes(n,G,m):
        r=e.lazy(b,0);got+=r['out'].get('planar.0',0);lv+=r['leaves'];bad+=r['slack']+r['unhandled']+r['capped']
    w=count_certs(n,G);print('graph',n,G,'rotation systems',sum(1 for _ in cyclic(n,G)),'spherical',sum(spherical(n,G,R) for R in cyclic(n,G)),'leaves',lv,'accepted',got,'independent',w,'problems',bad,'OK' if got==w and not bad else 'BAD',round(time.time()-t),flush=True)
if __name__=='__main__' and sys.argv[1]=='part':   # part k K G : every K-th shape, for running on several cores
    k,K,G=int(sys.argv[2]),int(sys.argv[3]),eval(sys.argv[4]);n=1+max(map(max,G));m=len(G);e=Eng();e.cmd('lcap %d'%(2*m+1));t=time.time()
    for i,b in enumerate(boxes(n,G,m)):
        if i%K==k and (len(sys.argv)<6 or list(compositions(2*m))[i].__len__()==int(sys.argv[5])):
            r=e.lazy(b,0);print('shape',i,G,'leaves',r['leaves'],'accepted',r['out'].get('planar.0',0),'problems',r['slack']+r['unhandled']+r['capped'],round(time.time()-t),flush=True)
    print('done',k,'of',K,'independent total',count_certs(n,G),flush=True)
elif __name__=='__main__' and sys.argv[1]=='three':
    for n,G in ((4,[(0,1),(1,2),(2,3)]),(4,[(0,1),(0,2),(0,3)]),(3,[(0,1),(1,2),(2,0)]),(2,[(0,1)]*3)): single(n,G)
elif __name__=='__main__': main([tuple(map(int,a.split(','))) for a in sys.argv[1:]])
