"""Small abstract catalogue models. No parser or native runtime; mathematical naturals."""
from dataclasses import dataclass
from itertools import product
from collections import Counter
import json, random

MASK=(1<<64)-1
def mixed(h,x): return ((h ^ x)*1099511628211)&MASK
def text_hash(s):
    h=1469598103934665603
    for b in s.encode('utf-8'): h=mixed(h,b)
    return h^(h>>32)
def content_hash(k):
    kind=k[0]
    if kind==0:
        h=0
        z=k[1]
        while True:
            h=mixed(h,z&0xffffffff);z>>=32
            if not z: break
    elif kind==1:
        ch=k[1];h=len(ch)
        for i in ch: h=mixed(h,i)
    else:
        h=1
        for t in k[1:4]: h=mixed(h,text_hash(t))
        h=mixed(h,k[4])
    return h^(h>>32)
def table_size(n):
    s=16
    while s<2*n:s*=2
    return s

@dataclass
class Entry:
    label:str
    kind:str
    body:object

def slots(e):
    return e.body if e.kind=='tuple' else [e.body[3]] if e.kind=='case' else []
def value_key(e, children):
    if e.kind in ('decimal','bits'):
        if e.kind=='decimal': return (0,e.body)
        return (0,sum((x=='1')<<i for i,x in enumerate(e.body)))
    if e.kind=='tuple':return (1,tuple(children))
    return (2,*e.body[:3],children[0])

class HashIndex:
    # Exact insertion-only source probing on mathematical equality keys,
    # not actual native table, parsing, or memory use.
    def __init__(self,n,hash_fn):
        self.tab=[None]*table_size(n);self.hash_fn=hash_fn;self.comps=0
    def find(self,k):
        i=self.hash_fn(k)&(len(self.tab)-1)
        while self.tab[i] is not None:
            self.comps+=1
            if self.tab[i][0]==k:return self.tab[i][1]
            i=(i+1)&(len(self.tab)-1)
        return None
    def put(self,k,v):
        i=self.hash_fn(k)&(len(self.tab)-1)
        while self.tab[i] is not None:
            self.comps+=1
            if self.tab[i][0]==k:return False
            i=(i+1)&(len(self.tab)-1)
        self.tab[i]=(k,v);return True

class Node:
    def __init__(self,k,v):self.k=k;self.v=v;self.left=None;self.right=None;self.h=1
def h(n):return n.h if n else 0
def fix(n):n.h=max(h(n.left),h(n.right))+1;return n
def rotate_l(x):
    y=x.right;x.right=y.left;y.left=fix(x);return fix(y)
def rotate_r(y):
    x=y.left;y.left=x.right;x.right=fix(y);return fix(x)
def balanced(n):
    fix(n)
    if h(n.left)-h(n.right)>1:
        if h(n.left.left)<h(n.left.right):n.left=rotate_l(n.left)
        return rotate_r(n)
    if h(n.right)-h(n.left)>1:
        if h(n.right.right)<h(n.right.left):n.right=rotate_r(n.right)
        return rotate_l(n)
    return n
class AVL:
    def __init__(self,n,hf):self.root=None;self.comps=0
    def cmp(self,a,b):self.comps+=1;return (a>b)-(a<b)
    def find(self,k):
        x=self.root
        while x:
            d=self.cmp(k,x.k)
            if d==0:return x.v
            x=x.left if d<0 else x.right
        return None
    def put(self,k,v):
        def insert(x):
            if not x:return Node(k,v),True
            d=self.cmp(k,x.k)
            if d==0:return x,False
            if d<0:x.left,ok=insert(x.left)
            else:x.right,ok=insert(x.right)
            return balanced(x),ok
        self.root,ok=insert(self.root);return ok
    def check(self):
        def rec(x,lo,hi):
            if not x:return 0
            assert lo is None or lo<x.k
            assert hi is None or x.k<hi
            a,b=rec(x.left,lo,x.k),rec(x.right,x.k,hi)
            assert abs(a-b)<=1 and x.h==max(a,b)+1
            return x.h
        rec(self.root,None,None)

# Concurrent typedef/caller changes are deliberately not modeled. This
# stack emulates source descend's retry of a slot upon returning from child.
def run(entries,admissions,offered,literals,reserved,index):
    n=len(entries)
    keys=index(n,text_hash);handles=index(len(admissions),text_hash);contents=index(n,content_hash)
    state=[0]*n;finished=[];children=[[] for _ in entries]
    def result(category,loc=None,detail=None):
        if index is AVL:
            keys.check();handles.check();contents.check()
        return (category,loc,detail,tuple(finished)),(keys.comps,handles.comps,contents.comps)
    for i,e in enumerate(entries):
        if not keys.put(e.label,i):return result('duplicate label',i)
    for i,(handle,label) in enumerate(admissions):
        if not handles.put(handle,i):return result('duplicate handle',i)
    for root in range(n):
        if state[root]==2:continue
        stack=[[root,0]];state[root]=1
        while stack:
            i,k=stack[-1];e=entries[i];ss=slots(e)
            if k==len(ss):
                if not contents.put(value_key(e,children[i]),i):return result('duplicate content',i)
                finished.append(i);state[i]=2;stack.pop();continue
            j=keys.find(ss[k])
            if j is None:return result('dangling slot',(i,k))
            if state[j]==1:return result('cyclic slot',(i,k))
            if state[j]==2:
                children[i].append(j);stack[-1][1]+=1
            else:state[j]=1;stack.append([j,0])
    for i,(_,ref) in enumerate(admissions):
        if keys.find(ref) is None:return result('dangling admission',i)
    target=handles.find(offered)
    offer=keys.find(admissions[target][1]) if target is not None else None
    for kind,refs in [('literal',literals),('reserved',reserved)]:
        for i,ref in enumerate(refs):
            if keys.find(ref) is None:return result('dangling '+kind,i)
    return result('catalogue valid',None,offer)

# Independent oracle: recursive, recomputes full denotation after child DFS,
# scans exact mathematical keys. No use of the two candidate index classes
# or their key constructors. This recursion is only for tiny abstract input.
def oracle(entries,admissions,offered,literals,reserved):
    seen={};hs={};fin=[];terms={};open_=set();classes=set()
    def ans(k,l=None,d=None):return k,l,d,tuple(fin)
    for i,entry in enumerate(entries):
        if entry.label in seen:return ans('duplicate label',i)
        seen[entry.label]=i
    for i,(h,ref) in enumerate(admissions):
        if h in hs:return ans('duplicate handle',i)
        hs[h]=ref
    class Fault(Exception):pass
    def rec(i):
        if i in terms:return terms[i]
        open_.add(i);e=entries[i]
        def child(label,k):
            if label not in seen:raise Fault('dangling slot',(i,k))
            j=seen[label]
            if j in open_:raise Fault('cyclic slot',(i,k))
            return rec(j)
        if e.kind=='decimal':term=('N',e.body)
        elif e.kind=='bits':term=('N',int(e.body[::-1],2))
        elif e.kind=='tuple':term=('T',tuple(child(label,k) for k,label in enumerate(e.body)))
        else:term=('C',e.body[0],e.body[1],e.body[2],child(e.body[3],0))
        if term in classes:raise Fault('duplicate content',i)
        open_.remove(i);classes.add(term);terms[i]=term;fin.append(i);return term
    try:
        for i in range(len(entries)):rec(i)
    except Fault as ex:return ans(*ex.args)
    for i,(_,ref) in enumerate(admissions):
        if ref not in seen:return ans('dangling admission',i)
    for i,ref in enumerate(literals):
        if ref not in seen:return ans('dangling literal',i)
    for i,ref in enumerate(reserved):
        if ref not in seen:return ans('dangling reserved',i)
    return ans('catalogue valid',None,seen[hs[offered]] if offered in hs else None)

def label(i):return 'v'+str(i)
def options(i):
    prev=label(i-1) if i else 'missing'
    bodies=[('decimal',0),('bits','0'),('decimal',1),('tuple',[]),('tuple',[prev]),('case',('C','2','0',label(i)))]
    return [Entry(l,k,b) for l,(k,b) in product((label(i),label(i-1) if i else 'alt'),bodies)]
def exhaustive():
    for n in range(5):
        for es in product(*(options(i) for i in range(n))):
            yield list(es), [('h',es[0].label)] if n else [], 'h', [es[0].label] if n else [], []
def random_cases():
    rng=random.Random(2912026)
    for step in range(10000):
        n=rng.randrange(9)
        es=[]
        for i in range(n):
            k=rng.choice(('decimal','bits','tuple','case'))
            if k=='decimal':b=rng.randrange(8)
            elif k=='bits':b=bin(rng.randrange(8))[2:][::-1]
            elif k=='tuple':b=[label(rng.randrange(i)) for _ in range(rng.randrange(3))] if i else []
            else:
                if not i:k='decimal';b=step%7
                else:b=('C','2',str(rng.randrange(2)),label(rng.randrange(i)))
            es.append(Entry(label(i),k,b))
        a=[('h',label(0))] if n else []
        l=[label(n-1)] if n else []
        r=[label(0)] if n else []
        # Fixed small, typed validation controls. No host/real parser fault.
        fault=step%10
        if fault==1 and n>1:es[-1].label=es[0].label
        if fault==2 and n:a.append(('h',label(n-1)))
        if fault==3 and n:es[-1].kind='tuple';es[-1].body=['missing']
        if fault==4 and n:es[-1].kind='case';es[-1].body=('C','2','0',label(n-1))
        if fault==5 and n>1:es[-1].kind=es[0].kind;es[-1].body=es[0].body
        if fault==6:a.append(('extra','missing'))
        if fault==7:l.append('missing')
        if fault==8:r.append('missing')
        if fault==9:
            a.append(('extra','missing'))
            if n:a.append(('h','missing'))
        # Permutation makes finish order differ from row order, without
        # altering child references or constructing large admissions.
        rng.shuffle(es)
        yield es,a,'h',l,r

def main():
    summary={}
    cap=400000
    total=0
    for name, cases in [('exhaustive',exhaustive()),('random',random_cases())]:
        counts=Counter();hc=[0,0,0];ac=[0,0,0];cases_n=Counter()
        for case in cases:
            total+=1;assert total<=cap,'CAPPED'
            x,xx=run(*case,HashIndex)
            y,yy=run(*case,AVL)
            z=oracle(*case)
            if not x==y==z:raise AssertionError((case,x,y,z))
            counts[x[0]]+=1;cases_n[len(case[0])]+=1
            hc=[a+b for a,b in zip(hc,xx)];ac=[a+b for a,b in zip(ac,yy)]
        summary[name]={'counts':dict(counts),'by_n':dict(cases_n),'source_model_comparisons':hc,'avl_comparisons':ac}
    summary['total']=total;summary['cap']=cap;summary['all_agree']=True
    print(json.dumps(summary,indent=2,sort_keys=True))
    with open('RESULTS.json','w') as f:json.dump(summary,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
