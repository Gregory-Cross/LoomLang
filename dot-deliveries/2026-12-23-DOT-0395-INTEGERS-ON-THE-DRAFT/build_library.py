import pathlib,json,copy
from rewrites_r1 import rewrite
from model import close
ROOT=pathlib.Path('../inputs/dot-deliveries')
def folder(n):return next(ROOT.glob('*DOT-'+n+'-*'))
def load(n,p):return json.loads((folder(n)/p).read_text())
# Distinct site allocation, local and branch bindings derived from actual IDs.
class B:
 def __init__(self,name,params):self.name=name;self.params=params;self.s={}
 def put(self,*a):
  k='v'+str(len(self.s));self.s[k]=list(a);return k
 def R(self,x):return self.put('local',self.name+'.'+x)
 def L(self,x):return self.put('literal',x)
 def C(self,n,*a):return self.put('call',n,list(a))
 def P(self,n,*a):return self.put('prim',n,list(a))
 def case(self,ch,j,x):return self.put('case',ch,j,x)
 def eqone(self,c,yes):
  bad1=self.case('option',0,self.L('empty'));bad2=self.case('option',0,self.L('empty'))
  return self.put('case_of',self.P('compare',c,self.L('one')),'order',[[0,bad1],[1,yes],[2,bad2]],None)
 def data(self,r):return {'parameters':self.params,'root':r,'sites':self.s}
def extend(d):
 ds=d['program']['definitions']
 b=B('gcd',['a','b']);yes=b.C('fromnat',b.C('frac_gcd',b.C('size',b.R('a')),b.C('size',b.R('b'))))
 yes=b.eqone(b.C('z_isint',b.R('b')),yes);yes=b.eqone(b.C('z_isint',b.R('a')),yes);ds['gcd']=b.data(yes)
 b=B('powstep',['a','n','acc'])
 zero=b.R('acc');rec=lambda:b.C('powstep',b.R('a'),b.P('sub',b.R('n'),b.L('one')),b.C('mul',b.R('acc'),b.R('a')))
 root=b.put('case_of',b.P('compare',b.R('n'),b.L('zero')),'order',[[0,rec()],[1,zero],[2,rec()]],None)
 ds['powstep']=b.data(root)
 b=B('power',['a','n']);yes=b.C('powstep',b.R('a'),b.R('n'),b.C('fromnat',b.L('one')))
 yes=b.eqone(b.C('z_isnat',b.R('n')),yes);yes=b.eqone(b.C('z_isint',b.R('a')),yes);ds['power']=b.data(yes)
 return d
def make():
 old=extend(load('0361','LIBRARY.json'));new,changed=rewrite(old,'library')
 return old,new,changed
def prefixed(d,roots,prefix='int_'):
 ds={};keep=set();q=list(roots)
 orig=d['program']['definitions']
 while q:
  n=q.pop()
  if n in keep:continue
  keep.add(n);q.extend(a[1] for a in orig[n]['sites'].values()if a[0]=='call')
 for n in sorted(keep):
  a=copy.deepcopy(orig[n])
  for node in a['sites'].values():
   if node[0]=='call':node[1]=prefix+node[1]
   if node[0]=='local':node[1]=prefix+node[1]
  ds[prefix+n]=a
 return ds
def checkers(new):
 # Actual common signed kernel installed as source-graph copy. Pell is a natural
 # checker; explicitly bridge nat multiplication through signed library.
 pell=load('0373','CHECKER-PELL.json');ds=pell['program']['definitions']
 ds.update(prefixed(new,['fromnat','mul','size']))
 b=B('mul',ds['mul']['parameters']);a,c=b.params
 ds['mul']=b.data(b.C('int_size',b.C('int_mul',b.C('int_fromnat',b.R(a)),b.C('int_fromnat',b.R(c)))))
 # Merge equivalent signed public kernel into prior SNF; its separate private loops retained.
 snf=load('0373','CHECKER-SNF.json');ds=snf['program']['definitions']
 ds.update(prefixed(new,['add','mul','cmp']))
 for n in ['add','mul','cmp']:
  b=B(n,ds[n]['parameters']);ds[n]=b.data(b.C('int_'+n,*[b.R(x) for x in b.params]))
 snf=rewrite(snf,'snf')[0] # original remaining ladder retained if needed
 # For both libraries pool constants union, with exact collision check.
 for graph in (pell,snf):
  for k,v in new['pool'].items():
   if k in graph['pool']:assert graph['pool'][k]==v,(k,graph['pool'][k],v)
   else:graph['pool'][k]=v
  counts=dict(graph['declarations'])
  for k,v in new['declarations']:
   if k in counts:assert counts[k]==v
   else:counts[k]=v
  graph['declarations']=list(map(list,counts.items()))
 return close(pell,'main'),close(snf,'main')
if __name__=='__main__':
 old,new,ch=make()
 for n,d in [('LIBRARY',new),('OLD-LIBRARY',old),('PELL-SIGNED',checkers(new)[0]),('MATRIX-SIGNED',checkers(new)[1])]:
  pathlib.Path(n+'.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
 print(ch)
