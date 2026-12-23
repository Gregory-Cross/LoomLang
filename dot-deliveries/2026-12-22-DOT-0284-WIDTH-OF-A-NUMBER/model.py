"""Frozen ordinary finite arithmetic/record model; no installed Loom execution."""
import csv,json
from pathlib import Path
P=Path(__file__).resolve().parent
count=0
CAP=100000
B=lambda x:max(1,x.bit_length())
def inv(op,x,y=None):
    a=B(x)
    if op=='width':return 1+B(a),B(a),a
    if op=='index-low':
        h=B(a);i=next((j for j in range(a) if (x>>j)&1),a)
        return a+h+4*B(2*(a+2))+2*(a+1),B(i),i
    b=B(y);m=max(a,b);p=B(2*(a+b+2))
    if op=='add':z=x+y;w=a+b+3*(m+1)+4*p
    elif op=='sub':z=max(0,x-y);w=a+b+a+2*(m+1)+4*p
    elif op=='cmp':return a+b+4+4*p+(2*m if a==b else 0),2,(0 if x<y else 1 if x==y else 2)
    elif op=='xor':z=x^y;w=a+b+m+4*p+2*(m+1)
    elif op=='and':z=x&y;w=a+b+min(a,b)+4*p+2*(m+1)
    elif op=='shr':
        r=max(1,a-(0 if b==1 else 2**(b-1)))
        z=x>>y;w=a+b+2*r+4*B(2*(a+2))+(b if b<=B(a) else 0)
    else:raise ValueError(op)
    return w,B(z),z

class Meter:
    def __init__(self):self.w=0;self.c=0;self.n=0;self.prims=0
    def charge(self,w,c,n=1):
        global count
        count+=n;assert count<=CAP,'CAPPED'
        self.w+=w;self.c+=c;self.n+=n
    def read(self,n=1):self.charge(n,0,n)
    def op(self,op,x,y=None):
        w,c,z=inv(op,x,y);self.charge(w,c);self.prims+=1;return z
    def cons(self,i):self.charge(B(i)+4,3);self.charge(3,2)
    def ret(self):return [self.w,self.c,self.n,self.prims]

def low(x,arm):
    assert x>0
    m=Meter()
    if arm=='B':
        p=x;j=0
        while True:
            m.read(2);s=m.op('and',p,1);m.read();t=m.op('cmp',s,0)
            if t!=1:m.read();return j,m.ret()
            m.read(2);p=m.op('shr',p,1)
            m.read(2);j=m.op('add',j,1);m.read() # call
    elif arm in ('width-xor','width-singleton'):
        m.read(2);t=m.op('sub',x,1);m.read(2);z=m.op('xor',x,t)
        if arm=='width-singleton':m.read();z=m.op('and',x,z)
        a=m.op('width',z);m.read();i=m.op('sub',a,1);return i,m.ret()
    else:
        m.read();return m.op('index-low',x),m.ret()

def walkmask(x):
    m=Meter();out=[]
    while True:
        m.read(2)
        if m.op('cmp',x,0)==1:m.read();return out,m.ret()
        m.read(2);t=m.op('sub',x,1)
        m.read(2);z=m.op('xor',x,t);a=m.op('width',z);m.read();i=m.op('sub',a,1)
        m.read(1);out.append(i)
        m.read(2);x=m.op('and',x,t);m.read();m.cons(i)

def walklist(s):
    m=Meter()
    for i in s:
        m.read();m.read(2);m.charge(3,0);m.read(2);m.charge(3,0);m.read();m.cons(i)
    m.read(2)
    return list(s),m.ret()

def outcome(z,kind,grant,hook=None):
    # Primitive occurrence only, pre-attempt prefix treated as paid separately.
    a=B(z) if kind=='natural' else None
    value=a if a is not None else 'none'
    w,c=(1+B(a),B(a)) if a is not None else (2,0)
    W,C=grant
    if hook=='before-quote':
        return dict(grant=grant,hook=hook,fragments=[],end='host-stop',result=None,debit=[0,0],remaining=grant,request=None,headers_read=[],outstanding_at_stop=[0,0],released=[0,0])
    record=dict(grant=grant,hook=hook,request=[w,c],deficits=[max(0,w-W),max(0,c-C)],checked_kind=kind,checked_width=a,headers_read=['kind']+(['width'] if a is not None else []),basis='validated-header',payload_reads=0)
    check='PairCheck' if a is not None else 'WorkCheck'
    record.update(fragments=['Quote',check],end='work' if W<w else 'construction' if C<c else 'return',result=None,debit=[0,0],remaining=grant,outstanding_at_stop=[0,0],released=[0,0])
    if W<w or C<c:return record
    record['fragments']+=['FullHold']
    if hook=='hold':
        record.update(end='host-stop',outstanding_at_stop=[w,c],released=[w,c])
        record['fragments']+=['HostStop','Release'];return record
    record['fragments']+=['Stage','Commit']
    record.update(end='host-stop' if hook=='commit' else 'return',result=None if hook=='commit' else value,committed_value=value,debit=[w,c],remaining=[W-w,C-c])
    return record

FROZEN=[0,1,2,3,4,7,8,9,15,16,17,30,31,32,33,2**31-1,2**31,2**31+1,2**32-1,2**32,2**32+1,2**63-1,2**63,2**63+1,2**64-1,2**64,2**64+1,2**95-1,2**95,2**96]
records=[]
for idx,x in enumerate(FROZEN):
    w,c,a=inv('width',x)
    # Proposed 32-bit result limb emission follows C text, independently uses shifts by one only.
    z=a;limbs=[]
    for _ in range((c-1)//32+1):
        v=0
        for j in range(32):v|=(z&1)<<j;z>>=1
        limbs.append(v)
    assert z==0
    variants=[(None,[w,c]),(None,[w-1,c]),(None,[w,c-1]),(None,[w-1,c-1]),(None,[w+2,c+3]),('before-quote',[w,c]),('hold',[w,c]),('commit',[w,c])]
    records.append(dict(case=f'N{idx+1:02d}',kind='natural',operand=x,width=a,invoice=[w,c],emitted_limbs=limbs,variants=[outcome(x,'natural',g,h) for h,g in variants]))
for kind in ['tuple','case']:
    records.append(dict(case=kind,kind=kind,invoice=[2,0],variants=[outcome(None,kind,[2,0]),outcome(None,kind,[1,0])]))
(P/'CASES.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in records))

lows=[];walks=[]
for x in range(256):
    positions=[i for i in range(8) if (x>>i)&1]
    if x:
        outputs={arm:low(x,arm) for arm in ['B','width-xor','width-singleton','index-low']}
        assert all(v[0]==positions[0] for v in outputs.values())
        lows.append(dict(x=x,i=positions[0],arms={a:v[1] for a,v in outputs.items()}))
    wm=walkmask(x);wl=walklist(positions)
    assert wm[0]==wl[0]==positions
    walks.append(dict(x=x,positions=positions,mask=wm[1],cons=wl[1]))
(P/'LOW.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in lows))
(P/'WALKS.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in walks))
# Density illustrations are arithmetic models of the exact row recurrence, not real programs.
density=[]
for n in [8,16,32,64]:
    for k in [1,2,n//2,n]:
        for where in ['low','high']:
            pos=list(range(k)) if where=='low' else list(range(n-k,n))
            x=sum(1<<i for i in pos)
            wm=walkmask(x);wl=walklist(pos)
            assert wm[0]==wl[0]==pos
            density.append(dict(n=n,k=k,where=where,width=B(x),mask=wm[1],cons=wl[1],mask_initial_C=B(x),tuple_initial_C=k+1,labels_plus_tuple_C=k+1+sum(B(i) for i in pos)))
(P/'DENSITY.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in density))
result=dict(cases=len(records),variants=sum(len(r['variants']) for r in records),low_cases=len(lows),walk_cases=len(walks),density=len(density),event_count=count,event_cap=CAP,low_width_xor_lower_W=sum(r['arms']['width-xor'][0]<r['arms']['B'][0] for r in lows),low_width_xor_equal_W=sum(r['arms']['width-xor'][0]==r['arms']['B'][0] for r in lows),low_index_lower_W=sum(r['arms']['index-low'][0]<r['arms']['width-xor'][0] for r in lows),mask_walk_lower_W=sum(r['mask'][0]<r['cons'][0] for r in walks),mask_walk_lower_C=sum(r['mask'][1]<r['cons'][1] for r in walks))
(P/'COUNTS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
