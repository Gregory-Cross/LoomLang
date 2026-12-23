import run as h
import json,fcntl
r=h.work/'ref/evaluator';h.work=h.root/'correction-work';h.work.mkdir(exist_ok=True)
def doc(k,n):
 d=json.loads(h.doc('tuple',1));d['start']=f'{k}-corrected-{n}'
 defs=d['program']['definitions'];sites={};d['declarations']=[['a',max(n,2)]]
 d['pool']['x']=['case','a',max(n,2),max(n,2)-1,'a'];d['builtin_pool']=[]
 if k=='rules':
  sites={'s':['literal','x'],'r':['call','f',['s']]}
  defs['f']={'parameters':['p'],'rules':[{'patterns':[['con','a',i,[['var','v']]]],'body':f'b{i}'} for i in range(n-1)]+[{'patterns':[['var','v']],'body':f'b{n-1}'}],'sites':{f'b{i}':['local',f'f.r{i}.v'] for i in range(n)}}
 else:
  sites={'terminal':['local','d.p']}
  for i in reversed(range(n)):
   sites[f's{i}']=['literal','x'];sites[f'fallback{i}']=['local','d.p']
   sites['r' if i==0 else f'z{i}']=['case_of',f's{i}','a',[[max(n,2)-1,'terminal' if i==n-1 else f'z{i+1}']],f'fallback{i}']
 defs['d']['sites']=sites
 return json.dumps(d,separators=(',',':')).encode()
rows=[]
for k,ns in [('rules',[3,4,5,8,40]),('analysis',[2,3,4,6,30]),('depth',[65])]:
 for n in ns:
  raw=h.doc(k,n,0) if k=='depth' else doc(k,n);d=json.loads(raw)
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
      if k=='depth':
       for name,p in [('reference',rp),('native',cp)]:
        proj=json.loads(p.stdout.splitlines()[-1])['projection'];row[name+'_projection_keys']=list(proj)
        row[name+'_projection_status']={key:val for key,val in proj.items() if key in ('kind','status','phase','cause','stop','outcome') and not isinstance(val,(dict,list))}
       row['native_stop_event']={key:val for key,val in json.loads(cp.stdout.splitlines()[-2]).items() if key in ('phase','cause','definition','site','event','state') and not isinstance(val,(dict,list))}
     else:row['compile_error']=err
    except Exception as x:row['exception']=str(x)
    rows.append(row);(h.out/'correction.json').write_text(json.dumps(rows,indent=2)+'\n')
