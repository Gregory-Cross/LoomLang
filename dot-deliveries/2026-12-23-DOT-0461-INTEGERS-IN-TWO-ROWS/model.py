"""0435 candidate natural/tuple resolved graph proxy. Tag 0/1 tuple is not a true choice."""
from checker import *
import integers as I
def build(mode):
 p=Program('a4-pair')
 x,y,a,b,s,t,m,u,v,z,A,B,g=map(V,['x','y','a','b','s','t','m','u','v','z','A','B','g'])
 tag=lambda x:G(x,L(0)); mag=lambda x:G(x,L(1))
 def d(n,args,body):p.d(n,args,body)
 pos=lambda a:T(L(0),a)
 neg=lambda a:T(L(1),a)
 d('abs','x',Add(mag(x),tag(x)) if mode=='rows' else mag(x))
 d('signed','s m',Eq(m,L(0),pos(m),Eq(s,L(0),pos(m),neg(Sub(m,L(1)) if mode=='rows' else m))))
 d('neg','x',C('signed',Sub(L(1),tag(x)),C('abs',x)))
 d('frompair','a b',Le(b,a,pos(Sub(a,b)),neg(Sub(Sub(b,a),L(1)) if mode=='rows' else Sub(b,a))))
 d('compare','x y',Let('s',tag(x),Let('t',tag(y),Let('a',mag(x),Let('b',mag(y),Eq(s,t,Eq(s,L(0),Lt(a,b,L(0),Eq(a,b,L(1),L(2))),Lt(b,a,L(0),Eq(a,b,L(1),L(2)))),Eq(s,L(0),L(2),L(0))))))))
 if mode=='rows':
  expr=Eq(s,L(0),Eq(t,L(0),pos(Add(a,b)),C('frompair',a,Add(b,L(1)))),Eq(t,L(0),C('frompair',b,Add(a,L(1))),neg(Add(Add(a,b),L(1)))))
 else:
  expr=Eq(s,t,C('signed',s,Add(a,b)),Eq(s,L(0),C('frompair',a,b),C('frompair',b,a)))
 d('add','x y',Let('s',tag(x),Let('t',tag(y),Let('a',mag(x),Let('b',mag(y),expr)))))
 d('sub','x y',C('add',x,C('neg',y)))
 d('mul','x y',C('signed',P('xor',tag(x),tag(y)),P('mul',C('abs',x),C('abs',y))))
 # Build quotient once. If numerator negative and remainder nonzero, adjust.
 d('qr','x y',Let('B',C('abs',y),Eq(B,L(0),T(pos(L(0)),x),Let('z',P('divmod',C('abs',x),B),Let('u',G(z,L(0)),Let('v',G(z,L(1)),Let('s',P('xor',tag(x),tag(y)),Eq(tag(x),L(0),T(C('signed',s,u),pos(v)),Eq(v,L(0),T(C('signed',s,u),pos(v)),T(C('signed',s,Add(u,L(1))),pos(Sub(B,v))))))))))))
 d('g','a b',Eq(b,L(0),a,C('g',b,G(P('divmod',a,b),L(1)))))
 d('gcd','x y',Let('A',C('abs',x),Let('B',C('abs',y),Let('g',C('g',A,B),Eq(g,L(0),T(pos(L(0)),pos(L(0)),pos(L(0))),T(pos(g),C('signed',tag(x),G(P('divmod',A,g),L(0))),C('signed',tag(y),G(P('divmod',B,g),L(0)))))))))
 return p
def row(x,mode):return I.P(x) if x>=0 else I.N(-x-1 if mode=='rows' else -x)
def decode(x,mode):return x[1] if not x[0] else -x[1]-(mode=='rows')
def expected(op,a,b):
 x,y=I.P(a) if a>=0 else I.N(-a-1),I.P(b) if b>=0 else I.N(-b-1)
 if op=='compare':return I.compare(x,y)+1
 if op=='abs':return I.absval(x)
 if op=='neg':return I.neg(x)
 if op=='gcd':return I.gcd_factors(x,y)
 if op=='frompair':return I.frompair(abs(a),abs(b))
 return getattr(I,op)(x,y)
def check():
 data=[(0,0),(-1,1),(-17,6),(17,-6),(-18,-6),(2**64,-(2**63+1))]
 for mode in ('rows','sign-size'):
  for i,(a,b) in enumerate(data):
   for op in ('compare','neg','add','sub','mul','qr','abs','gcd','frompair'):
    p=build(mode);args=[G(V('a'),L(0)),G(V('a'),L(1))];value=[row(a,mode),row(b,mode)]
    if op=='frompair':value=[abs(a),abs(b)]
    p.d('entrypoint','a',C(op,*args[:1 if op in ('neg','abs') else 2]))
    doc=p.document(value,f'{mode}-{i}-{op}')
    r=Model(doc).run();assert r['status']=='RETURN',r
    e=expected(op,a,b);got=r['result']
    if op in ('compare','abs'):assert got==e
    elif op in ('qr','gcd'):assert [decode(x,mode)for x in got]==[decode(x,'rows')for x in e]
    else:assert decode(got,mode)==decode(e,'rows')
    print(json.dumps(dict(mode=mode,a=a,b=b,op=op,**r)),flush=True)
    pathlib.Path('starts').mkdir(exist_ok=True);pathlib.Path('starts',doc['start']+'.json').write_bytes(enc(doc))
if __name__=='__main__':check()
