"""Resolved E3 pure binary linear-code certificate checker; independent host tariff interpreter.
Source operations from bound E3; shape/recursion and bridge idioms adapted from bound 0354 graph.py.
No solver or Python arithmetic runs inside the generated E3 graph.
"""
from dataclasses import dataclass
from collections import Counter
import json,sys,hashlib
from pathlib import Path
@dataclass(frozen=True)
class Case:
 ch:str
 j:int
 p:object
NONE=Case('option',0,());FALSE=Case('truth',0,());TRUE=Case('truth',1,())
def v(x):return ('local',x)
def lit(x):return ('literal',x)
def f(name,*args):return ('call',name,args)
def prim(op,a,b):return ('prim',op,a,b)
def add(a,b):return prim('add',a,b)
def sub(a,b):return prim('sub',a,b)
def cmp(a,b):return prim('compare',a,b)
def get(a,i):return ('get',a,i)
def at(a,i):return get(v(a),i)
def length(a):return ('length',a)
def let(x,a,b):return ('let',x,a,b)
def lets(pairs,b):
 for x,a in reversed(pairs):b=let(x,a,b)
 return b
def choose(a,ch,*arms):return ('caseof',a,ch,arms)
z,one,two,three,four,five,six=(lit(x) for x in ('zero','one','two','three','four','five','six'))
T=lit('true');F=lit('false');empty=lit('empty')
def iff(a,y,n=F):return choose(a,'truth',('b0',n),('b1',y))
def order(a,l,e,g):return choose(a,'order',('b0',l),('b1',e),('b2',g))
def gates(xs,b=T):
 for x in reversed(xs):b=iff(x,b)
 return b
def eq(a,b):return f('eq',a,b)
def lt(a,b):return f('lt',a,b)
def le(a,b):return f('le',a,b)
def natok(a):return le(z,a)
def bitok(a):return le(a,one)
def inc(a):return add(a,one)
def shape(a,n):return eq(length(a),n)
def tag(j):return ('case','code',j,empty)
def loop(i,n,step,done=T):return order(cmp(i,n),step,done,F)
D={}
def fn(name,args,body):D[name]=(args.split(),body)
fn('eq','a b',order(cmp(v('a'),v('b')),F,T,F))
fn('le','a b',order(cmp(v('a'),v('b')),T,T,F))
fn('lt','a b',order(cmp(v('a'),v('b')),T,F,F))
fn('xor','a b',iff(eq(v('a'),v('b')),z,one))
fn('bridge','a',v('a'))
def xor(a,b):return f('xor',a,b)
# Validate all matrix entries, not only rows participating in a witness.
fn('vecScan','X n i',loop(v('i'),v('n'),gates([bitok(at('X',v('i')))],f('vecScan',v('X'),v('n'),inc(v('i'))))))
fn('vec','X n',gates([shape(v('X'),v('n'))],f('vecScan',v('X'),v('n'),z)))
fn('matrixScan','G m n i',loop(v('i'),v('m'),gates([f('vec',at('G',v('i')),v('n'))],f('matrixScan',v('G'),v('m'),v('n'),inc(v('i'))))))
fn('matrix','G m n',gates([shape(v('G'),v('m'))],f('matrixScan',v('G'),v('m'),v('n'),z)))
fn('weight','X n i w',loop(v('i'),v('n'),f('weight',v('X'),v('n'),inc(v('i')),add(v('w'),at('X',v('i')))),v('w')))
fn('zeroRows','G n m i',loop(v('i'),v('m'),gates([eq(f('weight',at('G',v('i')),v('n'),z,z),z)],f('zeroRows',v('G'),v('n'),v('m'),inc(v('i'))))))
# Independently verify coefficient word. Inputs already binary before arithmetic.
cp=iff(eq(at('coef',v('j')),one),xor(v('p'),get(at('G',v('j')),v('i'))),v('p'))
fn('colParity','G coef m i j p',loop(v('j'),v('m'),f('colParity',v('G'),v('coef'),v('m'),v('i'),inc(v('j')),cp),v('p')))
wc=let('b',at('word',v('i')),gates([eq(v('b'),f('colParity',v('G'),v('coef'),v('m'),v('i'),z,z))],
 f('wordScan',v('G'),v('coef'),v('word'),v('m'),v('n'),inc(v('i')),add(v('w'),v('b')))))
fn('wordScan','G coef word m n i w',loop(v('i'),v('n'),wc,v('w')))
fn('wordProof','G m n witness',gates([shape(v('witness'),two)],lets([('coef',at('witness',z)),('word',at('witness',one))],gates([f('vec',v('coef'),v('m')),f('vec',v('word'),v('n'))],f('wordScan',v('G'),v('coef'),v('word'),v('m'),v('n'),z,z)))))
# Plain recurrence enumerates all 2^m coefficient combinations, including duplicate/zero words.
fn('pow2','m i p',loop(v('i'),v('m'),f('pow2',v('m'),inc(v('i')),add(v('p'),v('p'))),v('p')))
ps=let('b',at('Z',v('i')),gates([eq(v('b'),xor(at('X',v('i')),at('Y',v('i'))))],f('plainWord',v('X'),v('Y'),v('Z'),v('n'),inc(v('i')),add(v('w'),v('b')))))
fn('plainWord','X Y Z n i w',loop(v('i'),v('n'),ps,v('w')))
pw=gates([shape(v('Z'),v('n'))],let('w',f('plainWord',v('X'),v('Y'),v('Z'),v('n'),z,z),gates([natok(v('w')),iff(eq(v('w'),z),T,le(v('d'),v('w')))])))
fn('plainPair','X Y Z n d',pw)
pb=gates([f('plainPair',at('W',v('k')),v('Y'),get(v('W'),add(v('p'),v('k'))),v('n'),v('d'))],f('pairLoop',v('W'),v('Y'),v('p'),v('k1'),v('n'),v('d'),inc(v('k'))))
# k1 is the same block width p, retained only for clear termination (equal arguments).
fn('pairLoop','W Y p k1 n d k',loop(v('k'),v('k1'),pb))
blocks=gates([f('pairLoop',v('W'),at('G',v('j')),v('p'),v('p'),v('n'),v('d'),z)],f('blocks',v('W'),v('G'),v('n'),v('m'),v('d'),inc(v('j')),add(v('p'),v('p'))))
fn('blocks','W G n m d j p',loop(v('j'),v('m'),blocks,eq(v('p'),length(v('W')))))
fn('plain','G n m d W',let('N',f('pow2',v('m'),z,one),gates([shape(v('W'),v('N')),f('vec',at('W',z),v('n')),eq(f('weight',at('W',z),v('n'),z,z),z),f('blocks',v('W'),v('G'),v('n'),v('m'),v('d'),z,one)],tag(0))))
# Strong lower bound: binary inner products and divisibility.
dotstep=iff(eq(at('X',v('i')),one),iff(eq(at('Y',v('i')),one),sub(one,v('p')),v('p')),v('p'))
fn('dot','X Y n i p',loop(v('i'),v('n'),f('dot',v('X'),v('Y'),v('n'),inc(v('i')),dotstep),v('p')))
orthrow=gates([eq(f('dot',v('X'),at('H',v('j')),v('n'),z,z),z)],f('orthRow',v('X'),v('H'),v('n'),v('r'),inc(v('j'))))
fn('orthRow','X H n r j',loop(v('j'),v('r'),orthrow))
orthstep=gates([f('orthRow',at('G',v('i')),v('H'),v('n'),v('r'),z)],f('orth',v('G'),v('H'),v('n'),v('m'),v('r'),inc(v('i'))))
fn('orth','G H n m r i',loop(v('i'),v('m'),orthstep))
resstep=let('w',add(v('p'),at('X',v('i'))),f('residue',v('X'),v('n'),v('q'),inc(v('i')),iff(eq(v('w'),v('q')),z,v('w'))))
fn('residue','X n q i p',loop(v('i'),v('n'),resstep,v('p')))
resrow=gates([eq(f('residue',at('G',v('i')),v('n'),v('q'),z,z),z)],f('resRows',v('G'),v('n'),v('m'),v('q'),inc(v('i'))))
fn('resRows','G n m q i',loop(v('i'),v('m'),resrow))
divbody=gates([f('resRows',v('G'),v('n'),v('m'),v('q'),z)],iff(eq(v('q'),four),f('orth',v('G'),v('G'),v('n'),v('m'),v('m'),z),T))
fn('divisible','G n m q',iff(eq(v('q'),one),T,divbody))
# Canonical subset enumeration and exact adjacency.
substep=let('x',at('I',v('i')),gates([lt(v('x'),v('n')),iff(eq(v('i'),z),T,lt(v('prev'),v('x')))],f('subsetLoop',v('I'),v('n'),v('l'),inc(v('i')),v('x'))))
fn('subsetLoop','I n l i prev',loop(v('i'),v('l'),substep))
fn('subset','I n t',let('l',length(v('I')),gates([le(v('l'),v('t'))],f('subsetLoop',v('I'),v('n'),v('l'),z,z))))
seqstep=gates([eq(at('I',v('i')),add(v('base'),v('i')))],f('sequence',v('I'),v('l'),v('base'),inc(v('i'))))
fn('sequence','I l base i',loop(v('i'),v('l'),seqstep))
pivstep=let('j',sub(v('i'),one),iff(lt(at('P',v('j')),add(sub(v('n'),v('l')),v('j'))),v('j'),f('pivot',v('P'),v('n'),v('l'),v('j'))))
fn('pivot','P n l i',iff(eq(v('i'),z),v('l'),pivstep))
# If i<p, retain prior prefix; otherwise new[i] = newbase+i-p.
ss=iff(lt(v('i'),v('p')),eq(at('I',v('i')),at('P',v('i'))),eq(at('I',v('i')),add(v('base'),sub(v('i'),v('p')))))
fn('sameSuccessor','P I l p base i',loop(v('i'),v('l'),gates([ss],f('sameSuccessor',v('P'),v('I'),v('l'),v('p'),v('base'),inc(v('i'))))))
succA=gates([lt(v('l'),v('t')),shape(v('I'),inc(v('l')))],f('sequence',v('I'),inc(v('l')),z,z))
succB=gates([shape(v('I'),v('l'))],f('sameSuccessor',v('P'),v('I'),v('l'),v('p'),inc(at('P',v('p'))),z))
fn('successor','P I n t',lets([('l',length(v('P'))),('p',f('pivot',v('P'),v('n'),v('l'),v('l')))],iff(eq(v('p'),v('l')),succA,succB)))
# Recompute H-column subset syndrome binary integer by row order.
sps=xor(v('p'),get(v('X'),at('I',v('i'))))
fn('subsetParity','X I l i p',loop(v('i'),v('l'),f('subsetParity',v('X'),v('I'),v('l'),inc(v('i')),sps),v('p')))
synacc=add(add(v('a'),v('a')),f('subsetParity',at('H',v('j')),v('I'),v('l'),z,z))
fn('syndrome','H r I l j a',loop(v('j'),v('r'),f('syndrome',v('H'),v('r'),v('I'),v('l'),inc(v('j')),synacc),v('a')))
# canonical subset row + exact reverse sorted position
setrow=gates([shape(v('row'),three)],lets([('I',at('row',z)),('sy',at('row',one)),('pos',at('row',two))],gates([f('subset',v('I'),v('n'),v('t')),natok(v('sy')),lt(v('pos'),v('s')),eq(at('sorted',v('pos')),v('i')),
 eq(f('syndrome',v('H'),v('r'),v('I'),length(v('I')),z,z),v('sy')),
 iff(eq(v('i'),z),shape(v('I'),z),f('successor',v('P'),v('I'),v('n'),v('t')))],f('setScan',v('S'),v('sorted'),v('H'),v('r'),v('n'),v('t'),v('s'),inc(v('i')),v('I')))))
setfinal=gates([shape(v('P'),v('t'))],f('sequence',v('P'),v('t'),sub(v('n'),v('t')),z))
fn('setScan','S sorted H r n t s i P',loop(v('i'),v('s'),let('row',at('S',v('i')),setrow),setfinal))
sortbody=let('id',at('sorted',v('i')),gates([lt(v('id'),v('s'))],let('row',at('S',v('id')),gates([eq(at('row',two),v('i')),iff(eq(v('i'),z),T,lt(v('prev'),at('row',one)))],f('sortScan',v('S'),v('sorted'),v('s'),inc(v('i')),at('row',one))))))
fn('sortScan','S sorted s i prev',loop(v('i'),v('s'),sortbody))
strongbody=gates([iff(eq(v('q'),one),T,iff(eq(v('q'),two),T,eq(v('q'),four))),le(v('t'),v('n')),eq(add(add(v('t'),v('t')),v('q')),v('d')),natok(v('r')),lt(z,v('s')),shape(v('sorted'),v('s')),
 f('matrix',v('H'),v('r'),v('n')),f('orth',v('G'),v('H'),v('n'),v('m'),v('r'),z),f('divisible',v('G'),v('n'),v('m'),v('q')),
 f('setScan',v('S'),v('sorted'),v('H'),v('r'),v('n'),v('t'),v('s'),z,empty),
 f('sortScan',v('S'),v('sorted'),v('s'),z,z)],tag(2))
fn('strong','G n m d ev',gates([shape(v('ev'),five)],lets([('H',at('ev',z)),('q',at('ev',one)),('t',at('ev',two)),('S',at('ev',three)),('sorted',at('ev',four)),('r',length(v('H'))),('s',length(v('S')))],strongbody)))
# Root exact witness, either exact-distance arm, too-large or one-word special.
zeroMode=gates([eq(v('d'),z),shape(v('witness'),z),shape(v('ev'),z),f('zeroRows',v('G'),v('n'),v('m'),z)],tag(3))
normalMode=gates([lt(z,v('d'))],let('w',f('wordProof',v('G'),v('m'),v('n'),v('witness')),gates([lt(z,v('w'))],
 iff(eq(v('mode'),one),gates([shape(v('ev'),z),lt(v('w'),v('d'))],tag(1)),
 gates([eq(v('w'),v('d'))],iff(eq(v('mode'),z),f('plain',v('G'),v('n'),v('m'),v('d'),v('ev')),f('strong',v('G'),v('n'),v('m'),v('d'),v('ev'))))))))
rootbody=gates([natok(v('n')),natok(v('m')),natok(v('d')),le(v('mode'),three),f('matrix',v('G'),v('m'),v('n'))],iff(eq(v('mode'),three),zeroMode,normalMode))
fn('check','input',gates([shape(v('input'),six)],lets([('n',at('input',z)),('G',at('input',one)),('d',at('input',two)),('mode',at('input',three)),('witness',at('input',four)),('ev',at('input',five)),('m',length(v('G')))],rootbody)))
# Lower AST to resolved tree, with explicit paid bridge only for any live analysis
# operand (0354 bound graph.py admission transform). Every occurrence is distinct.
def compile_program():
 defs={}
 for name,(ps,b) in D.items():
  sites={}
  def guard(x):
   p=x
   while p[0]=='let':p=p[3]
   return f('bridge',x) if p[0]=='caseof' else x
  def emit(e,scope):
   k='s'+str(len(sites));sites[k]=None;op,*a=e
   def ee(c):return emit(c,scope)
   if op=='local':node=[op,scope[a[0]]]
   elif op=='literal':node=[op,a[0]]
   elif op=='call':node=[op,a[0],[ee(x) for x in a[1]]]
   elif op=='prim':node=[op,a[0],[ee(guard(a[1])),ee(guard(a[2]))]]
   elif op=='get':node=[op,ee(guard(a[0])),ee(guard(a[1]))]
   elif op=='length':node=[op,ee(guard(a[0]))]
   elif op=='case':node=[op,a[0],a[1],ee(a[2])]
   elif op=='let':node=[op,ee(a[1]),emit(a[2],{**scope,a[0]:name+'.'+k})]
   elif op=='caseof':
    sub=ee(a[0]);arms=[]
    for i,(binder,x) in enumerate(a[2]):
     arms.append([i,emit(x,{**scope,binder:name+'.'+k+'.b'+str(i)})])
    node=['case_of',sub,a[1],arms,None]
   else:raise ValueError(op)
   sites[k]=node;return k
  root=emit(b,{p:name+'.'+p for p in ps});defs[name]={'parameters':ps,'sites':sites,'root':root}
 return {'entry':'check','definitions':defs}
PROGRAM=compile_program()
CONSTANTS={'zero':0,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'empty':(),'none':NONE,'true':TRUE,'false':FALSE}
DECL={'code':4,'option':2,'truth':2,'order':3}
def strict(v):
 if type(v)==int:assert v>=0
 elif type(v)==tuple:
  for x in v:strict(x)
 elif isinstance(v,Case):assert v.ch in DECL and type(v.j)==int and 0<=v.j<DECL[v.ch];strict(v.p)
 else:raise TypeError(type(v))
def document(obj,key,grant):
 strict(obj);pool={};by={}
 def install(v,label=None):
  if v in by:return by[v]
  if type(v)==int:row=v
  elif type(v)==tuple:row=['tuple',[install(a) for a in v]]
  else:row=['case',v.ch,DECL[v.ch],v.j,install(v.p)]
  k=label or 'p'+str(len(pool));assert k not in pool;pool[k]=row;by[v]=k;return k
 for k,x in CONSTANTS.items():install(x,k)
 ref=install(obj)
 return {'batch':'DOT0363','start':key,'context':{'admission':'dot0363','admission_map':'dot0363-map','build':'dot-linux-reference','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'binary-code-distance','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':ref},'offered':['input'],'grant':grant,'declarations':[['code',4]],'program':PROGRAM,'selection':['check','entry',1],'builtin_pool':['empty','none']}
def encode(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def show(x):
 if type(x)==int:return str(x)
 if isinstance(x,Case):return f'{x.ch}.{x.j}('+show(x.p)+')'
 assert type(x)==tuple;return '⟨'+','.join(map(show,x))+'⟩'
def pack(x):
 if type(x)==int:return x
 if isinstance(x,Case):return {'case':[x.ch,x.j,pack(x.p)]}
 assert type(x)==tuple;return list(map(pack,x))
def unpack(x):
 if type(x)==int:return x
 if type(x)==list:return tuple(map(unpack,x))
 if type(x)==dict:
  a=x['case'];return Case(a[0],a[1],unpack(a[2]))
 raise TypeError(type(x))
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x)==int else 1
class WorkCap(Exception):pass
@dataclass
class Jump:
 d:str
 xs:list
class Meter:
 """Exact E3-b full-funded tariff interpreter, no physical records or cuts."""
 def __init__(self,doc,cap=None):
  self.doc=doc;self.W=self.C=self.E=0;self.cap=cap;self.rows=Counter()
  self.pool={}
  def install(k):
   if k in self.pool:return self.pool[k]
   x=doc['pool'][k]
   if type(x)==int:v=x
   elif x[0]=='tuple':v=tuple(install(a) for a in x[1])
   else:v=Case(x[1],x[3],install(x[4]))
   self.pool[k]=v;return v
  for k in doc['pool']:install(k)
 def pay(self,row,w,c,val):
  if self.cap is not None and self.W+w>self.cap:raise WorkCap((self.W,self.C,self.E,row,w,c))
  self.W+=w;self.C+=c;self.E+=1;self.rows[row]+=1;return val
 def run(self):
  data=self.pool[self.doc['admissions'][self.doc['offered'][0]]]
  self.pay('top.entry',1,0,data);return self.invoke('check',[data])
 def invoke(self,d,xs):
  while True:
   f=self.doc['program']['definitions'][d];env=dict(zip((d+'.'+p for p in f['parameters']),xs,strict=True))
   out=self.eval(d,f['root'],env,True)
   if isinstance(out,Jump):d,xs=out.d,out.xs
   else:return out
 def eval(self,d,s,env,tail=False):
  op,*a=self.doc['program']['definitions'][d]['sites'][s]
  def ee(c):return self.eval(d,c,env)
  def pay(row,w,c,val):return self.pay(row,w,c,val)
  if op=='local':return pay('local.read',1,0,env[a[0]])
  if op=='literal':return pay('literal.read',1,0,self.pool[a[0]])
  if op=='let':return self.eval(d,a[1],{**env,d+'.'+s:ee(a[0])},tail)
  if op=='call':
   xs=[ee(c) for c in a[1]];pay('call.ordinary',1,0,())
   return Jump(a[0],xs) if tail and a[0]==d else self.invoke(a[0],xs)
  if op=='case':
   x=ee(a[2]);return pay('case.form',h(x)+2,2,Case(a[0],a[1],x))
  if op=='case_of':
   x=ee(a[0])
   if not isinstance(x,Case) or x.ch!=a[1]:return NONE
   for i,(j,c) in enumerate(a[2]):
    if j==x.j:return self.eval(d,c,{**env,d+'.'+s+'.b'+str(i):x.p},tail)
   return NONE if a[3] is None else self.eval(d,a[3],env,tail)
  if op=='length':
   x=ee(a[0]);return pay('length.tuple',1+bits(len(x)),bits(len(x)),len(x)) if type(x)==tuple else pay('length.wrong-kind',h(x)+1,0,NONE)
  if op=='get':
   x,i=ee(a[0]),ee(a[1])
   if type(x)==tuple and type(i)==int and i<len(x):return pay('get.inside',2+bits(i),0,x[i])
   return pay('get.outside' if type(x)==tuple and type(i)==int else 'get.wrong-kind',h(x)+h(i)+1,0,NONE)
  if op=='prim':
   x,y=(ee(c) for c in a[1]);k=a[0]
   if type(x)!=int or type(y)!=int:return pay(k+'.wrong-kind',h(x)+h(y)+1,0,NONE)
   a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
   if k=='add':return pay('add.natural',a+b+3*(m+1)+4*p,bits(x+y),x+y)
   if k=='sub':return pay('sub.natural',a+b+a+4*p+2*(m+1),bits(max(x-y,0)),max(x-y,0))
   assert k=='compare';return pay('compare.same-width' if a==b else 'compare.different-width',a+b+4+4*p+(2*m if a==b else 0),2,Case('order',0 if x<y else 2 if x>y else 1,()))
  raise AssertionError(op)
if __name__=='__main__':Path(__file__).with_name('PROGRAM.json').write_bytes(encode(PROGRAM))
