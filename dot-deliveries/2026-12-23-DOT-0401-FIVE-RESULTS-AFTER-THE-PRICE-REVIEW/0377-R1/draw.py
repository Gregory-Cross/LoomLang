import json,random,sys
from notation import start
def make(f,rng,i):
 n=rng.randrange(1,7);x=rng.randrange(2,64);v=rng.randrange(2,128)
 s={};defs={}
 def add(k,a):s[k]=a;return k
 def local(k,b):return add(k,['local',b])
 def lit(k,b):return add(k,['literal',b])
 def put(name,params,root=None,rules=None):
  nonlocal s
  defs[name]={'parameters':params,'sites':s}
  if root is not None:defs[name]['root']=root
  else:defs[name]['rules']=rules
  s={}
 if f==0:
  for j in range(n):
   add('val'+str(j),['prim','add',[local('x'+str(j),'main.p' if j==0 else 'main.l'+str(j-1)),lit('z'+str(j),'zero')]])
  root=local('out','main.l'+str(n-1))
  for j in range(n-1,-1,-1):root=add('l'+str(j),['let','val'+str(j),root])
  put('main',['p'],root)
 elif f==1:
  add('a',['prim','add',[local('x','main.p'),lit('z','zero')]])
  add('inside',['let',add('q',['prim','add',[local('old','main.outer'),lit('zz','zero')]]),local('use','main.inside')])
  add('twice',['prim','add',['inside','inside']]);put('main',['p'],add('outer',['let','a','twice']))
 elif f==2:
  add('a',['prim','add',[local('x','main.p'),lit('z','zero')]])
  sub=add('subject',['case','option',(i//6)%2,lit('payload','zero')])
  add('choice',['case_of',sub,'option',[[0,local('yes','main.outer')]],lit('else','one')])
  put('main',['p'],add('outer',['let','a','choice']))
 elif f==3:
  put('main',['p'],add('answer',['call','test',[add('arg',['case','option',1,local('x','main.p')])]]))
  body=local('body','test.r0.v');put('test',['p'],rules=[{'patterns':[['con','option',1,[['var','v']]]],'body':body}])
 elif f==4:
  put('main',['p'],add('answer',['call','loop',[local('x','main.p')]]))
  cmp=add('cmp',['prim','compare',[local('n_read','loop.n'),lit('z','zero')]])
  step=add('step',['prim','sub',[local('read','loop.n'),lit('one','one')]])
  jump=add('jump',['call','loop',[step]])
  put('loop',['n'],add('choice',['case_of',cmp,'order',[[1,lit('done','zero')],[2,jump]],lit('other','zero')]))
  x=n
 else:
  a=add('a',['prim','add',[local('x','main.p'),lit('z','zero')]])
  call=add('c',['call','helper',[local('arg','main.a_name')]])
  out=add('out',['tuple',[local('old','main.a_name'),local('new','main.c_name')]])
  put('main',['p'],add('a_name',['let',a,add('c_name',['let',call,out])]))
  put('helper',['x'],add('return',['prim','add',[local('x1','helper.x'),lit('vv','v')]]))
 doc=start({'entry':'main','definitions':defs},{'constants':{'zero':0,'one':1,'v':v if v!=x else v+1000},'choices':{}},x,10**6,10**6)
 doc['batch']='DOT0377';doc['start']=str(i);doc['grant']['L']=10**6;doc['context']['descriptors']['profile']='a4-live';return doc
def panel():
 r=random.Random(377)
 for i in range(3000):yield i,i%6,make(i%6,r,i)
if __name__=='__main__':
 for i,f,d in panel(): print(json.dumps({'id':i,'family':f,'document':d},separators=(',',':')))
