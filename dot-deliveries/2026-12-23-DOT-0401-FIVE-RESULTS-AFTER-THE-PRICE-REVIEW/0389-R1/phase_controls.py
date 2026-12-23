from prices import *
import json,resource
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
def quote(op,a,b,W,mode):
 if op=='shl' and b>=bits(W)+2:return {'certified':True,'bound_power':b-1,'reads':0}
 f=fields(op,a,b,mode);return {'certified':False,'W':f['W'],'reads':0}
for W in [0,1,2,7,8,1023]:
 for b in range(bits(W)+1,bits(W)+4):
  q=quote('shl',1,b,W,'tight')
  assert q['certified']==(b>=bits(W)+2)
  if q['certified']:assert b-1>bits(W) and q['reads']==0
  print(json.dumps(dict(control='certified',grant_W=W,b=b,**q)))
for op,x,y in [('and',1023,1),('or',255,3),('xor',255,255),('shl',0,8),('shl',1,8),('shr',8,20),('shr',8,9),('shr',8,2)]:
 a,b=bits(x),bits(y);old=fields(op,a,b,'old')['W'];tight=fields(op,a,b)['W'];c=bits(value(op,x,y))
 for W in [old-1,tight,tight-1]:
  for C in [c,c-1]:
   for mode in ['old','tight']:
    q=quote(op,a,b,W,mode);phase='work';spent=[0,0];reads=0;size_obs=emit_obs=0
    if not q['certified'] and W>=q['W']:
     z,cv,g,alpha=schedule(op,x,y);assert cv==c
     reads=alpha;phase='construction'
     if op in ('and','or','xor'):
      t=min(a,b) if op=='and' else max(a,b)
      size_obs=sum(max(0,min(t,w)-c+1) for w in (a,b))
      if C>=c:emit_obs=sum(min(c,w) for w in (a,b))
     elif op=='shl':
      size_obs=b+(a==1)
      if C>=c:emit_obs=a if x else 0
     elif b<=bits(a):
      size_obs=b
      if C>=c:emit_obs=max(0,a-y)
     if C>=c:phase='commit';spent=[q['W'],c]
    print(json.dumps(dict(control='phase',op=op,x=x,y=y,mode=mode,W=W,C=C,phase=phase,spent=spent,full_schedule_distinct_upper_if_work_funded=reads,size_read_observations=size_obs,emit_read_observations=emit_obs,quote=q)))
