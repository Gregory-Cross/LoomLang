"""corners.py > corners.in : starts for corners that the kept and random populations don't reach. Expressions are nested lists:
a number is a pool literal; [op,l,r]; ["get",t,i]; ["tuple",...]; "p" is the parameter."""
import json,sys
D=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
def start(name,expr,W=10**7,C=10**6,extra=(),sched=None,profile='a4-pair'):
    pool={"e":["tuple",[]],"none":["case","option",2,0,"e"]}; sites={}; n=[0]
    def lit(v):
        l='v'+(str(v) if v<10**9 else format(v,'x')[:8]+str(v.bit_length())); b=bin(v)[2:]; pool[l]=["natural",len(b),b[::-1]]; return l
    for v in extra: lit(v)
    def go(x):
        o='n%d'%n[0]; n[0]+=1; sites[o]=None
        if isinstance(x,int): sites[o]=["literal",lit(x)]
        elif x=='p': sites[o]=["local","p"]
        elif x in('e','none'): sites[o]=["literal",x]
        elif x[0]=='tuple': sites[o]=["tuple",[go(y) for y in x[1:]]]
        elif x[0]=='let': sites[o]=["let",go(x[1]),go(x[2])]
        elif x[0]=='z': sites[o]=["local","d.n0"]
        elif x[0]=='get': sites[o]=["get",go(x[1]),go(x[2])]
        else: sites[o]=["prim",x[0],[go(y) for y in x[1:]]]
        return o
    go(expr)
    return {"batch":"R","start":name,"context":{"admission":"A0","admission_map":"M","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":profile},"export":"b","program":"P","schedule":sched or "no-external-interruption","scope":"serial-root"},
     "pool":pool,"builtin_pool":["e","none"],"admissions":{"h0":"e"},"offered":["h0"],"grant":{"W":W,"C":C},"declarations":[],
     "program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"n0","sites":sites}}},"selection":["d","n0",1]}
S=[]
def add(name,*a,**k): S.append(start(name,*a,**k))
big=int('10110111'*188,2)
for y in(1022,1023,1024,1025,1100,1500,1502,1503,1504,1505,2047,2048): add(f'shr-1504-{y}',['shr',big,y])
for o in('and','or','xor','mul','divmod'): add(f'{o}-wide',[o,big,big>>700|1])
Z=['divmod',5,0]; Zc=['divmod',5,['sub',1,1]]; q=lambda t:['get',t,['sub',2,1]]; first=lambda t:['get',t,['sub',2,2]]
for nm,a,b in(('q-computed-zero',Zc,None),('two',['tuple',Z,Zc],None),('zero-then-computed',['tuple',Zc,['sub',3,3]],None),('computed-then-zero',['tuple',['sub',3,3],Zc],None),
  ('use-standing-zero',['add',first(Zc),7],None),('divide-by-standing',['divmod',9,first(Zc)],None),('compare-zeros',['compare',first(Zc),['sub',4,4]],None),('shl-standing',['shl',first(Zc),3],None),('mul-standing',['mul',first(Zc),first(Zc)],None),
  ('quotient-used',['mul',first(['divmod',1000,7]),q(['divmod',1000,7])],None),('equal-parts',['divmod',12,5],None),('zero-parts',['divmod',6,3],None),('parts-of-parts',['divmod',first(['divmod',99,8]),q(['divmod',99,8])],None),
  ('tuple-of-parts',['tuple',first(['divmod',99,8]),['divmod',99,8]],None),('dividend-computed',['divmod',['mul',3,5],['sub',1,1]],None),('let-reuse',['let',['divmod',50,7],['tuple',first(['z']),q(['z']),['z']]],None)):
    add(nm,a); add(nm+'-pool0',a,extra=(0,))
for i in(1,2,3): add(f'over-{i}',['divmod',big,3],W=10**6*i//3)
for s in S:
    for o in('ordinary','linked-exact'): print(o,f"{s['batch']}/{s['start']}",D(s),sep='\t')
