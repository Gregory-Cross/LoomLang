from starts import *
def V(x):return ['var',x]
def K(j,p=None):return ['con','option',j,[] if p is None else [p]]
def small(key,arg,heads,ret,grant=(100,100),paid=None):
 # heads [(pattern, body-kind)] body can be 'literal' or variable name or recurse var
 s={};rules=[]
 for i,(p,r) in enumerate(heads):
  k='body'+str(i);rules.append({'patterns':[p],'body':k})
  if r=='zero':s[k]=['literal','zero']
  elif r.startswith('recurse:'):
   s[k]=['call','f',['read'+str(i)]];s['read'+str(i)]=['local','f.r'+str(i)+'.'+r.split(':')[1]]
  else:s[k]=['local','f.r'+str(i)+'.'+r]
 doc={'program':{'entry':'main','definitions':{'main':{'parameters':['x'],'root':'call','sites':{'call':['call','f',['read']],'read':['local','main.x']}},'f':{'parameters':['x'],'rules':rules,'sites':s}}},'declarations':[],'pool':{'zero':0,'empty':['tuple',[]]},'builtin_pool':[]}
 return key,start(doc,arg,key,grant),ret,paid or [4,0]
def cases():
 c=Case('option',1,7);z=Case('option',0,());k=K(1,V('a'));fallback=(V('b'),'zero')
 yield small('S01',c,[(k,'a'),fallback],'7')
 yield small('S02',c,[(k,'a'),fallback],'7')
 yield small('S03',c,[fallback,(k,'a')],'0')
 yield small('S04',7,[(k,'a'),(V('b'),'b')],'7')
 yield small('S05',z,[(k,'a'),fallback],'0')
 yield small('S06',z,[(K(0),'zero'),fallback],'0')
 yield small('S07',Case('option',0,7),[(K(0),'zero'),fallback],'0')
 yield small('S08',7,[(k,'a')],None,paid=[3,0])
 yield small('S09',c,[(k,'a'),fallback],None,(2,100),[2,0])
 yield small('S10',c,[(k,'a'),fallback],None,(3,100),[3,0])
 for i,v in enumerate([c,z,7,()]):
  yield small(f'C{i+1:02}',Case('option',1,v),[(K(1,K(1,V('a'))),'a'),fallback],'7' if i==0 else '0')
 for i,heads in enumerate([[(k,'a'),(k,'a'),fallback],[fallback,(k,'a')],[(K(0),'zero'),(k,'a'),fallback],[(K(1),'zero'),(k,'a'),fallback]]):
  yield small(f'C{i+5:02}',c,heads,'0' if i==1 else '7')
 for i,n in enumerate([1,2,5,10]):
  yield small(f'C{i+9:02}',7,[(k,'a')]*n+[(V('b'),'b')],'7')
 for i in range(4):
  a=7
  for _ in range(i):a=Case('option',1,a)
  yield small(f'C{i+13:02}',a,[(k,'recurse:a'),(V('b'),'b')],'7',paid=[4+2*i,0])
 for i in range(4):
  yield small(f'C{i+17:02}',c,[(k,'a'),fallback],None,(i,100),[i,0])
if __name__=='__main__':
 p=P/'corner-starts';p.mkdir(exist_ok=True)
 for key,s,result,paid in cases():save(p/(key+'.json'),s)
