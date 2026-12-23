import sys,pathlib,resource,fcntl,json,copy,base64,unicodedata,hashlib
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
from collision import simple
from template import encode
from capture import capture,strict_lines,sha
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
E=pathlib.Path(sys.argv[1]).resolve();assert sha(E.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def gen():
 for i,label in enumerate(['none','natural-zero','formed','7','nat:7',"['formed', 1]",'formed,1',' lead','trail ','a\x7fb','a\x85b','a\u200bb','']):
  d=simple('definition','d');d['pool']={'e':['tuple',[]],'reserved-none':['case','option',2,0,'e'],label:7};d['builtin_pool']=['e','reserved-none'];d['admissions']={'h':label};d['start']='label-'+str(i);yield 'label',label,d
 for i,handle in enumerate(['','none',' lead','a\x85b']):
  d=simple('definition','d');d['admissions']={handle:'v'};d['offered']=[handle];d['start']='handle-'+str(i);yield 'handle',handle,d
 for batch,start in [('R/a','b'),('R','a/b'),('','')]:
  d=simple('definition','d');d['batch']=batch;d['start']=start;yield 'batch-start',[batch,start],d
 d=simple('definition','d');d['start']='context';d['context']['admission']='formed';d['context']['admission_map']='none';d['context']['program']='Release';d['context']['build']='a\x85b';yield 'context',None,d
 for cause in ('HostStop','Release',' lead','a\x85b'):
  d=simple('definition','d');d['start']='host-'+str(len(cause))+'-'+str(ord(cause[0]));d['context']['schedule']={'selection':['d','n',1],'after':'before-quote','cause':cause};yield 'host',cause,d
 d=simple('definition','d');d['start']='choice-sort';d['declarations']=[['\U00010000',2],['\uffff',2],['é',2],['e\u0301',2]];yield 'choice-sort',None,d
 d=simple('definition','d.a');d['start']='dotted-def';yield 'document-error',None,d
 d=simple('definition','d');d['start']='dotted-site';d['program']['definitions']['d']['sites']={'a.b':['local','d.p']};d['program']['definitions']['d']['root']='a.b';d['selection']=['d','a.b',1];yield 'document-error',None,d
 d=simple('definition','d');d['start']='binder-twice-0393';d['declarations']=[['a',2]];d['pool'].update({'nine':9,'a0':['case','a',2,0,'v'],'a1':['case','a',2,1,'nine']});d['program']['definitions']={'d':{'parameters':['p'],'root':'out','sites':{'out':['tuple',['c0','c1']],'c0':['call','f',['l0']],'c1':['call','f',['l1']],'l0':['literal','a0'],'l1':['literal','a1']}},'f':{'parameters':['q'],'rules':[{'patterns':[['con','a',0,[['var','b0']]]],'body':'u'},{'patterns':[['var','holder']],'body':'r0'}],'sites':{'u':['local','f.r0.b0'],'r0':['case_of','subject','a',[[1,'k']],'fallback'],'subject':['local','f.r1.holder'],'k':['local','f.r0.b0'],'fallback':['literal','v']}}};d['selection']=['d','out',1];yield 'binder-twice',None,d
def walk(x):
 yield x
 if isinstance(x,dict):
  for v in x.values():yield from walk(v)
 elif isinstance(x,list):
  for v in x:yield from walk(v)
def members(rows,k):return [x[k]for x in walk(rows)if isinstance(x,dict) and k in x]
def checks(kind,name,d,rr,ee,z):
 if kind=='document-error':return z['exit']==2 and not rr and bool(ee),{}
 rows=strict_lines(rr);pub=[q['projection']for q in rows if q['kind']=='public-projection'];ev=[q for q in rows if q['kind']=='private-event'];paid=[sum(q['event_debit'][i]for q in ev) for i in (0,1)]
 ok=z['exit']==0 and not ee and len(pub)==1
 p=pub[0] if pub else {};detail={'paid':paid,'projection':p}
 if kind=='host':return ok and paid==[1,0] and p.get('stop',{}).get('cause')==name,detail
 if kind=='binder-twice':
  q=[x for x in ev if x.get('event')=='local' and x.get('definition')=='f' and 'f.r0.b0'in members(x,'binder')]
  detail['equal_binder_events']=[{'occurrence':x.get('occurrence'),'activation':x.get('activation'),'references':members(x,'reference'),'bindings':members(x,'binder')}for x in q]
  return ok and p.get('result')=='⟨7,9⟩' and paid==[18,3] and len(q)==2,detail
 if kind=='label':
  # Reference array is possible elsewhere, but admitted input refers to exact label.
  st=[x.get('start_context',{})for x in ev if x.get('event')=='entry']
  got=members(rows,'admitted_input');detail['admitted_input']=got
  ok=ok and name in got
 if kind=='handle':
  got=members(rows,'offered');detail['offered']=got;ok=ok and [name] in got
 if kind=='batch-start':ok=ok and all(q.get('batch')==name[0] and q.get('start')==name[1] for q in rows)
 if kind=='context':
  detail['context_values']={k:members(rows,k)for k in ('admission','admission_map','program','build')}
  ok=ok and all(d['context'][k] in detail['context_values'][k]for k in detail['context_values'])
 if kind=='choice-sort':
  choices=[x for x in members(rows,'choices')if isinstance(x,dict)]
  detail['choices']=[list(x)for x in choices]
  ok=ok and bool(choices) and all(list(x)==sorted(x,key=lambda y:y.encode('utf8'))for x in choices) and all(z in choices[0]for z in ('é','e\u0301','\uffff','\U00010000'))
 return ok and paid==[2,0] and p.get('result')==7,detail
for i,(kind,name,d) in enumerate(gen()):
 b=encode(d)
 for obs in ('ordinary','linked-exact'):
  z,rr,ee=capture(E,b,d['batch']+'/'+d['start'],obs);good,detail=checks(kind,name,d,rr,ee,z)
  print(json.dumps(dict(i=i,kind=kind,name=name,observer=obs,match=good,details=detail,**z,input_b64=base64.b64encode(b).decode(),stdout_b64=base64.b64encode(rr).decode(),stderr_b64=base64.b64encode(ee).decode()),ensure_ascii=True,separators=(',',':')),flush=True)
