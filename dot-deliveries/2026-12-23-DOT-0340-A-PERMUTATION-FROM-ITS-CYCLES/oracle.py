"""Independent host reference for the short proof and direct permutation validation.
Uses Fraction and actual block map g, not the E3 sign-emitting algorithm or verifier loops.
"""
from fractions import Fraction
import itertools,collections,json
from pathlib import Path

def partitions(n,lo=1):
    if n==0:yield ()
    for x in range(lo,n+1):
        for t in partitions(n-x,x):yield (x,)+t

def short_word(parts):
    counts=collections.Counter(parts);blocks={}
    for k,m in counts.items():
        if k==1:blocks[Fraction(1)]=m
        elif k==2:blocks[Fraction(1,3)]=2*m
        else:
            N=2**k-1
            for x in [Fraction(1,N)]+[Fraction(N-2**i,N) for i in range(1,k)]:
                assert x not in blocks;blocks[x]=m
    loc={};i=1
    for x,m in sorted(blocks.items()):loc[x]=list(range(i,i+m));i+=m
    v=[]
    for x in sorted(loc):
        y=abs(2*x-1);target=loc[y]
        assert len(target)==len(loc[x]);v.extend(reversed(target) if 2*x<1 else target)
    assert sorted(v)==list(range(1,i))
    w=[0]*len(v)
    for j,y in enumerate(v,1):w[y-1]=j
    return w

def stats(w):
    return (sum(x>y for j,x in enumerate(w) for y in w[j+1:]),sum(j for j in range(1,len(w)) if w[j-1]>w[j]))
def cycles(w):
    if any(type(x)is not int for x in w) or sorted(w)!=list(range(1,len(w)+1)):return None
    seen=set();lens=[]
    for i in range(1,len(w)+1):
        if i in seen:continue
        j=i;m=0
        while j not in seen:seen.add(j);m+=1;j=w[j-1]
        assert j==i;lens.append(m)
    return sorted(lens)
def accept(root):
    if not isinstance(root,(tuple,list)) or len(root)!=2:return False
    ps,w=root
    if not isinstance(ps,(tuple,list)) or not isinstance(w,(tuple,list)) or not w:return False
    if any(type(x)is not int or x<1 for x in ps) or sum(ps)!=len(w):return False
    c=cycles(w)
    if c!=sorted(ps):return False
    a,b=stats(w);return a==b

def panel():
    good=[]
    for n in range(1,15):
        for ps in partitions(n):
            w=short_word(ps);assert accept([ps,w]),(ps,w)
            good.append({'id':f'P{len(good)+1:04}','n':n,'parts':list(ps),'word':w})
    assert len(good)==507
    bad=[];seen=set()
    def add(cat,p,w):
        root=[list(p),w] if p is not None else w
        sig=json.dumps(root,separators=(',',':'));assert not accept(root),(cat,root)
        if sig in seen:return
        seen.add(sig);bad.append({'id':f'X{len(bad)+1:03}','class':cat,'root':root})
    for cat in ['duplicate','outside','length']:
        start=len(bad)
        for g in good:
            w=g['word'][:];p=g['parts'];n=len(w)
            if n<3:continue
            if cat=='duplicate':w[0]=w[1]
            elif cat=='outside':w[0]=n+1 if len(bad)%2 else 0
            else:w=w[:-1]
            add(cat,p,w)
            if len(bad)-start==20:break
    # Valid permutations whose cycle type or statistics fail, selected by direct oracle only.
    for cat in ['wrong-cycle','unequal-stat']:
        start=len(bad)
        for n in range(3,8):
            for tup in itertools.permutations(range(1,n+1)):
                w=list(tup);c=cycles(w);a,b=stats(w)
                if cat=='wrong-cycle':
                    if a!=b:continue
                    p=next((list(z) for z in partitions(n) if list(z)!=c),None)
                    if p is None:continue
                else:
                    if a==b:continue
                    p=c
                add(cat,p,w)
                if len(bad)-start==20:break
            if len(bad)-start==20:break
    for i in range(1,11):
        if i%3==0:add('malformed',None,i)
        elif i%3==1:add('malformed',None,[[i],[1,[]]])
        else:add('malformed',None,[[0,i],list(range(1,i+1))])
    assert len(bad)>=100 and all(not accept(x['root']) for x in bad)
    return {'good':good,'bad':bad}
if __name__=='__main__':print(json.dumps(panel(),separators=(',',':'),ensure_ascii=False))
