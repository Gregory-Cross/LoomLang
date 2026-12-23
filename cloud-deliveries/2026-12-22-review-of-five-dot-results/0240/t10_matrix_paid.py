import sys
em=[l.split()[5] for l in open('10-fold.out') if l.startswith('M pairings')][0].strip(',').split(',')
c=[];
for x in em:
    d={}
    for p in range(5):
        u,v=int(x[2*p]),int(x[2*p+1]); d[u]=(v,19*p+12); d[v]=(u,19*p+17)
    c.append(d)
tot=0;H=0
for a in c:
    for b in c:
        x=0
        while 1:
            y,k=a[x]; x,q=b[y]; tot+=k+q; H+=1
            if x==0: break
N=945; print(H,tot,23*N*N+30*N+2+19*H+tot)
