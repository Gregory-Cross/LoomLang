"""Independent reading of 0415 E4-b: mathematical values and quote fields.
No candidate implementation or record generator imports."""
from itertools import product
import json
OPS=('and','or','xor','shl','shr','mul','divmod')
def is_nat(x):return type(x) is int and x>=0
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if is_nat(x) else 1
def division_rounds(x,y):
    """Count primitive schedule actions from actual branch choices."""
    a,b=bits(x),bits(y)
    assert y>0 and a>=b
    B=b+1;K=a-b+1
    # initial B-slot load (prefix, then padded zero positions).
    s=x>>K; q=0;tally=B
    assert 0<=s<y
    trace=[]
    for k in range(K-1,-1,-1):
        old=s
        # B-slot shift, B-slot compare; next bit inserted.
        z=2*s+((x>>k)&1)
        assert z<2**B
        tally+=2*B
        take=z>=y
        s=z-y if take else z
        if take:tally+=B
        q=2*q+int(take);tally+=1
        assert 0<=s<y
        trace.append(dict(k=k,old=old,z=z,take=int(take),remainder=s))
    tally+=b
    return dict(quotient=q,remainder=s,pass_actions=tally,actual_actions=2*tally+3,
                rounds=trace,skipped=2*B*(K-q.bit_count()))

def calc(op,x,y,policy='review',remaining_work=None,max_shift_output=1000000):
    """Quote only natural outputs plus wrong kind. policy review|draft.
    For huge output return result=None and explicit withheld, avoid computing
    value not required by refused/certified quote. Wrong kind uses admitted none."""
    assert op in OPS and policy in ('review','draft')
    if not (is_nat(x) and is_nat(y)):
        return dict(row=op+'.wrong-kind',work=h(x)+h(y)+1,construction=0,result='none',
                    new_values=0,gamma=1,route='wrong-kind')
    a,b=bits(x),bits(y);m=max(a,b)
    pw=bits(2*(a+b+2));alpha=a+b;result=None;new=1
    meta=dict(a=a,alpha=alpha,b=b);route=op+'.natural'
    if op=='mul':
        R=a+b;T=8*pw;g=2*(a*b+R);result=x*y;c=bits(result)
    elif op=='divmod':
        meta['classification']='zero' if y==0 else 'positive'
        meta['method']='validated-width' if b>=2 else 'zero-mark'
        if y==0:
            route='divmod.zero';R=3;T=0;g=1;c=3;result=[0,x];new=1
        else:
            q,r=divmod(x,y);result=[q,r];c=3+bits(q)+bits(r);new=3
            meta.update(K=max(1,a-b+1),L=min(a,b))
            if a<b:
                route='divmod.short';R=a+4;T=8*pw;g=2*R
                assert q==0 and r==x and c==R
            else:
                route='divmod.funded';B=b+1;K=a-b+1;R=a+4;T=B+8*pw;g=2*B+2*K*(3*B+1)+2*b+3
                count=division_rounds(x,y)
                assert (q,r)==(count['quotient'],count['remainder'])
                assert count['actual_actions']+count['skipped']==g
                meta['actual_actions']=count['actual_actions'];meta['skipped']=count['skipped']
    elif op=='shl':
        if remaining_work is not None and b>=bits(remaining_work)+2:
            return dict(row=route,work=None,construction=None,result=None,new_values=0,certified=True,
                        e4_price=dict(meta,route=route))
        # b is operand WIDTH. Avoid constructing astronomical quote if it
        # already exceeds this tool's explicit bounded panel; no semantic verdict.
        if b>max_shift_output:raise OverflowError('oracle quote cap; NOT RUN')
        R=a+(1<<b)-1;pw=bits(2*(R+2));T=4*pw;g=b+1+R
        c=1 if x==0 else a+y
        result=0 if x==0 else (x<<y if c<=max_shift_output else None)
    elif op=='shr':
        pw=bits(2*(a+2));T=4*pw
        if b>bits(a):R=1;g=1;result=0;c=1;meta['header_size']=True
        else:
            L=0 if b==1 else 1<<(b-1);R=max(1,a-L);g=b+R;result=(x>>y if y<a else 0);c=max(1,a-y)
            assert c==bits(result)
    else:
        R=min(a,b) if op=='and' else m;T=4*pw
        g=R+1 if policy=='review' else 2*(m+1)
        result={'and':x&y,'or':x|y,'xor':x^y}[op];c=bits(result)
    assert 0<=c<=R
    return dict(row=route,work=alpha+R+T+g,construction=c,result=result,new_values=new,gamma=g,
                e4_price=dict(meta,R=R,T=T,p=pw,gamma=g,route=route))
def price(op,x,y,policy='review'):
    r=calc(op,x,y,policy)
    return r['row'],r['work'],r['construction'],r['result']

def ranges(op,x,y,which='size',refs=('x','y')):
    """Page-defined digit-range records, not actual physical reads."""
    assert which in ('size','emission')
    if not(is_nat(x) and is_nat(y)):return None
    a,b=bits(x),bits(y); q=calc(op,x,y)
    c=q['construction'];out=[]
    def put(pos,first,last,sweep):out.append(dict(position=pos,reference=refs[pos-1],first=first,last=last,sweep=sweep))
    if op=='divmod':
        if y==0:return None
        if a<b:
            if which=='emission':put(1,a-1,0,'remainder-emission')
            else:return None
        else:
            put(1,a-1,0,'dividend');put(2,b-1,0,'compare')
            if x//y>0:put(2,0,b-1,'subtract')
    elif op=='mul':
        put(1,0,(a if which=='size' else min(a,c))-1,'column')
        put(2,0,(b if which=='size' else min(b,c))-1,'column')
    elif op=='shl':
        if which=='size':
            put(2,b-1,0,'amount')
            if a==1:put(1,0,0,'zero-test')
        elif x!=0:put(1,0,a-1,'copy')
    elif op=='shr':
        if which=='size':
            if b>bits(a):return None
            put(2,b-1,0,'amount')
        elif y<a:put(1,y,a-1,'copy')
    else:
        t=min(a,b) if op=='and' else max(a,b)
        for pos,v in ((1,a),(2,b)):
            if which=='size':
                if min(t,v)>=c:put(pos,min(t,v)-1,c-1,'column')
            else:put(pos,0,min(c,v)-1,'column')
    return out

def formed(op,x,y,next_k=1,dividend_ref='x'):
    """Fresh computed values incl zero; divmod.zero exception."""
    if not(is_nat(x) and is_nat(y)):return dict(new=[],result_ref='none')
    r=calc(op,x,y)['result']
    F=lambda k:['formed',k]
    if op!='divmod':return dict(new=[dict(reference=F(next_k),value=r)],result_ref=F(next_k))
    if y==0:return dict(new=[dict(reference=F(next_k),slots=[['canonical','natural-zero'],dividend_ref])],result_ref=F(next_k))
    return dict(new=[dict(reference=F(next_k),value=r[0]),dict(reference=F(next_k+1),value=r[1]),dict(reference=F(next_k+2),slots=[F(next_k),F(next_k+1)])],result_ref=F(next_k+2))

def run_grid():
    rows=[]
    for policy,op,x,y in product(('review','draft'),OPS,range(16),range(16)):
        q=calc(op,x,y,policy)
        rows.append(dict(policy=policy,op=op,x=x,y=y,row=q['row'],work=q['work'],construction=q['construction'],result=q['result']))
    # parseable independent augmented grid; no oversized shift from border.
    border=[0,1,2,3,7,8,15,16,31,32,63,64,127,128,255,256]
    border_count=0
    for op,x,y in product(OPS,border,border):
        if op in ('shl','shr') and y>64:continue
        for p in ('review','draft'):
            q=calc(op,x,y,p);border_count+=1
            assert q['construction']<=q['e4_price']['R']
    for op,x,y in product(OPS,[0,[1,2],('case','truth',1)],[0,[1,2],('case','truth',0)]):
        z=calc(op,x,y)
        if not(is_nat(x) and is_nat(y)):assert z['result']=='none' and z['new_values']==0
    assert calc('shl',1,4,remaining_work=1)['certified']
    print('grid rows',len(rows),'border prices',border_count,'wrong-kind controls',7*8)
    return rows
if __name__=='__main__':
    from pathlib import Path
    rows=run_grid()
    Path('q0429-reader/GRID.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'),sort_keys=True)+'\n' for r in rows))
    print('7/2',calc('divmod',7,2))
    print('division trace',division_rounds(7,2))
    print('ranges',ranges('divmod',7,2))
