"""Three direct user programs plus one mixed-library example."""
import sys,pathlib,json
from api import lib,DOC,NAMES,extract
q=pathlib.Path(sys.argv[1]);d=q/'delivery'
V=lambda x:('v',x);L=lambda n:('l',n);C=lambda f,*a:('call',f,a)
T=lambda *a:('tuple',a);B=lambda x,a,b:('let',x,a,b);G=lambda a,i:('get',a,L(i))
Q=lambda a,b,l,e,g:('caseof',('prim','compare',a,b),'order',[(0,None,l),(1,None,e),(2,None,g)])
def onok(x,name,body):
 return B('q'+name,x,('caseof',V('q'+name),'qout',[(0,name,body)]+[(j,None,V('q'+name)) for j in (1,2,3)]))
def compile_defs(doc,defs):
 for name,(ps,expr) in defs.items():
  sites={}
  def emit(e,scope):
   s=f's{len(sites)}';sites[s]=None;op,*a=e
   def E(x):return emit(x,scope)
   if op=='v':node=['local',scope[a[0]]]
   elif op=='l':node=['literal',['zero','one','two','three','four','five','six'][a[0]]]
   elif op=='call':node=['call',a[0],[E(x) for x in a[1]]]
   elif op=='tuple':node=['tuple',[E(x) for x in a[0]]]
   elif op=='get':node=['get',E(a[0]),E(a[1])]
   elif op=='length':node=['length',E(a[0])]
   elif op=='prim':node=['prim',a[0],[E(a[1]),E(a[2])]]
   elif op=='let':node=['let',E(a[1]),emit(a[2],{**scope,a[0]:name+'.'+s})]
   elif op=='caseof':
    node=['case_of',E(a[0]),a[1],[[j,emit(b,{**scope,**({t:name+'.'+s+'.b'+str(i)} if t else {})})] for i,(j,t,b) in enumerate(a[2])],None]
   else:raise ValueError(e)
   sites[s]=node;return s
  root=emit(expr,{p:name+'.'+p for p in ps});doc['program']['definitions'][name]={'parameters':ps,'root':root,'sites':sites}
 doc['program']['entry']='main';doc['pool'].update(DOC['pool']);return doc
def build(roots,defs):
 return compile_defs(extract(DOC,roots,roots[0]),defs)
# Harmonic uses the public final-normalizing fold, not a private worker.
harm=build(['frac_harmfinal'],{'main':(['n'],C('frac_harmfinal',V('n')))})
# Nonempty linked list; base last coefficient, otherwise a+1/tail.
p=V('p');h=G(p,0);tail=G(p,1)
rec=onok(C('frac_fromint',h),'a',onok(C('cf',tail),'b',onok(C('frac_inv',V('b')),'r',C('frac_add',V('a'),V('r')))))
cf=build(['frac_fromint','frac_inv','frac_add'],{'cf':(['p'],Q(('length',tail),L(0),C('frac_fromint',h),C('frac_fromint',h),rec)), 'main':(['p'],C('cf',p))})
solve=build(['frac_solve'],{'main':(['p'],C('frac_solve',*[G(p,i) for i in range(6)]))})
mixed=build(['add','frac_read'],{'main':(['p'],B('n',C('add',G(p,0),G(p,1)),C('frac_read',T(V('n'),G(p,2)))))})
def link(a):
 r=()
 for x in reversed(a):r=(lib.z(x),r)
 return r
def rat(a,b=1):return lib.z(a),b
cases=[('harmonic',harm,4,lib.Case('qout',0,rat(25,12))),('continued',cf,link([1,2,2]),lib.Case('qout',0,rat(7,5))),('two-equations',solve,tuple(rat(a) for a in [2,1,1,-1,5,1]),lib.Case('qout',0,(rat(2),rat(1),1))),('mixed',mixed,(lib.z(2),lib.z(3),2),lib.Case('qout',0,rat(5,2)))]
for key,doc,payload,expect in cases:
 m=lib.Meter(doc);m.pay('entry',1,0);got=m.call('main',[payload]);assert got==expect,(key,got,expect)
 raw=lib.encode(lib.make_start(doc,payload,m.W,m.C,key,'program'))
 (d/(key+'-START.json')).write_bytes(raw)
 print(json.dumps(dict(key=key,expected=lib.display(expect),W=m.W,C=m.C,E=m.E),ensure_ascii=False))
