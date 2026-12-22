"""Independent ordinary interning and call-account model, not project execution."""
import hashlib
import json
import random
import time
from collections import Counter
from pathlib import Path

class Node:
    __slots__ = ("key", "name", "left", "right", "height")
    def __init__(self, key, name):
        self.key, self.name = key, name
        self.left = self.right = None
        self.height = 1

def height(x):
    return x.height if x else 0

def refresh(x):
    x.height = 1 + max(height(x.left), height(x.right))

class AVL:
    def __init__(self):
        self.root = None
        self.comparisons = self.turns = self.count = 0

    def compare(self, key, old):
        self.comparisons += 1
        return (key > old) - (key < old)

    def left(self, x):
        y = x.right
        x.right = y.left
        y.left = x
        refresh(x); refresh(y)
        self.turns += 1
        return y

    def right(self, x):
        y = x.left
        x.left = y.right
        y.right = x
        refresh(x); refresh(y)
        self.turns += 1
        return y

    def lookup(self, key):
        x = self.root
        while x is not None:
            sign = self.compare(key, x.key)
            if not sign:
                return x.name
            x = x.left if sign < 0 else x.right
        return None

    def enter(self, key, name):
        # Independent model of a reserved insertion; no physical reservation proof.
        def add(x):
            if x is None:
                return Node(key, name)
            sign = self.compare(key, x.key)
            assert sign, "insert only known fresh content"
            if sign < 0:
                x.left = add(x.left)
            else:
                x.right = add(x.right)
            refresh(x)
            imbalance = height(x.left) - height(x.right)
            if imbalance > 1:
                if height(x.left.left) < height(x.left.right):
                    x.left = self.left(x.left)
                return self.right(x)
            if imbalance < -1:
                if height(x.right.right) < height(x.right.left):
                    x.right = self.right(x.right)
                return self.left(x)
            return x
        self.root = add(self.root)
        self.count += 1

    def verify(self):
        def visit(x, lo, hi):
            if x is None:
                return 0, 0
            assert lo is None or lo < x.key
            assert hi is None or x.key < hi
            left, na = visit(x.left, lo, x.key)
            right, nb = visit(x.right, x.key, hi)
            assert abs(left-right) <= 1
            assert x.height == 1+max(left,right)
            return x.height, na+nb+1
        h,n = visit(self.root,None,None)
        assert n == self.count
        return h

class Existing:
    """Healthy current relationship: natural list, compound content chains.
    Separate illustrative deterministic bucket hash, not native hash timing."""
    def __init__(self):
        self.nat = []
        self.chains = [[] for _ in range(16)]
        self.nc = 0
        self.comparisons = 0

    @staticmethod
    def index(k, size):
        # Explicit finite stable hash for benign model. Full key equality decides.
        digest=hashlib.sha256(repr(k).encode("utf8")).digest()
        return int.from_bytes(digest[:8],"little")%size

    def lookup(self,key):
        entries = self.nat if key[0] == 'nat' else self.chains[self.index(key,len(self.chains))]
        for old,name in entries:
            self.comparisons += 1
            if old == key:
                return name
        return None

    def enter(self,key,name):
        if key[0] == 'nat':
            self.nat.insert(0,(key,name))
            return
        if self.nc >= len(self.chains):
            bigger=[[] for _ in range(2*len(self.chains))]
            for bucket in self.chains:
                for old,n in bucket:
                    bigger[self.index(old,len(bigger))].append((old,n))
            self.chains=bigger
        self.chains[self.index(key,len(self.chains))].append((key,name))
        self.nc += 1

# Tagged immutable name: 0=pool label, 1=formed, 2=builtin.
# Key: ("nat", integer) or ("tuple",0,0,j,names) or ("case",choice,alt,1,names).
def case(tag,alternative,name):
    return ("case",tag,alternative,1,(name,))

def tuplekey(names):
    return ("tuple",0,0,len(names),tuple(names))

def contribution(k):
    return max(1,k[1].bit_length()) if k[0]=='nat' else 1

def grants(req,available):
    deficit=tuple(max(0,q-b) for q,b in zip(req,available))
    return deficit, ('work' if deficit[0] else 'construction' if deficit[1] else None)

def event(index,counter,available,key,req):
    """Logical stage record. The physical schedule and full E2 wire are absent."""
    deficit, axis=grants(req,available)
    if axis:
        return counter,available,(key,req,'cut',axis,deficit,available)
    prior=index.lookup(key)
    on_hit=prior is not None
    if not on_hit:
        counter+=1; prior=(1,counter)
        index.enter(key,prior)
    available=tuple(b-q for q,b in zip(req,available))
    return counter,available,(key,req,'commit',on_hit,prior,available)

def arithmetic(left,right,operation):
    a,b=contribution(left),contribution(right)
    m=max(a,b); p=(2*(a+b+2)).bit_length()
    x,y=left[1],right[1]
    if operation=='compare':
        return (0 if x<y else 2 if x>y else 1),(a+b+3+4*p+1+(2*m if a==b else 0),2)
    z=x+y if operation=='add' else max(0,x-y)
    w=a+b+(m+1 if operation=='add' else a)+2*(m+1)+4*p
    return ('nat',z),(w,max(1,z.bit_length()))

def ordinary_sequences():
    rng=random.Random(2172026)
    stat=Counter()
    trace=hashlib.sha256()
    start=time.monotonic()
    for number in range(10000):
        A,B=Existing(),AVL()
        names={}
        # Pool includes an unused natural; names seeded even without a block.
        for n in (0,1,2,3,4,5,13):
            k=('nat',n); name=(0,'n'+str(n))
            A.enter(k,name); B.enter(k,name); names[name]=k
        rooted_empty=(number%3==0)
        has_none=(number%3!=2)
        if rooted_empty or has_none:
            ename=(0,'root_empty') if rooted_empty else (2,'empty-tuple')
            ek=tuplekey(())
            A.enter(ek,ename); B.enter(ek,ename); names[ename]=ek
        if has_none:
            k=case(0,0,ename); name=(2,'none')
            A.enter(k,name); B.enter(k,name); names[name]=k
        ca=cb=0
        aw= rng.randint(40,220) if number%4==0 else 10000
        ac= rng.randint(1,18) if number%4==1 else 10000
        ga=gb=(aw,ac)
        stat["sequences"]+=1
        for j in range(20):
            choose=rng.randrange(5)
            natural_keys=[v for v in names.values() if v[0]=='nat']
            if choose<=1:
                k,req=arithmetic(rng.choice(natural_keys),rng.choice(natural_keys),'add' if choose==0 else 'sub')
            elif choose==2:
                ids=tuple(rng.choice(tuple(names)) for _ in range(rng.randrange(5)))
                k=tuplekey(ids); size=len(ids)+1; req=(size+sum(contribution(names[n]) for n in ids),size)
            elif choose==3:
                # Existing nonempty tuple arity or fixed benign standalone tuple.
                tuples=[v for v in names.values() if v[0]=='tuple']
                if tuples:
                    arity=rng.choice(tuples)[3]
                    width=max(1,arity.bit_length())
                    k=('nat',arity); req=(width+1,width)
                else:
                    k=tuplekey(()); req=(1,1)
            else:
                if has_none:
                    tag,req=arithmetic(rng.choice(natural_keys),rng.choice(natural_keys),'compare')
                    k=case(1,tag,ename)
                else:
                    k,req=arithmetic(rng.choice(natural_keys),rng.choice(natural_keys),'add')
            ca,ga,row1=event(A,ca,ga,k,req)
            cb,gb,row2=event(B,cb,gb,k,req)
            assert row1==row2 and ca==cb and ga==gb
            trace.update(str((number,j,row1)).encode("utf8")); trace.update(b"\n")
            stat["reached"]+=1
            if row1[2]=='cut':
                stat[row1[3]+"_cuts"]+=1
                break
            name=row1[4]
            if name in names:
                assert names[name]==k
            names[name]=k
            stat["commits"]+=1
            stat["hits" if row1[3] else "misses"]+=1
            stat["natural" if k[0]=='nat' else k[0]]+=1
        assert B.verify()>0
        # Lookup both structures for every resulting name/content, including seeds.
        for n,k in names.items():
            assert A.lookup(k)==B.lookup(k)==n
        stat["final_entries_checked"]+=len(names)
        stat["existing_key_comparisons"]+=A.comparisons
        stat["avl_key_comparisons"]+=B.comparisons
        stat["avl_rotations"]+=B.turns
    return dict(stat,trace_sha256=trace.hexdigest(),elapsed_s=round(time.monotonic()-start,6))

def natural_panel():
    rows=[]
    for n in (10,1000,100000):
        for mode in ('ascending','shuffled'):
            A=Existing() if n<=1000 else None
            B=AVL()
            seq=list(range(n))
            if mode=='shuffled':
                random.Random(217+n).shuffle(seq)
            for j,v in enumerate(seq):
                k=('nat',v); assert B.lookup(k) is None
                if A is not None:
                    assert A.lookup(k) is None
                    A.enter(k,(1,j+1))
                B.enter(k,(1,j+1))
            measured=A.comparisons if A else None
            expected=n*(n-1)//2
            if A: assert measured==expected
            insert_tree_comparisons=B.comparisons
            for j,v in enumerate(seq):
                name=(1,j+1)
                assert B.lookup(('nat',v))==name
                if A: assert A.lookup(('nat',v))==name
            assert not A or A.comparisons==n*n
            rows.append(dict(size=n,order=mode,list_insert_formula=expected,list_insert_measured=measured,
              list_plus_full_hit_formula=n*n,list_plus_full_hit_measured=A.comparisons if A else None,
              avl_insert_comparisons=insert_tree_comparisons,avl_plus_full_hit_comparisons=B.comparisons,
              avl_rotations=B.turns,avl_height=B.verify(),all_names_checked=n))
    return rows

def compound_panel():
    rng=random.Random(217)
    A,B=Existing(),AVL()
    result=Counter()
    for t in range(1000):
        names=tuple((0,"n"+str(rng.randrange(20))) for j in range(2))
        k=tuplekey(names)
        a,b=A.lookup(k),B.lookup(k); assert a==b
        if a is None:
            name=(1,result["misses"]+1); result["misses"]+=1
            A.enter(k,name); B.enter(k,name)
        else:
            result["hits"]+=1
    return dict(result,baseline_chain_comparisons=A.comparisons,avl_comparisons=B.comparisons,
                avl_rotations=B.turns,avl_height=B.verify())

def call_panel():
    rows=[]
    for k in (1,2,10,1000):
        indices=list(range(k))
        random.Random(217+k).shuffle(indices)
        paid_events=tuple(range(1,k+1))
        # All arguments are ordinary distinct producer obligations, although
        # the one logical content reference may occur in all positions.
        logical_names=((0,"n1"),)*k
        assert len(set(paid_events))==k and len(logical_names)==k
        pair=touched=0
        for j,index in enumerate(indices):
            for prior in indices[:j]:
                assert index!=prior; pair+=1
        occupied=bytearray(k)
        for index in indices:
            assert not occupied[index]
            occupied[index]=1; touched+=1
        for index in indices:
            occupied[index]=0
        assert not any(occupied)
        assert pair==k*(k-1)//2
        rows.append(dict(positions=k,pair_tests=pair,linear_membership_checks=touched,
                         scratch_sets=k,scratch_clears=k,distinct_producer_assignments=k,
                         content_names=1))
    # Arithmetic bound only, not large-input call test.
    rows.append(dict(positions=100000,pair_tests_formula=100000*99999//2,
                     linear_membership_formula=100000,native="NOT RUN"))
    return rows

def main():
    data={"scope":"independent logical model; no native, real allocator, wire, or fault reproduction",
          "short":ordinary_sequences(),"natural_panel":natural_panel(),
          "normal_tuple_panel":compound_panel(),"normal_call_panel":call_panel()}
    print(json.dumps(data,indent=2,sort_keys=True))
if __name__=="__main__":
    main()
