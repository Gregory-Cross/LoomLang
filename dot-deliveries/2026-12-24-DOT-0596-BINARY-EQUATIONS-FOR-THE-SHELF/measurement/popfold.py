"""Change only packed ordinary-kind code.0 popcount and width threading."""
from programs import *
from p13packed import d as old
def defs():
 out=[]
 for name,args,body in old:
  if name=='pop':
   out.append(('mask',['n','span','a'],B(lt('span','n'),C('mask','n',add('span','span'),P('or','a',sh('a','span'))),'a')))
   args=['n','s','v']
   body=B(lt('s','n'),T('a',C('mask','n',add('s','s'),sub(sh(1,'s'),1)),C('pop','n',add('s','s'),add(bm('v','a'),bm(sr('v','s'),'a')))),'v')
  else:
   if name in ('pairs','blocks'):args=args+['n']
   def replace(x):
    if isinstance(x,tuple):
     if x[:2]==('call','pop'):return C('pop','n',1,x[2])
     if x[:2] in (('call','pairs'),('call','blocks')):return tuple(replace(t) for t in x)+('n',)
     return tuple(replace(t) for t in x)
    return x
   body=replace(body)
  out.append((name,args,body))
 return out
def gen():
 import inspect
 src=inspect.getsource(graph).replace("'four':4,","'four':4,'five':5,'six':6,").replace("4:'four'}","4:'four',5:'five',6:'six'}")
 loc={};exec(src,{},loc)
 p=loc['graph'](defs());p['declarations']=[['code',4]];p['pool']['sat']=['case','code',4,0,'empty'];p['pool']['unsat']=['case','code',4,1,'empty']
 return p
if __name__=='__main__':(ROOT/'p13fold-e4.json').write_text(json.dumps(gen(),indent=2)+'\n')
