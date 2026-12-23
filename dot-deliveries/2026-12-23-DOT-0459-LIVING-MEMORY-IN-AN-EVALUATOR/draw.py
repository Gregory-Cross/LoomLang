import random,json
rng=random.Random(459)
def make(i,kind=None):
 count=0; pool={'a':rng.randrange(1,16),'b':rng.randrange(0,16),'z':0,'one':1,'empty': ['tuple',[]]}; defs={}
 def table(name,params):
  sites={}; defs[name]={'params':params,'sites':sites}
  def e(*a):
   nonlocal count
   count+=1;s='s'+str(count);sites[s]=list(a);return s
  return e
 e=table('f',['p'])
 if kind is None:kind=i%10
 if kind==0:
  # 200 ruled tail loops, with constructor-wrapped state and a decreasing natural.
  x=rng.randrange(0,8);pool['a']=x;pool['box']=['case','truth',1,'a']
  g=table('g',['hidden'])
  stop=g('literal','z')
  comp=g('prim','compare',[g('local','n'),g('literal','z')])
  tail=g('call','g',[g('case','truth',1,g('prim','sub',[g('local','n'),g('literal','one')]))])
  an=g('analysis',comp,'order',[[1,'payload',stop],[2,'other',tail]],None)
  defs['g']['rules']=[{'patterns':[['case','truth',0,None]],'body':g('literal','z')},{'patterns':[['case','truth',1,['var','n']]],'body':an}]
  root=e('call','g',[e('literal','box')])
 elif kind==1:root=e('local','p')
 elif kind==2:root=e('tuple',[e('literal','b'),e('local','p')])
 elif kind==3:root=e('prim','add',[e('local','p'),e('literal','b')])
 elif kind==4:root=e('prim','sub',[e('local','p'),e('literal','b')])
 elif kind==5:root=e('let','x',e('tuple',[e('local','p')]),e('tuple',[e('local','x'),e('local','x')]))
 elif kind==6:root=e('get',e('tuple',[e('literal','a'),e('literal','b')]),e('literal','one'))
 elif kind==7:root=e('length',e('tuple',[e('literal','a') for k in range(rng.randrange(0,9))]))
 elif kind==8:
  g=table('g',['q']);defs['g']['root']=g('tuple',[g('local','q'),g('local','q')]);root=e('tuple',[e('tuple',[]),e('call','g',[e('local','p')])])
 else:root=e('analysis',e('case','truth',1,e('local','p')),'truth',[[1,'x',e('tuple',[e('local','x')])]],e('literal','z'))
 defs['f']['root']=root
 d={'id':str(i),'W':10000,'C':10000,'L':None,'pool':pool,'defs':defs,'entry':'f','arg':'a'}
 if i%4==1:d.update(W=rng.randrange(0,120))
 if i%4==2:d.update(C=rng.randrange(0,12))
 if i%4==3:d.update(L=rng.randrange(0,30))
 return d
if __name__=='__main__':
 for i in range(2000):print(json.dumps(make(i),sort_keys=True))
