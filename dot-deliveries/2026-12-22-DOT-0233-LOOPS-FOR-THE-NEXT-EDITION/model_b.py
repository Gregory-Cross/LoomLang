"""Independent continuation-stack machine. No recursive evaluation and no import of A."""
import json,sys
def run(c,variant):
 values={('n'+str(i)):['nat',i] for i in [0,1,2,3,4,7,9]}
 values['empty']=['tuple'];values['none']=['case','option',0,'empty']
 cash=list(c['grant']);seq=[];slog=[];ncommit=0;next_name=1;next_activation=2
 selected=None;final=None;seen={};used_witness=[]
 stack=[];answers=[]
 def bits(n):return len(bin(n)[2:])
 def contrib(ref):
  d=values[ref]
  if d[0]=='nat':return bits(d[1])
  return 1
 def mark(p,a,s,**kw):
  slog.append({'site':p,'activation':a,'phase':s,'at':len(seq),**kw})
 def purchase(p,a,k,price,args,stage,content=None):
  nonlocal ncommit,next_name,final,selected,cash
  v=seen.get(p,0)+1;seen[p]=v
  line={'site':p,'visit':v,'activation':a,'kind':k,'prior':ncommit,'pre':list(cash),'sources':args,'quote':None,'deficits':None,'fragments':[],'hold':[0,0],'stage':None,'debit':[0,0],'post':list(cash),'commit':None,'terminal':None}
  seq.append(line)
  intervention=c['hook'];before=intervention==[p,v,'before']
  halt=None
  if before:
   line['fragments'].append('hook-before');halt='scheduled-before'
  else:
   line['quote']=price
   line['deficits']=[max(price[0]-cash[0],0),max(price[1]-cash[1],0)]
   line['fragments']=['Quote','PairCheck' if k=='turn' or k=='tuple' or k=='tag' else 'WorkCheck']
   if price[0]>cash[0]:halt='work'
   elif price[1]>cash[1]:halt='construction'
   else:
    line['hold']=list(price);line['fragments'].append('FullHold')
    if intervention==[p,v,'hold']:
     line['fragments'].append('Release');halt='scheduled-hold'
    else:
     if content is not None:
      matching=[key for key,obj in values.items() if obj==content]
      if matching:ref=matching[0]
      else:
       ref='m'+str(next_name);next_name+=1;values[ref]=content
      stage=dict(stage,formed=ref,content=content)
     line['stage']=stage;line['fragments'].extend(('Stage','Commit'))
     ncommit+=1
     cash=[cash[0]-price[0],cash[1]-price[1]]
     line.update(commit=ncommit,post=list(cash),debit=list(price),terminal='commit')
     if [p,v]==c['selection']:selected=[list(price),list(cash)]
     if intervention==[p,v,'commit']:halt='scheduled-commit'
  if halt is not None:
   line['terminal']=halt;final={'stop':halt,'site':p,'visit':v,'activation':a}
   return None
  return stage,ncommit
 def schedule(node,p,a,env):stack.append(('eval',node,p,a,env))
 def scope(p,j):return p+'.'+str(j)
 obj=purchase('d0.entry',None,'entry',[1,0],[],{'binding':'n2','new_activation':1})
 if obj:schedule(c['ast'],'d0.r',1,{'p':['n2',obj[1]]})
 while stack and final is None:
  label,*parts=stack.pop()
  if label=='eval':
   node,p,a,env=parts;op=node[0]
   if op=='nat' or op=='local':
    if op=='nat':ref='n'+str(node[1]);source=[];kind='literal'
    else:
     ref,origin=env[node[1]];source=[[node[1],ref,origin]];kind='local'
    z=purchase(p,a,kind,[1,0],source,{'selected':ref})
    if z:answers.append([ref,z[1]])
   elif op in ('tuple','tag'):
    stack.append(('form',op,node,p,a,env,len(answers)))
    for j in range(len(node)-1,0,-1):schedule(node[j],scope(p,j-1),a,env)
   elif op=='let':
    stack.append(('let-bound',node,p,a,env));schedule(node[1],scope(p,0),a,env)
   elif op=='branch':
    mark(p,a,'analysis-enter');stack.append(('branch-subject',node,p,a,env));schedule(node[1],scope(p,0),a,env)
   elif op=='call':
    stack.append(('call-arg',p,a));schedule(node[1],scope(p,0),a,env)
   elif op=='for':
    mark(p,a,'loop-enter');stack.append(('loop-bound',node,p,a,env));schedule(node[1],scope(p,0),a,env)
   else:raise AssertionError(op)
  elif label=='form':
   op,node,p,a,env,start=parts
   supplied=answers[start:];del answers[start:]
   if op=='tuple':
    l=len(supplied);val=['tuple']+[x[0] for x in supplied];charge=[sum(contrib(x[0]) for x in supplied)+l+1,l+1]
   else:
    val=['case','option',1,supplied[0][0]];charge=[contrib(supplied[0][0])+2,2]
   z=purchase(p,a,op,charge,supplied,{},val)
   if z:answers.append([z[0]['formed'],z[1]])
  elif label=='let-bound':
   node,p,a,env=parts;x=answers.pop();mark(p,a,'let-bind',binding=x)
   env2=env.copy();env2['z']=x;schedule(node[2],scope(p,1),a,env2)
  elif label=='branch-subject':
   node,p,a,env=parts;x=answers.pop();v=values[x[0]]
   if v[0]!='case' or v[1]!='option':
    mark(p,a,'analysis-outside',subject=x);answers.append(['none',x[1]])
   elif v[2]==1:
    binding=[v[3],x[1]];mark(p,a,'analysis-select',subject=x,ordinal=1,binding=binding)
    env2=env.copy();env2['payload']=binding;schedule(node[2],scope(p,1),a,env2)
   else:
    mark(p,a,'analysis-else',subject=x,ordinal=0);schedule(node[3],scope(p,2),a,env)
  elif label=='call-arg':
   p,a=parts;x=answers.pop()
   assert x[1] not in used_witness and x[1]<=ncommit and x[1]>0
   used_witness.append(x[1]);target_a=next_activation;next_activation+=1
   z=purchase(p,a,'call',[1,0],[x],{'target':'d1','new_activation':target_a,'binding':x,'assignment':[x[1]]})
   if z:
    stack.append(('call-return',p,a,z[1]))
    schedule(['local','p'],'d1.r',target_a,{'p':[x[0],z[1]]})
  elif label=='call-return':
   p,a,origin=parts;x=answers.pop();mark(p,a,'call-return',produced=x,origin=origin);answers.append([x[0],origin])
  elif label=='loop-bound':
   node,p,a,env=parts;b=answers.pop();mark(p,a,'loop-bound',bound=b)
   if variant=='K' and values[b[0]][0]!='nat':
    mark(p,a,'loop-outside',bound=b,seed=None);answers.append(['none',b[1]])
   else:
    stack.append(('loop-seed',node,p,a,env,b));schedule(node[2],scope(p,1),a,env)
  elif label=='loop-seed':
   node,p,a,env,b=parts;s=answers.pop();mark(p,a,'loop-seed',seed=s)
   if values[b[0]][0]!='nat':
    mark(p,a,'loop-outside',bound=b,seed=s);answers.append(['none',s[1]])
   else:stack.append(('step',node,p,a,env,b,s,0,s))
  elif label=='step':
   node,p,a,env,b,s,i,v=parts
   if i==values[b[0]][1]:
    mark(p,a,'loop-return',result=v);answers.append(v)
   else:
    w=bits(i);fee=1 if variant=='F' else w+1
    cc=0 if variant=='R' and any(d==['nat',i] for d in values.values()) else w
    z=purchase(p+'.turn',a,'turn',[fee,cc],[b,s,v],{'counter':i,'accumulator':v[0]},['nat',i])
    if z:
     xi=[z[0]['formed'],z[1]];yi=[v[0],z[1]]
     mark(p,a,'loop-body-enter',index=i,bindings=[xi,yi])
     env2=dict(env,x=xi,y=yi)
     stack.append(('loop-next',node,p,a,env,b,s,i));schedule(node[3],scope(p,2),a,env2)
  elif label=='loop-next':
   node,p,a,env,b,s,i=parts;v=answers.pop();mark(p,a,'loop-body-return',index=i,result=v)
   stack.append(('step',node,p,a,env,b,s,i+1,v))
 if final is not None:
  for task in reversed(stack):
   if task[0]=='branch-subject':
    _,_,p,a,_=task;mark(p,a,'analysis-subject-cut')
 else:
  assert len(answers)==1;final={'returned':answers.pop()}
 def expand(r):
  # independent value decoder, finite immutable DAG
  d=values[r]
  if d[0]=='nat':return list(d)
  if d[0]=='case':return list(d[:3])+[expand(d[-1])]
  return ['tuple']+[expand(k) for k in d[1:]]
 public={'public_actions':[],'later_readable_state':{}}
 if 'returned' in final:public['result']=expand(final['returned'][0])
 else:public['stop']=final['stop']
 if selected is None:selected=[[0,0],cash]
 return {'events':seq,'structural':slog,'values':values,'final':cash,'paid':ncommit,'end':final,'ordinary':public,'linked':dict(public,selected_debit=selected[0],available=selected[1])}
if __name__=='__main__':
 for v in ('base','F','K','R'):
  for c in json.load(open(sys.argv[1])):
   print(json.dumps({'id':c['id'],'mode':v,'record':run(c,v)},sort_keys=True,separators=(',',':')))
