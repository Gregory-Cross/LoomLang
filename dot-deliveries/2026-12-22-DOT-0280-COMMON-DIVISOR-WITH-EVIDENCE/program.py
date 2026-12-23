"""Standalone author notation for healthy E3 trees; extension marked separately."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
def V(x): return ('local',x)
def N(x): return ('literal',x)
def C(f,*args): return ('call',f,args)
def L(n,e,b): return ('let',n,e,b)
def T(*args): return ('tuple',args)
def K(n,j,e): return ('case',n,j,e)
def O(op,x,y): return ('prim',op,x,y)
def Add(x,y): return O('add',x,y)
def Sub(x,y): return O('sub',x,y)
def Mul(x,y): return O('mul',x,y)
def Div(x,y): return O('divmod',x,y)
def G(x,i): return ('get',x,N(i))
def A(e,n,*arms): return ('case_of',e,n,arms)
def I(x,y,lt,eq,gt): return A(O('compare',x,y),'order',(0,'lo',lt),(1,'same',eq),(2,'hi',gt))
def Eq(x,y,t,f): return I(x,y,f,t,f)
def Z(x,t,f): return Eq(x,N(0),t,f)
D={}
def defn(name,args,body): D[name]=(tuple(args.split()),body)
defn('negative','x',Z(V('x'),K('zsign',0,N(0)),K('zsign',1,V('x'))))
defn('zeroresult','unused',T(N(0),N(0),N(0),K('zsign',0,N(0)),K('zsign',0,N(0))))
# Certificate is (d, a/d (or 0), b/d (or 0), x:sign, y:sign).
defn('finishu','v P Q R S',Z(V('v'),C('zeroresult',N(0)),T(V('v'),V('Q'),V('P'),C('negative',V('R')),K('zsign',0,V('S')))))
defn('finishv','u P Q R S',T(V('u'),V('S'),V('R'),K('zsign',0,V('P')),C('negative',V('Q'))))
defn('subloop','u v P Q R S',
 Z(V('u'),C('finishu',V('v'),V('P'),V('Q'),V('R'),V('S')),
 Z(V('v'),C('finishv',V('u'),V('P'),V('Q'),V('R'),V('S')),
 I(V('u'),V('v'),
  C('subloop',V('u'),Sub(V('v'),V('u')),V('P'),V('Q'),Add(V('R'),V('P')),Add(V('S'),V('Q'))),
  C('subloop',Sub(V('u'),V('v')),V('v'),Add(V('P'),V('R')),Add(V('Q'),V('S')),V('R'),V('S')),
  C('subloop',Sub(V('u'),V('v')),V('v'),Add(V('P'),V('R')),Add(V('Q'),V('S')),V('R'),V('S'))))))
defn('divisionloop','u v P Q R S',
 Z(V('u'),C('finishu',V('v'),V('P'),V('Q'),V('R'),V('S')),
 Z(V('v'),C('finishv',V('u'),V('P'),V('Q'),V('R'),V('S')),
 I(V('u'),V('v'),
  L('qr',Div(V('v'),V('u')),L('q',G(V('qr'),0),
   C('divisionloop',V('u'),G(V('qr'),1),V('P'),V('Q'),Add(V('R'),Mul(V('q'),V('P'))),Add(V('S'),Mul(V('q'),V('Q')))))),
  L('qr',Div(V('u'),V('v')),L('q',G(V('qr'),0),
   C('divisionloop',G(V('qr'),1),V('v'),Add(V('P'),Mul(V('q'),V('R'))),Add(V('Q'),Mul(V('q'),V('S'))),V('R'),V('S')))),
  L('qr',Div(V('u'),V('v')),L('q',G(V('qr'),0),
   C('divisionloop',G(V('qr'),1),V('v'),Add(V('P'),Mul(V('q'),V('R'))),Add(V('Q'),Mul(V('q'),V('S'))),V('R'),V('S'))))))))
defn('produce','request', C('subloop',G(V('request'),0),G(V('request'),1),N(1),N(0),N(0),N(1)))
defn('produceFuture','request', C('divisionloop',G(V('request'),0),G(V('request'),1),N(1),N(0),N(0),N(1)))
# Ordinary E3 multiplication is repeated addition, for small domains only.
defn('timesloop','a b acc', Z(V('b'),V('acc'),C('timesloop',V('a'),Sub(V('b'),N(1)),Add(V('acc'),V('a')))))
defn('times','a b', I(V('a'),V('b'),C('timesloop',V('b'),V('a'),N(0)),C('timesloop',V('a'),V('b'),N(0)),C('timesloop',V('a'),V('b'),N(0))))
defn('canonical','z', A(V('z'),'zsign',(0,'m',N(1)),(1,'m',Z(V('m'),N(0),N(1)))))
# Branch proof that ax+by=d. Both magnitudes proved natural by the sort premise.
defn('identity','d x y ax by',
 A(V('x'),'zsign',
   (0,'magx',A(V('y'),'zsign',(0,'magy',Eq(Add(V('ax'),V('by')),V('d'),N(1),N(0))),(1,'magy',Eq(V('ax'),Add(V('d'),V('by')),N(1),N(0))))),
   (1,'magx',A(V('y'),'zsign',(0,'magy',Eq(V('by'),Add(V('d'),V('ax')),N(1),N(0))),(1,'magy',Eq(N(0),Add(Add(V('ax'),V('by')),V('d')),N(1),N(0)))))))
defn('magnitude','z',A(V('z'),'zsign',(0,'m',V('m')),(1,'m',V('m'))))
def checkbody(mul):
 def M(a,b): return C('times',a,b) if mul=='e3' else Mul(a,b)
 return Eq(C('canonical',V('x')),N(1),
   Eq(C('canonical',V('y')),N(1),
      L('a0',M(V('qa'),V('d')),
        Eq(V('a0'),V('a'),
           L('b0',M(V('qb'),V('d')),
             Eq(V('b0'),V('b'),
                L('ax',M(V('a'),C('magnitude',V('x'))),
                  L('by',M(V('b'),C('magnitude',V('y'))),
                    C('identity',V('d'),V('x'),V('y'),V('ax'),V('by')))),
                N(0))),
           N(0))), N(0)),N(0))
# d=0 must represent only 0,0, using canonical zero quotient witness.
def checkcase(mul):
 payload=checkbody(mul)
 return Z(V('d'),Eq(V('qa'),N(0),Eq(V('qb'),N(0),payload,N(0)),N(0)),payload)
defn('checkFields','a b d qa qb x y',checkcase('e3'))
defn('checkFieldsFuture','a b d qa qb x y',checkcase('future'))
def checker(fn):
 return L('a',G(V('request'),0),L('b',G(V('request'),1),L('c',G(V('request'),2),
 C(fn,V('a'),V('b'),G(V('c'),0),G(V('c'),1),G(V('c'),2),G(V('c'),3),G(V('c'),4)))))
defn('check','request',checker('checkFields'))
defn('checkFuture','request',checker('checkFieldsFuture'))
# Exact source tree serialization. Each occurrence fresh, no sharing.
def children(e):
 t=e[0]
 if t=='call':return e[2]
 if t=='let':return (e[2],e[3])
 if t=='tuple':return e[1]
 if t=='case':return (e[3],)
 if t=='prim':return e[2:]
 if t=='get':return e[1:]
 if t=='case_of':return (e[1],)+tuple(a[2] for a in e[3])
 return ()
def reachable(entry):
 seen=set()
 def visit(f):
  if f in seen:return
  seen.add(f)
  def walk(e):
   if e[0]=='call':visit(e[1])
   for ch in children(e):walk(ch)
  walk(D[f][1])
 visit(entry)
 return {f:D[f] for f in D if f in seen}
class Pool:
 def __init__(self):self.pool={};self.keys={}
 def intern(self,x):
  if x in self.keys:return self.keys[x]
  if type(x)==int:
   v=x
  elif x and x[0]=='signed':
   v=['case','zsign',2,x[1],self.intern(x[2])]
  elif x and x[0]=='none':
   v=['case','option',2,0,self.intern(())]
  else:
   v=['tuple',[self.intern(y) for y in x]]
  r='p'+str(len(self.pool));self.keys[x]=r;self.pool[r]=v;return r
 def document(self,entry,arg,w,c,label):
  defs={}
  inp=self.intern(arg)
  reserve=[self.intern(()),self.intern(('none',))]
  # option.none is supplied by the E3 profile; do not invent duplicate value.
  definitions=reachable(entry)
  for f,(params,body) in definitions.items():
   sites={}
   def emit(e,env):
    key='s'+str(len(sites));sites[key]=None;t=e[0]
    if t=='local':node=['local',env[e[1]]]
    elif t=='literal':node=['literal',self.intern(e[1])]
    elif t=='call':node=['call',e[1],[emit(a,env) for a in e[2]]]
    elif t=='tuple':node=['tuple',[emit(a,env) for a in e[1]]]
    elif t=='case':node=['case',e[1],e[2],emit(e[3],env)]
    elif t=='prim':node=['prim',e[1],[emit(a,env) for a in e[2:]]]
    elif t=='get':node=['get',emit(e[1],env),emit(e[2],env)]
    elif t=='let':
     init=emit(e[2],env);env2={**env,e[1]:f+'.'+key}
     node=['let',init,emit(e[3],env2)]
    elif t=='case_of':
     subject=emit(e[1],env);branches=[]
     for j,(ord_,name,arm) in enumerate(e[3]):
      branches.append([ord_,emit(arm,{**env,name:f+'.'+key+'.b'+str(j)})])
     node=['case_of',subject,e[2],branches,None]
    else:raise ValueError(e)
    sites[key]=node;return key
   root=emit(body,{p:f+'.'+p for p in params})
   defs[f]={'parameters':list(params),'sites':sites,'root':root}
  return dict(batch='D0280',start=label,context=dict(admission='A0',admission_map='A0',build='H0',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool=self.pool,admissions={'H':inp},offered=['H'],grant={'W':w,'C':c},declarations=[['zsign',2]],program={'entry':entry,'definitions':defs},selection=[entry,'entry',1],builtin_pool=reserve)
def save_programs():
 for f in ('produce','produceFuture','check','checkFuture'):
  (P/(f.upper()+'.json')).write_text(json.dumps(reachable(f),indent=2)+'\n')
if __name__=='__main__':save_programs()
