from trial import *
import copy
d=large(1);ob='linked-exact';ss,cs=boundaries(d,ob);j=len(ss)//2
z=json.loads(ss[j]);want=b''.join(cs[j:]);results=[]
for k,v in dict(jobs=[],result=None,stop=None,failure=None,done=False,steps=0,emitted=0,frames=[],n=0,act=0,form=0,last=[0,0],sample=None,av=[0,0],vis=[]).items():
 a=copy.deepcopy(z);before=a['state'][k];a['state'][k]=v
 if before==v:results.append(dict(key=k,status='ALREADY_DEFAULT'));continue
 try:m=Machine.restore(d,ob,canonical(a))
 except Exception as e:results.append(dict(key=k,status='DECODER_REFUSAL',reason=type(e).__name__));continue
 out=[]
 try:
  for _ in range(10000):
   if m.done:break
   m.step();out.append(m.pop_output())
  if not m.done:status='BOUND'
  else:status='SAME_SUFFIX' if b''.join(out)==want else 'DIFFERENT_SUFFIX'
  results.append(dict(key=k,status=status,terminal_equal=m.done and m.snapshot()==ss[-1]))
 except Exception as e:results.append(dict(key=k,status='EXECUTION_ERROR',reason=type(e).__name__))
print(json.dumps(dict(cut=j,results=results),indent=2))
