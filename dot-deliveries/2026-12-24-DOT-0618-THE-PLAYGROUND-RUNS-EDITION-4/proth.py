# A separate transparent 20-digit Proth witness, no general solver.
import json,sys,hashlib
from pathlib import Path
p=31*2**60+1; a=3; e=(p-1)//2
assert p==35740566642812256257 and pow(a,e,p)==p-1
class D:
 def __init__(self,n,params): self.n=n;self.params=params;self.s={};self.i=0
 def fresh(self):self.i+=1;return 's'+str(self.i)
 def node(self,*v):i=self.fresh();self.s[i]=list(v);return i
 def val(self,name):return self.node('local',self.n+'.'+name)
 def lit(self,x):return self.node('literal',x)
 def op(self,op,x,y):return self.node('prim',op,[x,y])
 def call(self,name,*args):return self.node('call',name,list(args))
 def get(self,t,i):return self.node('get',t,self.lit(i))
 def let(self,initial,body):
  i=self.fresh(); self.s[i]=['let',initial,body(i)];return i
 def choose(self,subject,yes,no):return self.node('case_of',subject,'order',[[1,yes]],no)
 def finish(self,root):return {'parameters':self.params,'root':root,'sites':self.s}
f=D('f',['b','e','m','a'])
def rem(x):return f.get(f.op('divmod',x,f.val('m')),'one')
def loop():
 return f.let(f.choose(f.op('compare',f.op('and',f.val('e'),f.lit('one')),f.lit('zero')),f.lit('one'),f.val('b')),
   lambda factor:f.let(rem(f.op('mul',f.val('a'),f.val(factor))),
     lambda acc:f.call('f',rem(f.op('mul',f.val('b'),f.val('b'))),f.op('shr',f.val('e'),f.lit('one')),f.val('m'),f.val(acc))))
fr=f.choose(f.op('compare',f.val('e'),f.lit('zero')),f.val('a'),loop())
d=D('d',['p']);dr=d.call('f',d.lit('witness'),d.lit('exp'),d.val('p'),d.lit('one'))
doc={'batch':'dot618','start':'proth20','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'prime':p,'witness':a,'exp':e,'one':1,'zero':0},'admissions':{'h':'prime'},'offered':['h'],'builtin_pool':[],'grant':{'W':10000000,'C':1000000},'declarations':[],'program':{'entry':'d','definitions':{'d':d.finish(dr),'f':f.finish(fr)}},'selection':['d',dr,1]}
b=json.dumps(doc,separators=(',',':')).encode()+b'\n';Path(sys.argv[1]).write_bytes(b);print(hashlib.sha256(b).hexdigest(),p,a,e,p-1)
