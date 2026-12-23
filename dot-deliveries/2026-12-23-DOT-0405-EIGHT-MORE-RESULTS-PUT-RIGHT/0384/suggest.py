"""Fail-closed observed-start suggestions for the exact historical E3 reference, not an optimizer licence.
No candidate is returned or emitted until the full original and candidate wire starts return
under both observers with the same mathematical value and the predicted positive work saving.
Current-base and unknown executable NOT RUN. Graph-only hints intentionally withheld.
"""
import argparse,collections,copy,json,pathlib,sys,time
import reference_run as R
def kids(a):
 k=a[0]
 if k in ('call','prim'):return a[2]
 if k=='tuple':return a[1]
 if k=='case':return [a[3]]
 if k in ('length','get','let'):return a[1:]
 if k=='case_of':return [a[1]]+[x[1]for x in a[3]]+([]if a[4]is None else[a[4]])
 return []
def mapkids(a,fn):
 a=copy.deepcopy(a);k=a[0]
 if k in ('call','prim'):a[2]=[fn(x)for x in a[2]]
 elif k=='tuple':a[1]=[fn(x)for x in a[1]]
 elif k=='case':a[3]=fn(a[3])
 elif k in ('length','get','let'):a[1:]=[fn(x)for x in a[1:]]
 elif k=='case_of':a[1]=fn(a[1]);a[3]=[[j,fn(x)]for j,x in a[3]];a[4]=None if a[4]is None else fn(a[4])
 return a
def end(sites,s):
 seen=set()
 while sites[s][0]=='let':
  if s in seen:raise ValueError('cycle')
  seen.add(s);s=sites[s][2]
 return s
def operands(sites):
 o=set()
 for a in sites.values():
  if a[0]in('prim','length','get'):
   for t in kids(a):
    while t not in o:
     o.add(t)
     if sites[t][0]!='let':break
     t=sites[t][2]
 return o
def structural_candidates(g):
 """INTERNAL candidates only; never suggestions or admission evidence."""
 defs=g['definitions'];out=[]
 for d,v in defs.items():
  s=v['sites'];op=operands(s)
  for k,a in s.items():
   if a[0]=='let':
    z=s[a[1]]
    if s[a[2]]==['local',d+'.'+k]:
     if not(k in op and s[end(s,a[1])][0]=='case_of'):out.append({'def':d,'site':k,'rule':1,'W_per_reach':1})
    elif z[0]in('local','literal'):out.append({'def':d,'site':k,'rule':3,'W_per_reach':1})
   if a[0]!='call'or d==a[1]or not all(s[x][0]in('local','literal')for x in a[2]):continue
   f=defs[a[1]]
   if 'root'not in f or len(f['sites'])>8:continue
   if any(x[0]in('let','case_of')or x[0]=='call'and x[1]in(d,a[1])for x in f['sites'].values()):continue
   if any(x[0]=='local'and x[1]not in {a[1]+'.'+p for p in f['parameters']}for x in f['sites'].values()):continue
   out.append({'def':d,'site':k,'rule':8,'callee':a[1],'W_per_reach':1+len(a[2])})
 return out
def splice(g,q):
 """One candidate. Preserve all unrelated definitions and lexical references, then actual admission."""
 g=copy.deepcopy(g);defs=g['definitions'];d,k=q['def'],q['site'];v=defs[d];s=v['sites'];a=s[k]
 if q['rule']in(1,3):
  i,b=a[1:];swap=i if q['rule']==1 else b
  if q['rule']==3:
   z=s[i]
   for site,x in list(s.items()):
    if x==['local',d+'.'+k]:s[site]=copy.deepcopy(z)
  del s[k];del s[b if q['rule']==1 else i]
  def fn(x):return swap if x==k else x
  v['sites']={t:mapkids(a,fn)for t,a in s.items()}
  if 'root'in v:v['root']=fn(v['root'])
  else:
   for rr in v['rules']:rr['body']=fn(rr['body'])
 else:
  f=defs[a[1]];args=dict(zip([a[1]+'.'+p for p in f['parameters']],[copy.deepcopy(s[t])for t in a[2]],strict=True));counter=0
  def fresh():
   nonlocal counter
   while True:
    counter+=1;n='dot384_'+str(counter)
    if n not in s and n not in v['parameters']:return n
  def clone(t,dest=None):
   dest=dest or fresh();x=f['sites'][t];s[dest]=copy.deepcopy(args[x[1]])if x[0]=='local'else mapkids(x,clone);return dest
  clone(f['root'],k)
  for t in set(a[2]):del s[t]
 return g
def verify(doc,evaluator,lock,raw=None,limit=64,seconds=60):
 if type(doc)is not dict or 'program'not in doc:return [],{'status':'WITHHELD: full start required'}
 if doc.get('context',{}).get('schedule')!='no-external-interruption':return [],{'status':'WITHHELD: scheduled interruption outside scope'}
 if type(doc.get('grant'))is not dict or set(doc['grant'])!={'W','C'}:return [],{'status':'WITHHELD: both allowances required'}
 if limit<0 or limit>64:raise ValueError('candidate budget must be 0..64')
 t=time.monotonic()
 def call(d,obs,b=None):return R.run(d,evaluator,lock,obs,raw=b)
 base=[call(doc,obs,raw)for obs in ('ordinary','linked-exact')]
 if any(x['status']!='RETURN'for x in base):return [],{'status':'WITHHELD: original not full return in both observers','baseline':base}
 if base[0]['terminal']!=base[1]['terminal']or base[0]['paid']!=base[1]['paid']:return [],{'status':'WITHHELD: baseline views differ','baseline':base}
 verified=[];withheld=[];cands=structural_candidates(doc['program']);budget=len(cands)
 for q in cands[:limit]:
  if time.monotonic()-t>=seconds:break
  try:
   cand=copy.deepcopy(doc);cand['program']=splice(doc['program'],q)
   visits=sum((d,s)==(q['def'],q['site'])for d,s in base[0]['calls'if q['rule']==8 else 'lets'])
   if not visits:withheld.append({**q,'status':'WITHHELD: unvisited site'});continue
   rows=[call(cand,obs)for obs in ('ordinary','linked-exact')]
   if any(x['status']!='RETURN'for x in rows):
    withheld.append({**q,'status':'WITHHELD: candidate refused, stopped, incomplete or capped','reference_status':[x['status']for x in rows],'reference_detail':[x.get('report',x.get('stderr_head',''))for x in rows]});continue
   delta=[a-b for a,b in zip(base[0]['paid'],rows[0]['paid'])]
   expected=[q['W_per_reach']*visits,0]
   if delta!=expected or delta[0]<=0 or any(x['terminal']!=base[i]['terminal']or x['paid']!=rows[0]['paid']for i,x in enumerate(rows)):
    withheld.append({**q,'status':'WITHHELD: result or exact price differs'});continue
   verified.append({'suggestion':{**q,'reached':visits,'saving':delta,'input_sha256':rows[0]['input_sha256'],'evaluator_sha256':R.EV_SHA,'observed':'exact full start and both observers only'},'candidate':cand,'reference':rows})
  except (ValueError,TypeError,KeyError,IndexError,RecursionError,MemoryError)as e:withheld.append({**q,'status':'WITHHELD: candidate construction failed','reason':str(e)})
 return verified,{'status':'historical exact reference only','baseline':base,'structural_candidate_count':budget,'withheld':withheld,'unattempted':budget-len(verified)-len(withheld)}
def suggestions(doc,evaluator,lock,raw=None):return [x['suggestion']for x in verify(doc,evaluator,lock,raw)[0]]
def main():
 p=argparse.ArgumentParser();p.add_argument('document');p.add_argument('--evaluator');p.add_argument('--lock');p.add_argument('--emit');p.add_argument('--limit',type=int,default=64);a=p.parse_args()
 if not(a.evaluator and a.lock):
  print(json.dumps({'suggestions':[],'status':'WITHHELD: exact reference evaluator and shared lock required; graph-only hints not suggestions'}));return 2
 try:
  b=pathlib.Path(a.document).read_bytes();d=R.load(b);v,report=verify(d,a.evaluator,a.lock,b,limit=a.limit)
  if a.emit:
   if not v:print(json.dumps({'suggestions':[],'audit':report}));return 2
   best=max(v,key=lambda x:x['suggestion']['saving'][0]);out=pathlib.Path(a.emit);data=R.wire(best['candidate']);assert R.sha(data)==best['suggestion']['input_sha256']
   with out.open('xb')as f:f.write(data)
   report['emitted']=best['suggestion']
  print(json.dumps({'suggestions':[x['suggestion']for x in v],'audit':report},ensure_ascii=False));return 0
 except (AssertionError,ValueError,TypeError,KeyError,IndexError,OSError,RecursionError,MemoryError)as e:
  print(json.dumps({'suggestions':[],'status':'WITHHELD: '+str(e)}));return 2
if __name__=='__main__':sys.exit(main())
