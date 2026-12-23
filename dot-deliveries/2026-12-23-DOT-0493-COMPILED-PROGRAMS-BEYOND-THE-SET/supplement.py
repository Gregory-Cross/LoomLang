import run as h
import json,fcntl,csv,time
r=h.work/'ref/evaluator';h.work=h.root/'supplement-work';h.work.mkdir(exist_ok=True)
def doc(k,n):
 d=json.loads(h.doc('tuple',1));d['start']=f'{k}-{n}'
 defs=d['program']['definitions'];sites={}
 if k in ['arms','rules','analysis']:
  d['declarations']=[['a',max(n,2)]]
  d['pool']['x']=['case','a',max(n,2),max(n,2)-1,'a'];d['builtin_pool']=[]
 if k=='arms':
  sites={'s':['literal','x'],**{f'b{i}':['local','d.p'] for i in range(n)}}
  sites['r']=['case_of','s','a',[[i,f'b{i}'] for i in range(n)],None]
 elif k=='rules':
  sites={'s':['literal','x'],'r':['call','f',['s']]}
  defs['f']={'parameters':['p'],'rules':[{'patterns':[['con','a',i,[['var','v']]]],'body':f'b{i}'} for i in range(n)],'sites':{f'b{i}':['local',f'f.r{i}.v'] for i in range(n)}}
 elif k=='analysis':
  sites={'terminal':['local','d.p']}
  for i in reversed(range(n)):
   sites[f's{i}']=['literal','x']
   sites['r' if i==0 else f'z{i}']=['case_of',f's{i}','a',[[max(n,2)-1,'terminal' if i==n-1 else f'z{i+1}']],None]
 elif k in ['scope','scopefields']:
  for i in range(n):
   sites[f'x{i}']=['local','d.p']
   sites['r' if i==0 else f'z{i}']=['let',f'x{i}','last' if i==n-1 else f'z{i+1}']
  if k=='scope':
   sites['last']=['local','d.r' if n==1 else f'd.z{n-1}']
  else:
   for i in range(100):sites[f'b{i}']=['local','d.r' if i%n==0 else f'd.z{i%n}']
   sites['last']=['tuple',[f'b{i}' for i in range(100)]]
 elif k=='arityfields':
  sites={f'x{i}':['local','d.p'] for i in range(n)};sites['r']=['call','f',list(sites)]
  s={f'b{i}':['local',f'f.p{i%n}'] for i in range(100)};s['r']=['tuple',list(s)]
  defs['f']={'parameters':[f'p{i}' for i in range(n)],'sites':s,'root':'r'}
 elif k=='widefields':
  d['pool']['a']=2**n-1
  sites={f'b{i}':['local','d.p'] for i in range(200 if n==128 else 2)};sites['r']=['tuple',list(sites)]
 defs['d']['sites']=sites
 return json.dumps(d,separators=(',',':')).encode()
cases=[(k,n) for k,ns in [('arms',[3,4,5,8,40]),('rules',[3,4,5,8,40]),('analysis',[2,3,4,6,30]),('scope',[30,59,60,61]),('scopefields',[60]),('arityfields',[40]),('widefields',[128,20000])] for n in ns]
rows=[]
for k,n in cases:
 raw=doc(k,n);d=json.loads(raw)
 with open(h.lock,'a') as l:
  fcntl.flock(l,fcntl.LOCK_EX)
  try:e=h.compile_bundle(raw);err=''
  except Exception as x:e=None;err=str(x)
  for ob in ['ordinary','linked-exact']:
   row={'kind':k,'size':n,'observer':ob,'start_sha':h.sha(raw)}
   try:
    rp=h.run([r,d['batch']+'/'+d['start'],ob,'program-stdin',len(raw)],r.parent,12,raw);row['ref']=h.dig(rp)
    if e:
     _,offer,_=h.prepare(raw,ob);cp=h.native(e,offer);row['native']=h.dig(cp);row['equal']=rp.returncode==cp.returncode==0 and rp.stdout==cp.stdout and len(rp.stdout)>0
    else:row['compile_error']=err
   except Exception as x:row['exception']=str(x)
   rows.append(row);(h.out/'supplement.json').write_text(json.dumps(rows,indent=2)+'\n')
