"""Author candidate corrected E3 source graphs. Import exact previously delivered generator bases."""
import integer_base as ib
import fraction_base as fb
from pathlib import Path
import json
from itertools import product
from copy import deepcopy
V,L,C,T,K,A,S,G,B,Q,M,P,N,O,eq,gt,lt=(getattr(ib,k) for k in ('V','L','C','T','K','A','S','G','B','Q','M','P','N','O','eq','gt','lt'))
Z=L(0);I=L(1);E=L('empty');Case=ib.Case;z=ib.z;unz=ib.unz;bt=ib.bt;h=ib.h
NONE=Case('option',0,()); Meter=fb.Meter;pack=fb.pack;unpack=fb.unpack;display=fb.display
IOPS=list(ib.ops); FOPS=list(fb.ops)
def arity(kind,op):
 if kind=='integer': return 1 if op in ('fromnat','neg','size') else 4 if op=='check' else 2
 return 1 if op in ('fromint','read','neg','inv','harmeach','harmfinal') else 5 if op in ('checkadd','checkmul') else 6 if op=='solve' else 2
def natcmp(a,b):return ('prim','compare',a,b)
def length(a):return ('length',a)
def refuse(kind,op):
 if kind=='integer':return Z if op=='check' else K('option',0,E)
 return Z if op in ('checkadd','checkmul') else K('qout',2,E)
a,b=V('a'),V('b')
def optimized_nmul():
 # zero branches exactly old; compare magnitudes only when both > 0.
 orig=G(C('ladder',b,I,a),0)
 swapped=G(C('ladder',a,I,b),0)
 return (['a','b'],eq(a,Z,Z,eq(b,Z,Z,lt(a,b,swapped,orig))))
def guard_definitions(defs,rules):
 # Natural comparison returns an order tag iff both operand kinds are natural.
 # Case pattern dispatch checks order.1+empty or order.2+empty (zero is not > 0).
 rules['z_order_nat']=(['a'],[
  ([['con','order',1,[]]],I,[]),
  ([['con','order',2,[]]],I,[]),
  ([['var','x']],Z,['x'])])
 rules['z_order_eq']=(['a'],[([['con','order',1,[]]],I,[]),([['var','x']],Z,['x'])])
 defs['z_isnat']=(['a'], C('z_order_nat',natcmp(a,Z)))
 rules['z_isint']=(['a'],[
  ([['con','zrow',0,[['var','x']]]],C('z_isnat',V('x')),['x']),
  ([['con','zrow',1,[['var','x']]]],C('z_isnat',V('x')),['x']),
  ([['var','x']],Z,['x'])])
def domain_guard(op,values,final):
 pred='z_isnat' if op=='fromnat' else 'z_isint'
 for x in reversed(values):
  final=eq(C(pred,x),I,final,refuse('integer',op))
 return final
def exact_envelope(kind,op,p,body):
 n=arity(kind,op)
 if n==1:return body
 helper='z_order_eq' if kind=='integer' else 'q_order_eq'
 return eq(C(helper,natcmp(length(p),L(n))),I,body,refuse(kind,op))
def integer_graph(variant):
 if variant=='O':return ib.compile_defs()
 defs=deepcopy(ib.defs);rules=deepcopy(ib.rules)
 defs['nmul']=optimized_nmul()
 # sign was dead. Delete only in corrected candidates; no change in active prices.
 defs.pop('sign',None)
 if variant=='U':
  return compile_graph(defs,rules,[['zrow',2],['zcmd',len(IOPS)]],list(range(7)))
 assert variant in ('F','E')
 guard_definitions(defs,rules)
 if variant=='F':
  # Public rule checker calls renamed trusted checker only after all four payloads pass.
  rules['check_core']=rules.pop('check')
  ps=['a','b','q','r']
  defs['check']=(ps,domain_guard('check',[V(x) for x in ps],C('check_core',*(V(x) for x in ps))))
  for op in IOPS:
   if op=='check':continue
   ps,body=defs[op]
   defs[op]=(ps,domain_guard(op,[V(x) for x in ps],body))
 def dispatch(op):
  p=V('p');n=arity('integer',op)
  if variant=='F':
   body=C(op,p) if n==1 else C(op,*(G(p,i) for i in range(n)))
  else:
   if n==1:body=domain_guard(op,[p],C(op,p))
   else:
    vs=[V(f'arg{i}') for i in range(n)]
    body=domain_guard(op,vs,C(op,*vs))
    for i in reversed(range(n)):body=B(f'arg{i}',G(p,i),body)
  return exact_envelope('integer',op,p,body)
 defs['main']=(['cmd'],('caseof',V('cmd'),'zcmd',[(i,'p',dispatch(op)) for i,op in enumerate(IOPS)]))
 return compile_graph(defs,rules,[['zrow',2],['zcmd',len(IOPS)]],list(range(7)))
def fraction_graph(variant):
 if variant=='O':return fb.compile_defs()
 assert variant in ('M','F')
 defs=deepcopy(fb.defs);rules=deepcopy(fb.rules)
 defs.pop('sign',None)
 defs['nmul']=optimized_nmul()
 if variant=='F':
  def dispatch(op):
   p=V('p');n=arity('fraction',op);target='q_gcdpublic' if op=='gcd' else 'q_'+op
   body=C(target,p) if n==1 else C(target,*(G(p,i) for i in range(n)))
   return exact_envelope('fraction',op,p,body)
  defs['main']=(['cmd'],('caseof',V('cmd'),'qcmd',[(i,'p',dispatch(op)) for i,op in enumerate(FOPS)]))
 return compile_graph(defs,rules,[['zrow',2],['zcmd',len(IOPS)],['zsign',2],['qcmd',len(FOPS)],['qout',4]],list(range(7)))
def compile_graph(defs,rules,decls,nums):
 names=['zero','one','two','three','four','five','six']
 labels={i:names[i] for i in nums};labels['empty']='empty'
 pool={label:v if type(v)==int else ['tuple',[]] for v,label in labels.items()}
 program={'entry':'main','definitions':{}}
 for dn,(ps,root) in {**defs,**{n:(p,None) for n,(p,_) in rules.items()}}.items():
  sites={}
  def emit(e,scope):
   s='s'+str(len(sites));sites[s]=None;op,*v=e
   def E(c):return emit(c,scope)
   if op=='v':node=['local',scope[v[0]]]
   elif op=='l':node=['literal',labels[v[0]]]
   elif op=='call':node=['call',v[0],[E(x) for x in v[1]]]
   elif op=='tuple':node=['tuple',[E(x) for x in v[0]]]
   elif op=='case':node=['case',v[0],v[1],E(v[2])]
   elif op=='prim':node=['prim',v[0],[E(v[1]),E(v[2])]]
   elif op=='get':node=['get',E(v[0]),E(v[1])]
   elif op=='length':node=['length',E(v[0])]
   elif op=='let':
    x,i,b=v;node=['let',E(i),emit(b,{**scope,x:dn+'.'+s})]
   elif op=='caseof':
    subj=E(v[0]);arms=[]
    for j,(k,t,bb) in enumerate(v[2]):
     inner={**scope,**({t:dn+'.'+s+'.b'+str(j)} if t else {})}
     arms.append([k,emit(bb,inner)])
    node=['case_of',subj,v[1],arms,None]
   else:raise ValueError(op)
   sites[s]=node;return s
  if root is not None:
   r=emit(root,{p:dn+'.'+p for p in ps});program['definitions'][dn]={'parameters':ps,'root':r,'sites':sites}
  else:
   rr=[]
   for i,(pat,body,vs) in enumerate(rules[dn][1]):
    r=emit(body,{v:dn+'.r'+str(i)+'.'+v for v in vs})
    rr.append({'patterns':pat,'body':r})
   program['definitions'][dn]={'parameters':ps,'rules':rr,'sites':sites}
 return {'program':program,'declarations':decls,'pool':pool,'builtin_pool':[]}
def graph(kind,variant='F'):
 return integer_graph(variant) if kind=='integer' else fraction_graph(variant)
def command(kind,op,payload):
 return Case('zcmd' if kind=='integer' else 'qcmd',(IOPS if kind=='integer' else FOPS).index(op),payload)
def model(doc,cmd):
 m=Meter(doc);m.pay('entry',1,0);out=m.call('main',[cmd]);return out,m
def encode(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def make_start(doc,cmd,W,C,key,kind,variant='F',observer='ordinary'):
 pool=doc['pool'].copy();by={v:k for k,v in pool.items() if type(v)==int};by[()]='empty'
 counts=dict(doc['declarations']);counts.update(order=3,option=2,truth=2)
 def install(v):
  if v in by:return by[v]
  if type(v)==int:
   assert v>=0;val=v
  elif isinstance(v,Case):
   assert v.ch in counts and 0<=v.j<counts[v.ch]
   val=['case',v.ch,counts[v.ch],v.j,install(v.v)]
  else:
   assert type(v)==tuple;val=['tuple',[install(c) for c in v]]
  k='p'+str(len(pool));assert k not in pool;by[v]=k;pool[k]=val;return k
 label=install(cmd)
 return {'batch':'DOT0332','start':key,'context':{'admission':'dot0332','admission_map':'dot0332-map','build':'dot-linux-reference','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':kind+'-'+variant,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':W,'C':C},'declarations':doc['declarations'],'program':doc['program'],'selection':['main','entry',1],'builtin_pool':doc['builtin_pool']}
if __name__=='__main__':
 d=Path(__file__).resolve().parent
 for kind,variants in [('integer','OUEF'),('fraction','OMF')]:
  for variant in variants:(d/f'{kind}-{variant}.json').write_bytes(encode(graph(kind,variant)))
