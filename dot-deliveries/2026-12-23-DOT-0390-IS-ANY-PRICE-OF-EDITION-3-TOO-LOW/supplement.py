from model import *
import resource,json,collections,itertools
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
counts=collections.Counter();max_ratio=0
for i in range(1,9):
 for j in range(1,9):
  q=wrong('get',i,j);assert q['W']==i+j+1 and q['actions']<=q['W'];counts['get.wrong-kind']+=1
for a in (16,32,64,128,256,1024):
 for b in (1,2,a-1,a,a+1):
  xs=[(1<<(a-1)),(1<<a)-1];ys=[0,1] if b==1 else [(1<<(b-1)),(1<<b)-1]
  for x,y in itertools.product(xs,ys):
   for op in ('add','sub'):
    q=arithmetic(op,x,y);assert q['reserve']<=q['W'];counts['wider:'+op]+=1
   q=compare(x,y);assert q['actions']<=q['W'];counts['wider:compare']+=1
 for j in (0,(1<<(a-1)),(1<<a)-1):
  for i in (0,max(0,j-1),j,j+1):
   q=get(j,i);assert q['actions']<=q['W'];counts['wider:get']+=1
  assert length(j)['W']==1+bits(j);counts['wider:length']+=1
rows=[
 unit('top.entry'),unit('local.read'),unit('literal.read'),unit('call.ordinary'),
 arithmetic('add',3,3),arithmetic('sub',3,5),compare(3,2),compare(1,4),length(5),get(1,0),get(1,1),tuple_row([1,2,3]),case_row(3),
 wrong('add',1,5),wrong('sub',5,1),wrong('compare',1,1),wrong('get',5,6),wrong('length',5)]
for q in rows:
 w,c=q['W'],q['C'];sized=q['row'] in ('add.natural','sub.natural')
 for W in (w-1,w):
  for C in ((c-1,c) if c else (0,)):
   debit=[0,0];size_actions=0;emit=0
   if W<w:phase='work'
   else:
    if sized:size_actions=q['size_actions']
    if C<c:phase='construction'
    else:phase='commit';debit=[w,c];emit=q.get('emission_actions',q['actions'])
   assert (debit==[w,c])==(phase=='commit') and (size_actions==0 if phase=='work' else True)
   counts['phase:'+phase]+=1
   print(json.dumps({'row':q['row'],'grant':[W,C],'debit':debit,'phase':phase,'size_actions':size_actions,'emission_or_payload_actions':emit,'reason':'work first; no digit scan under work refusal; funded sizing on arithmetic construction refusal'}))
print(json.dumps({'counts':counts}))
