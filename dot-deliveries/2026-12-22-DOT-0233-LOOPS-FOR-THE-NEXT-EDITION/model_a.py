"""Structured big-step evaluator with local recursive contexts. No import of B."""
import json, sys
class Stop(Exception):pass

def run(case, mode):
 pool={f'n{x}':['nat',x] for x in (0,1,2,3,4,7,9)}
 pool.update({'empty':['tuple'],'none':['case','option',0,'empty']})
 index={json.dumps(v):k for k,v in pool.items()}
 new=0; pair=case['grant'][:]; visits={}; events=[]; structural=[]; paid=0; act=1; sample=None; used=set(); end=None
 def width(n):return max(1,n.bit_length())
 def h(ref):return width(pool[ref][1]) if pool[ref][0]=='nat' else 1
 def emit(site,a,kind,q,sources,effect,form=None):
  nonlocal paid,new,sample,end
  vis=visits.get(site,0)+1;visits[site]=vis
  rec=dict(site=site,visit=vis,activation=a,kind=kind,prior=paid,pre=pair[:],sources=sources,quote=None,deficits=None,fragments=[],hold=[0,0],stage=None,debit=[0,0],post=pair[:],commit=None,terminal=None)
  events.append(rec)
  def hook(phase):return case['hook']==[site,vis,phase]
  def stop(why):
   nonlocal end
   rec['terminal']=why;end=dict(stop=why,site=site,visit=vis,activation=a)
   raise Stop
  if hook('before'):
   rec['fragments']=['hook-before'];stop('scheduled-before')
  rec['quote']=q;rec['deficits']=[max(0,q[i]-pair[i]) for i in range(2)]
  rec['fragments']=['Quote','PairCheck' if kind in ('turn','tuple','tag') else 'WorkCheck']
  if any(rec['deficits']):stop('work' if rec['deficits'][0] else 'construction')
  rec['hold']=q[:];rec['fragments'].append('FullHold')
  if hook('hold'):
   rec['fragments'].append('Release');stop('scheduled-hold')
  if form is not None:
   key=json.dumps(form)
   name=index.get(key)
   if name is None:
    new+=1;name=f'm{new}';index[key]=name;pool[name]=form
   effect={**effect,'formed':name,'content':form}
  paid+=1
  rec['stage']=effect;rec['fragments']+=['Stage','Commit']
  rec['commit']=paid;rec['debit']=q[:]
  pair[:]=[pair[i]-q[i] for i in range(2)];rec['post']=pair[:];rec['terminal']='commit'
  if case['selection']==[site,vis]:sample=[q[:],pair[:]]
  if hook('commit'):stop('scheduled-commit')
  return effect,paid
 def note(site,a,phase,**detail):structural.append(dict(site=site,activation=a,phase=phase,at=len(events),**detail))
 def ev(node,site,a,env):
  nonlocal act
  op=node[0]
  if op=='nat':
   r=f'n{node[1]}';_,k=emit(site,a,'literal',[1,0],[],{'selected':r});return [r,k]
  if op=='local':
   r,o=env[node[1]]
   _,k=emit(site,a,'local',[1,0],[[node[1],r,o]],{'selected':r});return [r,k]
  def child(j):return ev(node[j],site+'.'+str(j-1),a,env)
  if op=='let':
   v=child(1);note(site,a,'let-bind',binding=v);return ev(node[2],site+'.1',a,{**env,'z':v})
  if op=='tuple':
   args=[child(j) for j in range(1,len(node))]
   form=['tuple']+[v[0] for v in args];j=len(args)
   s=sum(h(v[0]) for v in args)
   e,k=emit(site,a,op,[s+j+1,j+1],args,{},form);return [e['formed'],k]
  if op=='tag':
   v=child(1);e,k=emit(site,a,op,[h(v[0])+2,2],[v],{},['case','option',1,v[0]]);return [e['formed'],k]
  if op=='branch':
   note(site,a,'analysis-enter')
   try:v=child(1)
   except Stop:
    note(site,a,'analysis-subject-cut');raise
   val=pool[v[0]]
   if val[0]!='case' or val[1]!='option':
    note(site,a,'analysis-outside',subject=v);return ['none',v[1]]
   if val[2]==1:
    note(site,a,'analysis-select',subject=v,ordinal=1,binding=[val[3],v[1]])
    return ev(node[2],site+'.1',a,{**env,'payload':[val[3],v[1]]})
   note(site,a,'analysis-else',subject=v,ordinal=0)
   return child(3)
  if op=='call':
   v=child(1);assert v[1] not in used and 0<v[1]<=paid;used.add(v[1]);act+=1
   _,k=emit(site,a,'call',[1,0],[v],{'target':'d1','new_activation':act,'binding':v,'assignment':[v[1]]})
   result=ev(['local','p'],'d1.r',act,{'p':[v[0],k]})
   note(site,a,'call-return',produced=result,origin=k);return [result[0],k]
  if op=='for':
   note(site,a,'loop-enter');n=child(1);note(site,a,'loop-bound',bound=n)
   value=pool[n[0]]
   if mode=='K' and value[0]!='nat':
    note(site,a,'loop-outside',bound=n,seed=None);return ['none',n[1]]
   s=child(2);note(site,a,'loop-seed',seed=s)
   if value[0]!='nat':
    note(site,a,'loop-outside',bound=n,seed=s);return ['none',s[1]]
   v=s
   for i in range(value[1]):
    q=[1 if mode=='F' else 1+width(i),0 if mode=='R' and json.dumps(['nat',i]) in index else width(i)]
    e,k=emit(site+'.turn',a,'turn',q,[n,s,v],{'counter':i,'accumulator':v[0]},['nat',i])
    note(site,a,'loop-body-enter',index=i,bindings=[[e['formed'],k],[v[0],k]])
    v=ev(node[3],site+'.2',a,{**env,'x':[e['formed'],k],'y':[v[0],k]})
    note(site,a,'loop-body-return',index=i,result=v)
   note(site,a,'loop-return',result=v);return v
  raise ValueError(op)
 def content(r):
  v=pool[r];return v if v[0]=='nat' else ['tuple']+[content(x) for x in v[1:]] if v[0]=='tuple' else v[:3]+[content(v[3])]
 try:
  _,k=emit('d0.entry',None,'entry',[1,0],[],{'new_activation':1,'binding':'n2'})
  v=ev(case['ast'],'d0.r',1,{'p':['n2',k]});end=dict(returned=v)
 except Stop:pass
 ordinary={'public_actions':[],'later_readable_state':{}}
 if 'returned' in end:ordinary['result']=content(end['returned'][0])
 else:ordinary['stop']=end['stop']
 if sample is None:sample=[[0,0],pair[:]]
 return dict(events=events,structural=structural,values=pool,final=pair,paid=paid,end=end,ordinary=ordinary,linked={**ordinary,'selected_debit':sample[0],'available':sample[1]})

if __name__=='__main__':
 cases=json.load(open(sys.argv[1]))
 for mode in ['base','F','K','R']:
  for c in cases:print(json.dumps({'id':c['id'],'mode':mode,'record':run(c,mode)},sort_keys=True,separators=(',',':')))
