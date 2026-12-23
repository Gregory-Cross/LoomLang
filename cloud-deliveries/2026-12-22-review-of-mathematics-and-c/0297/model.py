"""Own small-step reader of a start document: values, events, W, C, open calls.
usage: python3 -I model.py START.json n [width=64] [base=2048] [maxevents=5000000]
width/base replace the literals 64, 2048 (and 2049=base+1, 2112=base+width) to test the encoding in small."""
import json,sys
class Cap(Exception):pass
def run(doc,n,width=64,base=2048,maxev=5*10**6):
    D=doc['program']['definitions'];pool={}
    sub={64:width,2048:base,2049:base+1,2112:base+width}
    for k,v in doc['pool'].items():pool[k]=sub.get(v,v) if isinstance(v,int) else () if v[0]=='tuple' else ('c',)
    tot=[1,0,1,1] # W C events peak
    bl=lambda x:max(1,x.bit_length())
    def pay(w,c):
        tot[0]+=w;tot[1]+=c;tot[2]+=1
        if tot[2]>maxev:raise Cap
    def comp(f,o,tail):
        s=D[f]['sites'][o];k=s[0]
        if k=='local':
            q=s[1]
            def g(e,d):pay(1,0);return e[q]
        elif k=='literal':
            v=pool[s[1]]
            def g(e,d):pay(1,0);return v
        elif k=='let':
            a=comp(f,s[1],0);b=comp(f,s[2],tail);nm=f+'.'+o
            def g(e,d):e=dict(e);e[nm]=a(e,d);return b(e,d)
        elif k=='call':
            A=[comp(f,x,0) for x in s[2]];t=s[1];P=[t+'.'+p for p in D[t]['parameters']]
            if tail and t==f:
                def g(e,d):v=[a(e,d) for a in A];pay(1,0);return J(dict(zip(P,v)))
            else:
                def g(e,d):v=[a(e,d) for a in A];pay(1,0);return call(t,dict(zip(P,v)),d+1)
        elif k=='tuple':
            A=[comp(f,x,0) for x in s[1]]
            def g(e,d):v=tuple(a(e,d) for a in A);pay(sum(bl(x) if type(x) is int else 1 for x in v)+len(v)+1,len(v)+1);return v
        elif k=='get':
            a=comp(f,s[1],0);b=comp(f,s[2],0)
            def g(e,d):x=a(e,d);i=b(e,d);assert type(x) is tuple;pay(2+bl(i),0);return x[i]
        elif k=='length':
            a=comp(f,s[1],0)
            def g(e,d):x=len(a(e,d));pay(1+bl(x),bl(x));return x
        elif k=='prim':
            a=comp(f,s[2][0],0);b=comp(f,s[2][1],0);op=s[1]
            def g(e,d):
                x=a(e,d);y=b(e,d);p,q=bl(x),bl(y);m=max(p,q);t=bl(2*(p+q+2))
                if op=='add':pay(p+q+3*(m+1)+4*t,bl(x+y));return x+y
                if op=='sub':z=max(0,x-y);pay(2*p+q+4*t+2*(m+1),bl(z));return z
                pay(p+q+4+4*t+(2*m if p==q else 0),2);return 0 if x<y else 1 if x==y else 2
        elif k=='case_of':
            a=comp(f,s[1],0);T={t:comp(f,b,tail) for t,b in s[3]};z=comp(f,s[4],tail)
            def g(e,d):return T.get(a(e,d),z)(e,d)
        else:raise ValueError(k)
        return g
    class J:
        def __init__(s,e):s.e=e
    B={}
    def call(t,e,d):
        if d>tot[3]:tot[3]=d
        while 1:
            r=B[t](e,d)
            if type(r) is not J:return r
            e=r.e
    for f in D:B[f]=comp(f,D[f]['root'],1)
    r=call('main',{'main.n':n},1);out=[]
    while r:out.append(r[0]);r=r[1]
    return sorted(out),tot
if __name__=='__main__':
    doc=json.load(open(sys.argv[1]));o=dict(a.split('=') for a in sys.argv[3:])
    try:print(sys.argv[2],o,*run(doc,int(sys.argv[2]),int(o.get('width',64)),int(o.get('base',2048)),int(o.get('maxevents',5*10**6))))
    except Cap:print(sys.argv[2],o,'CAPPED: no result within the event bound')
