"""Independent references model and ordinary small bookkeeping examples only."""
from collections import deque
from itertools import product
from random import Random
import json
import time

def reach(edges, roots):
    # Iterative mathematical oracle independent of reference counts and slot drains.
    seen=set(roots)
    todo=list(seen)
    while todo:
        a=todo.pop()
        for b in edges[a]:
            if b not in seen:
                seen.add(b);todo.append(b)
    return seen

def roots_of(edges):
    owned={b for row in edges for b in row}
    return [k for k in range(len(edges)) if k not in owned]

def init(edges, root):
    ref=[0]*len(edges)
    for v in root:ref[v]+=1
    for row in edges:
        for v in row:ref[v]+=1
    assert all(ref)
    return ref

def fast_current(edges):
    """Specialized exact healthy current-walk model for simple ordered small DAGs.
    State: root count list, live set bitmask, intrusive stack links and cursor.
    Independent oracle computes closure by reverse topological propagation.
    """
    n=len(edges)
    roots=roots_of(edges);ref=init(edges,roots);live=(1<<n)-1
    slots_released=expired_count=0
    pending_mask=sum(1<<v for v in roots)
    for holder in reversed(roots):
        pending_mask&=~(1<<holder)
        ref[holder]-=1
        top=-1
        links=[-1]*n;cursor=[0]*n
        if ref[holder]==0:
            if edges[holder]: top=holder
            else: live^=1<<holder;expired_count+=1
        while top>=0:
            t=top
            j=cursor[t]
            if j==len(edges[t]):
                top=links[t]
                assert live&(1<<t) and ref[t]==0
                live^=1<<t;expired_count+=1
            else:
                v=edges[t][j];cursor[t]+=1
                assert live&(1<<v) and ref[v]>0
                ref[v]-=1;slots_released+=1
                if not ref[v]:
                    if edges[v]: links[v]=top;top=v
                    else: live^=1<<v;expired_count+=1
        want=pending_mask
        # Independent topological root reachability at this boundary.
        for u in range(n-1,-1,-1):
            if want&(1<<u):
                for v in edges[u]:want|=1<<v
        assert want==live
    assert live==0 and not any(ref)
    assert slots_released==sum(map(len,edges)) and expired_count==n

def census():
    counts=[]
    # Each binary mask gives exactly one DAG in this topological ordering.
    for n in range(8):
        m=n*(n-1)//2
        # Convert source-row slots from independent row masks. All outgoing
        # edges are to smaller indices, so a cyclic shape cannot occur.
        row_options=[tuple(tuple(j for j in range(i) if mask>>j&1)
                           for mask in range(1<<i)) for i in range(n)]
        count=0
        for edges in product(*row_options):
            fast_current(edges)
            count+=1
        assert count==1<<m
        counts.append(count)
        print("simple DAG census",n,count,flush=True)
    assert sum(counts)==2131020
    return counts

class Model:
    """General small ownership bookkeeper: CURRENT, DEFERRED-LIFO or FIFO.
    In this abstract model each action is a slot debit or zero-owned expiry;
    the current runtime's immediate leaf expiry remains part of its full drain.
    """
    def __init__(self,edges,roots,arm):
        self.edges=tuple(tuple(row) for row in edges)
        self.slots=[list(row) for row in edges]
        self.roots=list(roots);self.ref=init(edges,roots)
        self.state=['live']*len(edges)
        self.pending=deque()
        self.peak_pending=0
        self.peak_allocated=0
        self.arm=arm
        self.slot_steps=self.expiries=0
        self.cursor=[0]*len(edges)
        self.max_slice=0
        self.expired=[]
        self.audit()
    def audit(self):
        actual=[0]*len(self.edges)
        for v in self.roots:actual[v]+=1
        for row in self.slots:
            for v in row:
                if v is not None:actual[v]+=1
        assert actual==self.ref
        assert set(self.pending)=={v for v,s in enumerate(self.state) if s=='dying'}
        assert len(self.pending)==len(set(self.pending))
        for v,s in enumerate(self.state):
            if s=='live':assert self.ref[v]>0 and self.slots[v]==list(self.edges[v])
            elif s=='dying':
                assert not self.ref[v]
                j=self.cursor[v]
                assert self.slots[v][:j]==[None]*j and self.slots[v][j:]==list(self.edges[v][j:])
            else:assert s=='freed' and not self.ref[v] and all(c is None for c in self.slots[v])
        live_alloc={v for v,s in enumerate(self.state) if s!='freed'}
        assert reach(self.edges,self.roots)<=live_alloc
        self.peak_allocated=max(self.peak_allocated,len(live_alloc))
    def expire(self,v):
        assert self.state[v]=='dying' and self.ref[v]==0 and all(x is None for x in self.slots[v])
        self.state[v]='freed';self.expiries+=1;self.expired.append(v)
    def debit(self,v):
        assert self.state[v]=='live' and self.ref[v]>0
        self.ref[v]-=1
        if not self.ref[v]:
            self.state[v]='dying'
            if self.arm=='current' and not self.edges[v]:
                self.expire(v)
            else:
                self.pending.append(v)
                self.peak_pending=max(self.peak_pending,len(self.pending))
    def remove(self,v):
        self.roots.remove(v);self.debit(v);self.audit()
    def drain_slice(self,k):
        used=0
        # CURRENT and deferred LIFO use top; FIFO uses head.
        while self.pending and used<k:
            t=self.pending[0] if self.arm=='fifo' else self.pending[-1]
            j=self.cursor[t]
            if j==len(self.slots[t]):
                if self.arm=='fifo':self.pending.popleft()
                else:self.pending.pop()
                self.expire(t)
            else:
                v=self.slots[t][j];assert v is not None
                self.slots[t][j]=None;self.cursor[t]+=1
                self.slot_steps+=1;self.debit(v)
            used+=1
            self.audit()
        self.max_slice=max(self.max_slice,used)
        return used
    def quiescent(self):
        assert not self.pending
        assert {v for v,s in enumerate(self.state) if s=='live'}==reach(self.edges,self.roots)
        assert self.expiries==len(set(self.expired))
    def done(self):
        assert not self.roots and not self.pending and not any(self.ref)
        assert self.expiries==len(self.edges) and self.slot_steps==sum(map(len,self.edges))

def one_panel(edges,roots,order):
    stats={}
    for arm in ['current','deferred','fifo']:
        m=Model(edges,roots,arm)
        for v in order:
            m.remove(v)
            while m.pending:
                m.drain_slice(10**6 if arm=='current' else 3)
            m.quiescent()
        m.done()
        if arm!='current':assert m.max_slice<=3
        stats[arm]=(m.peak_pending,m.max_slice,m.expiries,m.slot_steps)
    return stats

def random_panel():
    rng=Random(2832026);cases=2000;aliases=0;shared=0;stats={}
    for i in range(cases):
        n=rng.randint(1,18)
        edges=tuple(tuple(rng.randrange(u) for _ in range(rng.randint(0,min(8,2*u)))) if u else () for u in range(n))
        aliases+=any(len(row)!=len(set(row)) for row in edges)
        inbound=[0]*n
        for row in edges:
            for v in row:inbound[v]+=1
        shared+=any(k>1 for k in inbound)
        roots=roots_of(edges)+[rng.randrange(n) for _ in range(rng.randint(0,4))]
        order=roots.copy();rng.shuffle(order)
        record=one_panel(edges,roots,order)
        for arm,vec in record.items():
            cur=stats.get(arm,(0,0,0,0))
            stats[arm]=(max(cur[0],vec[0]),max(cur[1],vec[1]),cur[2]+vec[2],cur[3]+vec[3])
    print("random DAGs",cases,"aliases",aliases,"multiple_incoming_slots",shared,"peak_pending,max_slice,total_expiry,total_slots",stats,flush=True)
    return dict(cases=cases,aliases=aliases,shared=shared,stats=stats)

def wide_and_chain():
    # Benign toy shapes only.
    for k in range(65):
        edges=((),tuple([0]*k))
        roots=roots_of(edges);one_panel(edges,roots,list(reversed(roots)))
    for n in range(1,33):
        edges=((),)+tuple((u-1,) for u in range(1,n))
        one_panel(edges,[n-1],[n-1])
    print("wide toy widths 0..64; small abstract chains 1..32 PASS",flush=True)
    # Symbolic formula instantiation. No deep graph object, recursion, native program, or allocation.
    n=100000
    symbol=dict(vertices=n,edges=n-1,zero_owned_expiries=n,total_internal_decrements=n-1,
                compound_stack_pushes=n-1,compound_stack_pops=n-1,release_loop_iterations=2*n-2)
    print("symbolic only, not a graph run:",symbol,flush=True)
    return symbol

def transcript_audit(edges,items):
    """Check semantic ledger on a two-node toy, from ownership counts, not implementation."""
    ref=[0]*len(edges);root={1};slots={(a,i):b for a,row in enumerate(edges) for i,b in enumerate(row)};dead=set()
    for v in root:ref[v]+=1
    for v in slots.values():ref[v]+=1
    for event in items:
        kind=event[0]
        if kind=='root':
            v,=event[1:];assert v in root
            root.remove(v);ref[v]-=1
        elif kind=='slot':
            a,i=event[1:]
            assert ref[a]==0 and a not in dead and (a,i) in slots
            v=slots.pop((a,i)); assert v not in dead and ref[v]>0
            ref[v]-=1
        elif kind=='expire':
            v,=event[1:]
            assert v not in dead and ref[v]==0 and not any(a==v for a,i in slots)
            dead.add(v)
        else: raise AssertionError("unknown event")
        assert all(v>=0 for v in ref)
    assert dead==set(range(len(edges))) and not root and not slots and not any(ref)

def controls():
    edges=((),(0,0));good=[('root',1),('slot',1,0),('slot',1,1),('expire',0),('expire',1)]
    transcript_audit(edges,good)
    wrong={
       'expire_while_owned':[('root',1),('slot',1,0),('expire',0),('slot',1,1),('expire',1)],
       'omit_slot_debit':[('root',1),('slot',1,0),('expire',1),('expire',0)],
       'duplicate_slot_debit':[('root',1),('slot',1,0),('slot',1,0),('slot',1,1),('expire',0),('expire',1)],
       'retain_a_slot_on_expiry':[('root',1),('expire',1),('slot',1,0),('slot',1,1),('expire',0)],
       'omit_doomed_expiry':good[:-1]}
    for label,tape in wrong.items():
        try:transcript_audit(edges,tape)
        except AssertionError:print("toy ledger refused",label,flush=True)
        else:raise AssertionError(label)
    return sorted(wrong)

if __name__=='__main__':
    t=time.monotonic()
    small=census()
    random=random_panel()
    symbol=wide_and_chain()
    ctrl=controls()
    print("elapsed_seconds",round(time.monotonic()-t,3),flush=True)
    result=dict(census_per_n=small,empty_and_nonempty=sum(small),random=random,symbolic=symbol,controls=ctrl)
    with open("RESULTS.json","w") as f:json.dump(result,f,indent=2);f.write("\n")
    print("PASS, all frozen cases completed",flush=True)
