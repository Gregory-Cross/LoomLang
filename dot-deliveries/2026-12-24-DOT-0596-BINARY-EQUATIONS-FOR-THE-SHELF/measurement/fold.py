"""New program: only parity definition and call changed from 0592 packed."""
from programs import *
def folded():
 d=packed()
 for i,(name,args,body) in enumerate(d):
  if name=='parityLoop':
   d[i]=name,['n','s','v'],B(lt('s','n'),C('parityLoop','n',add('s','s'),xm('v',sr('v','s'))),bm('v',1))
  if name=='sat':
   def replace(x):
    if isinstance(x,tuple):
     if x[:2]==('call','parityLoop'):return C('parityLoop','n',1,bm('r','w'))
     return tuple(replace(t) for t in x)
    return x
   d[i]=name,args,replace(body)
 return d
if __name__=='__main__': (ROOT/'fold-e4.json').write_text(json.dumps(graph(folded()),indent=2)+'\n')
