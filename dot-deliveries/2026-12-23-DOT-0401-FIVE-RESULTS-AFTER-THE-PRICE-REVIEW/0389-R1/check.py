import json,resource,collections
from fractions import Fraction
from prices import *
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
widths=list(range(1,17))+[32,64,128,256,512,1024,2048,4096]
maxima={};counts=collections.Counter();max_steps={}
for op in OPS:
 for a in widths:
  for b in widths:
   old,simple,tight=[fields(op,a,b,m) for m in ('old','simple','tight')]
   assert old['W']>=simple['W']>=tight['W']
   for key,num,den in [('old/tight',old,tight),('tight/old',tight,old),('old/simple',old,simple),('simple/old',simple,old)]:
    v=Fraction(num['W'],den['W']);q=maxima.get((op,key))
    if q is None or v>q[0]:maxima[op,key]=(v,a,b)
   print(json.dumps({'op':op,'a':a,'b':b,'old':old['W'],'simple':simple['W'],'tight':tight['W']},separators=(',',':')))
for op in OPS:
 for x in range(128):
  for y in range(16 if op=='shl' else 128):
   a,b=bits(x),bits(y);v,c,g,alpha=schedule(op,x,y);assert v==value(op,x,y) and c==bits(v)
   q=fields(op,a,b);assert c<=q['R'] and g<=q['gamma'] and alpha<=q['alpha'],(op,x,y,c,g,alpha,q)
   counts[op]+=1;key=(op,a,b);max_steps[key]=max(max_steps.get(key,0),g)
for (op,a,b),g in max_steps.items():assert g==fields(op,a,b)['gamma'],(op,a,b,g,fields(op,a,b))
print(json.dumps({'counts':counts,'maxima':{op+' '+key:{'ratio':str(v),'a':a,'b':b} for (op,key),(v,a,b) in maxima.items()},'exact_max_steps_width_cells':len(max_steps)}))
