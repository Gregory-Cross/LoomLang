"""Finite gadget state closure for inv=maj. Fixed bounded combinatorial proof only."""
from itertools import permutations
from collections import defaultdict,deque
import json,time,sys
def typ(w):
    v=set();r=[]
    for k in range(len(w)):
        if k in v:continue
        j=k;l=0
        while j not in v:v.add(j);l+=1;j=w[j]
        r.append(l)
    return tuple(sorted(r))
def stats(w):
    inv=sum(x>y for i,x in enumerate(w) for y in w[i+1:])
    ds=[i for i in range(1,len(w)) if w[i-1]>w[i]]
    return len(ds),inv-sum(ds),inv,sum(ds)
def constants(w,a):
    L=len(w);des,D,inv,maj=stats(w)
    c=sum(x>=a for x in w[:a])
    # Old cut removed; joints with inner block exactly these predicates.
    d=int(0<a<L and w[a-1]>w[a])
    l=int(a>0 and w[a-1]>=a)
    r=int(a<L and w[a]<a)
    after=sum(w[i-1]>w[i] for i in range(a+1,L))
    A=2*c-after-r
    C=D+a*(d-l-r)
    delta=-d+l+r+des
    return L,a,A,C,delta
def make_words(L,when):return [w for w in permutations(range(L)) if typ(w)==when]
def make_maps(words,interior=False):
    m={}
    for w in words:
        L=len(w)
        for a in range(1,L) if interior else range(L+1):
            key=constants(w,a)
            m.setdefault(key,(w,a,None))
    return m
def growth(words):
    m={}
    for w in words:
        L=len(w)
        for a in range(1,L):
            for side,i in [('left',w.index(a-1)),('right',w.index(a))]:
                # A non-boundary position in the outside part is never adjacent
                # to any position of the inner word, for every N>=1.
                if i in (a-1,a):continue
                change=(1 if i<a else -1) if side=='left' else (-1 if i<a else 1)
                L,a,A,C,d=constants(w,a)
                key=(L,a,A,C+change,d)
                m.setdefault(key,(w,a,side))
    return m
TYPES={'2':(2,),'22':(2,2),'3':(3,),'33':(3,3),'4':(4,),'5':(5,),'6':(6,),'7':(7,)}
words={n:make_words(sum(t),t) for n,t in TYPES.items()}
ops={n:make_maps(words[n],interior=n in ('4','5','6','7')) for n in ('22','3','33','4','5','6','7')}
ops['G']=growth(words['4'])
PHASE={'2':'2','22':'2','3':'3','33':'3','4':'L','5':'L','6':'L','7':'L'}
ALLOWED={'2':[('22','2'),('3','3'),('33','3')]+[(v,'L') for v in ('4','5','6','7')], '3':[('33','3')]+[(v,'L') for v in ('4','5','6','7')], 'L':[(v,'L') for v in ('4','5','6','7','G')]}
def inside(s,B): return all(abs(v)<=b for v,b in zip(s,B))
def transform(s,m):
    x,h,z=s;L,a,A,C,d=m
    H=h+2*A-a
    return x+L-2*d,H,z+a*x+2*C-H*L
def seeds(name,B):
    s={}
    for w in words[name]:
        N=len(w);d,D,iv,mj=stats(w);x=N-2*d
        for h in range(-B[1],B[1]+1):
            state=(x,h,2*D-h*N)
            if inside(state,B):s.setdefault(state,w)
    return s
def image(S,o,B):
    return frozenset(t for s in S for m in ops[o] for t in [transform(s,m)] if inside(t,B))
def good(S):return any(h==z==0 for x,h,z in S)
def closure(B,deadline,cap=400):
    states=[];queue=deque();by=defaultdict(list);edges=[];roots={};counter=0
    def include(p,S):
        for i in by[p]:
            if states[i][1]<=S:return i
        if not good(S):raise ValueError(('missing-goal',p,sorted(S)))
        if len(states)>=cap:raise TimeoutError('set cap')
        i=len(states);states.append((p,S));by[p].append(i);queue.append(i);return i
    try:
        for name in TYPES:roots[name]=include(PHASE[name],frozenset(seeds(name,B)))
        while queue:
            if time.monotonic()>deadline:raise TimeoutError('time cap')
            i=queue.popleft();p,S=states[i]
            for op,q in ALLOWED[p]:
                J=image(S,op,B)
                j=include(q,J)
                edges.append((i,op,j))
        return {'status':'closed','box':B,'roots':roots,'states':[(p,sorted(s)) for p,s in states],'edges':edges}
    except (ValueError,TimeoutError) as e:
        return {'status':'open','box':B,'set_count':len(states),'edge_count':len(edges),'reason':str(e)}
def layer(t,w,a,side=None):
    N=len(t);u=lambda x:x if x<a else x+N
    out=tuple(map(u,w[:a]))+tuple(x+a for x in t)+tuple(map(u,w[a:]))
    if side:
        v=a-1 if side=='left' else a+N-1
        assert abs(out.index(v)-out.index(v+1))>1
        out=tuple(v+1 if x==v else v if x==v+1 else x for x in out)
    return out
def partition(n,minv=1):
    if n==0:yield ()
    for k in range(minv,n+1):
        for t in partition(n-k,k):yield (k,)+t
def plan(parts):
    p=list(parts)
    if not p:return None,[]
    ops=[]
    a=p.count(2);b=p.count(3);big=[v for v in p if v>=4]
    if a:
        first='2' if a%2 else '22';a-=int(first=='2')+2*int(first=='22')
        ops+=['22']*(a//2)
        if b%2:ops.append('3');b-=1
        ops+=['33']*(b//2)
    elif b:
        first='3' if b%2 else '33';b-=int(first=='3')+2*int(first=='33')
        ops+=['33']*(b//2)
    else:
        m=big.pop(0);first=str(4+(m-4)%4);ops+=['G']*((m-4)//4)
    for m in big:ops.append(str(4+(m-4)%4));ops+=['G']*((m-4)//4)
    return first,ops
def construct(parts,B):
    fixed=parts.count(1);p=tuple(v for v in parts if v!=1)
    first,order=plan(p)
    if first is None:return tuple(range(fixed))
    S=seeds(first,B)
    for o in order:
        nxt={}
        for s,t in S.items():
            for m,(w,a,side) in ops[o].items():
                h=transform(s,m)
                if inside(h,B) and h not in nxt:
                    out=layer(t,w,a,side);de,D,_,_=stats(out)
                    assert h[0]==len(out)-2*de and h[1]*len(out)+h[2]==2*D
                    if o=='G':
                        assert len(out)-len(t)==4
                        # Earliest outer single cycle contains extremes; merge the two touched cycles.
                    nxt[h]=out
        S=nxt
    w=next((t for (x,h,z),t in S.items() if h==z==0),None)
    if w is None:return None
    return w+tuple(range(len(w),len(w)+fixed))
def main():
    t=time.monotonic();deadline=t+120
    print('gadget words',{k:len(v) for k,v in words.items()},'distinct maps',{k:len(v) for k,v in ops.items()},flush=True)
    all_trials=[];win=None
    for B in ((4,3,12),(6,4,24),(8,5,40),(10,6,64),(12,8,100)):
        r=closure(B,deadline);all_trials.append({k:v for k,v in r.items() if k not in ('states','edges','roots')})
        print('trial',all_trials[-1],flush=True)
        if r['status']=='closed':win=r;break
        if time.monotonic()>deadline:break
    if not win:
        json.dump(all_trials,open('TRIALS.json','w'),indent=2);return
    print('closed',len(win['states']),len(win['edges']),flush=True)
    with open('CLOSURE.json','w') as f:json.dump(win,f,separators=(',',':'));f.write('\n')
    with open('MAPS.json','w') as f:json.dump({o:[(m,v) for m,v in mps.items()] for o,mps in ops.items()},f,separators=(',',':'));f.write('\n')
    with open('TRIALS.json','w') as f:json.dump(all_trials,f,indent=2);f.write('\n')
    counts={}
    with open('WITNESSES.tsv','w') as f:
        f.write('n\tpartition\tpermutation\tinv\tmaj\n')
        for n in range(1,13):
            counts[n]=0
            for p in partition(n):
                w=construct(p,win['box']);assert w is not None,p
                _,D,I,M=stats(w);assert D==0 and typ(w)==p and sorted(w)==list(range(n)),(p,w,I,M)
                counts[n]+=1
                f.write(f'{n}\t{",".join(map(str,p))}\t{",".join(map(str,w))}\t{I}\t{M}\n')
    print('direct witness counts',counts,'elapsed',time.monotonic()-t)
if __name__=='__main__':main()
