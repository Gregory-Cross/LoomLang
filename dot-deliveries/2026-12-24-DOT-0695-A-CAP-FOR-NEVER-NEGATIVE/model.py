"""Author source-price model for the 30 frozen ordinary mathematical offers.
Not an external parser or host model. Built after the frozen native panel
as a separate exact graph-price cross-check, without consuming native prices.
"""
import json,sys,collections
from pathlib import Path
def bits(n):return max(1,n.bit_length())
def vh(v):return bits(v) if type(v) is int else 1
def adapt(data):
    P,W=data['question']['polynomial'],data['evidence']['squares']
    parts=lambda c:(max(0,c),max(0,-c))
    poly=lambda p:tuple((*parts(c),tuple(e)) for c,e in p)
    P=poly(P);W=tuple((*parts(w),poly(p)) for w,p in W)
    top=lambda p:max((n for t in p for n in t[2]),default=0)
    size=lambda p:sum(a+b for a,b,_ in p)
    h=max((top(P)+1)//2,*(top(p) for _,_,p in W),0)+1
    sig=(size(P)+sum((a+b)*size(p)**2 for a,b,p in W)).bit_length()
    return h,sig,P,W
def primitive(o,x,y):
    assert type(x) is int and type(y) is int
    a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
    if o=='add':z=x+y;return z,(a+b+3*(m+1)+4*p,bits(z))
    if o=='sub':z=max(0,x-y);return z,(a+b+a+4*p+2*(m+1),bits(z))
    if o=='compare':return ('order',0 if x<y else 1 if x==y else 2),(a+b+4+4*p+(2*m if a==b else 0),2)
    if o=='mul':z=x*y;return z,(a*b+5*(a+b)+8*p,bits(z))
    if o=='shl':
        z=x<<y
        if x==0:return z,(b+15,1)
        R=a+2**b-1
        return z,(a+2*b+2*R+4*bits(2*(R+2)),a+y)
    if o=='shr':
        z=x>>y;near=b<=bits(a);L=0 if b==1 else 2**(b-1);R=max(1,a-L) if near else 1
        return z,(a+b+R+4*bits(2*(a+2))+(b+R if near else 1),max(1,a-y))
    raise ValueError(o)
def run(graph,x):
    pool=graph['pool'];defs=graph['program']['definitions'];total=[0,0];families=collections.defaultdict(lambda:[0,0]);body=collections.Counter();events=collections.Counter()
    def tick(f,op,w,c):
        total[0]+=w;total[1]+=c;families[f][0]+=w;families[f][1]+=c;events[op]+=1
    def literal(k):
        v=pool[k]
        return v if type(v) is int else tuple(literal(i) for i in v[1])
    def call(f,vs):
        body[f]+=1;d=defs[f];sites=d['sites'];env={f+'.'+k:v for k,v in zip(d['parameters'],vs,strict=True)}
        def at(n,env):
            a=sites[n];o=a[0]
            if o=='local':tick(f,'read',1,0);return env[a[1]]
            if o=='literal':tick(f,'read',1,0);return literal(a[1])
            if o=='let':z=at(a[1],env);return at(a[2],env|{f+'.'+n:z})
            if o=='case_of':
                w=at(a[1],env);assert w[0]=='order'
                arm=next((site for j,site in a[3] if j==w[1]),a[4]);assert arm is not None
                return at(arm,env)
            if o=='call':
                args=[at(v,env) for v in a[2]];tick(f,'call',1,0);return call(a[1],args)
            if o=='prim':
                l,r=(at(v,env) for v in a[2]);z,(w,c)=primitive(a[1],l,r);tick(f,a[1],w,c);return z
            if o=='get':
                x,i=at(a[1],env),at(a[2],env);tick(f,'get',2+bits(i),0);return x[i]
            if o=='length':
                x=at(a[1],env);n=len(x);tick(f,'len',1+bits(n),bits(n));return n
            if o=='tuple':
                vs=tuple(at(v,env) for v in a[1]);tick(f,'tuple',sum(map(vh,vs))+len(vs)+1,len(vs)+1);return vs
            raise ValueError(a)
        return at(d['root'],env)
    tick('main','entry',1,0);v=call(graph['program']['entry'],[x])
    return dict(answer=v,paid=total,by_body=dict(families),visits=dict(body),event_counts=dict(events))
if __name__=='__main__':
    graph=json.load(open(sys.argv[1]))
    for f in sys.argv[2:]:
        data=json.load(open(f))['data'];v=run(graph,adapt(data))
        print(json.dumps(dict(name=Path(f).name,**v),sort_keys=True))
