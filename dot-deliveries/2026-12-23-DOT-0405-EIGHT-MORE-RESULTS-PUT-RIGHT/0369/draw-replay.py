"""Restore exact bound archive, capture new genuine records, compare all display modes."""
import json,hashlib,pathlib,base64,gzip,tarfile,io,copy,sys,resource,fcntl,tempfile,subprocess,time,collections,importlib.util,xml.etree.ElementTree as ET
P=pathlib.Path(__file__).resolve().parent;E=pathlib.Path(sys.argv[1]);LOCK=pathlib.Path(sys.argv[2])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(E.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def module(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
D=module('final_draw',P/'draw.py');O=module('old_draw',P/'original-draw.py');Q=module('peer_draw',P/'peer-patched-draw.py')
def dump(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def restore():
 out={}
 for m in json.load(open(P/'ARCHIVES.json')):
  xs=[]
  for r in m['parts']:
   b=(P/r['path']).read_bytes();assert sha(b)==r['sha256']and len(b)==r['bytes'];xs.append(b.strip())
  z=base64.b64decode(b''.join(xs));assert sha(z)==m['compressed_sha256']and len(z)==m['compressed_bytes'];b=gzip.decompress(z);assert sha(b)==m['tar_sha256']and len(b)==m['tar_bytes']
  with tarfile.open(fileobj=io.BytesIO(b))as t:
   for r in m['members']:
    x=t.extractfile(r['path']).read();assert sha(x)==r['sha256']and len(x)==r['bytes'];out[r['path']]=x
 return out
def capture(d,obs='ordinary',raw=None):
 b=dump(d)if raw is None else raw
 def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(32<<20,32<<20));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 with open(LOCK,'a')as lk,tempfile.TemporaryFile()as o,tempfile.TemporaryFile()as e:
  fcntl.flock(lk,fcntl.LOCK_EX)
  try:
   try:r=subprocess.run([str(E.resolve()),d['batch']+'/'+d['start'],obs,'program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=5,preexec_fn=cap);rc=r.returncode;err=None
   except subprocess.TimeoutExpired:rc=None;err='timeout'
  finally:fcntl.flock(lk,fcntl.LOCK_UN)
  o.seek(0);e.seek(0);a=o.read();ee=e.read()
 if len(a)>=32<<20 or len(ee)>=32<<20:err='stream-cap'
 return a,{'input_sha256':sha(b),'stdout_sha256':sha(a),'stdout_bytes':len(a),'stderr_sha256':sha(ee),'stderr_bytes':len(ee),'exit':rc,'cap':err,'stderr_head':ee.decode(errors='replace')[:300]}
NS='{http://www.w3.org/2000/svg}'
def flat(s):return ''.join(s.split())
def pair(v):return ','.join('–'if x is None else str(x)for x in v)
def verify(raw,svg,mode):
 root=ET.fromstring(svg);texts=[x.text or''for x in root.iter(NS+'text')];s=flat(''.join(texts));xs=[json.loads(l)for l in raw.splitlines()]
 if xs[0]['kind']=='pre-entry':return {'pre-entry':flat('Refused before the start. No event, nothing paid.')in s and flat(xs[0]['report']['cause'])in s,'no_verify':flat('not checked')in s}
 p=xs[-1]['projection'];body=xs[:-1];events=[x for x in body if x['kind']=='private-event'];commits=[x for x in events if 'commit'in x['terminal']];a=body[0]['initial'];b=body[-1].get('settled',body[-1].get('available'));paid=[sum(x['event_debit'][i]for x in commits)for i in (0,1)]
 result={'allowed':flat('Allowed'+pair(a))in s,'left':flat('left at the end'+pair(b))in s,'total':flat('Total paid'+pair(paid))in s,'count':flat(str(len(commits))+' paid events')in s,'sum_identity':[a[i]-b[i]for i in (0,1)]==paid,'honest':'nottherunorcompleteness'in s and 'notverified'in s and 'missingfinalstep'in s}
 if 'result'in p:result['result']=flat('Returned '+(p['result']if type(p['result'])is str else json.dumps(p['result'],ensure_ascii=False)))in s
 elif 'failure'in p:result['failure']='Failed:'in s
 else:result['stop']='Stopped:'in s
 if 'selected_debit'in p:
  if p['selected_debit']==[0,0]:result['sample']='selectedeventwasnotpaid' in s
  else:result['sample']=flat('paid '+pair(p['selected_debit'])+', then left '+pair(p['available']))in s
 stops=[x for x in events if 'stop'in x['terminal']];cross=0
 if stops:
  assert len(stops)==1;z=stops[0];t=z['terminal']['stop'];result['terminal_site']=flat(D.dump(z['site']))in s
  if 'axis'in t:
   q=z['requested'];de=z['deficits'];result['terminal_request']=flat('requested '+pair(q))in s and 'NOTPAID'in s
   short=t['axis'];result['shortage']=flat('REFUSED: '+short+' is short by '+str(de[0]or de[1]))in s
   if de[1]is None:result['unknownC']='constructionshortageunknown'in s
   cross=sum(bool(x)for x in de)
  else:
   result['host']='INTERRUPTED'in s and flat(str(t['cause']))in s
   if z['requested']is None:result['before-quote']='beforequote,noprice'in s
 if mode!='ledger':
  marks=sum('l10,10m0,-10l-10,10'in x.attrib.get('d','')for x in root.iter(NS+'path'));result['crosses']=marks==cross
 if mode!='timeline':
  # Exact grouped ranges partition private lines and singleton terminal site visible.
  groups=[]
  for t in texts:
   import re
   m=re.match(r'^(\d+)(?:–(\d+))?\. (.*)',t)
   if m and int(m[1])==(groups[-1][1]+1 if groups else 1):groups.append((int(m[1]),int(m[2]or m[1]),m[3]))
  result['groups']=bool(groups)and groups[-1][1]==len(body)
  if stops:
   idx=body.index(stops[0])+1;result['terminal_singleton']=any(lo==hi==idx for lo,hi,_ in groups)
 return result
def render(raw,mode='hybrid',names='current',prov='linux-capture'):
 return D.draw(*D.parse(raw,'E3',names),mode,prov)
def attempt(M,raw,names='current'):
 try:M.parse(raw,'E3',names);return 'ACCEPT'
 except Exception as e:return 'REFUSE:'+str(e)
arch=restore();old_records={pathlib.Path(k).stem:v for k,v in arch.items()if k.startswith('records/')and k.endswith('.jsonl')}
old=[]
for key,raw in old_records.items():
 names='fresh-candidate'if key.startswith('fresh')else'current'
 for mode in ('hybrid','ledger','timeline'):
  try:s=render(raw,mode,names,'synthetic'if names=='fresh-candidate'else'linux-capture');checks=verify(raw,s,mode);ok=all(checks.values());msg=None
  except Exception as e:ok=False;msg=str(e);checks={}
  old.append({'key':key,'mode':mode,'accepted':msg is None,'match':ok,'checks':checks,'error':msg})
  if mode=='hybrid'and msg is None:(P/'R1-OLD-SVG').mkdir(exist_ok=True);(P/'R1-OLD-SVG'/(key+'.svg')).write_text(s)
(P/'R1-OLD-DRAW.json').write_text(json.dumps(old,indent=1)+'\n')
# Historical original exact starts, actual re-capture expected exact raw.
nativeold=[]
for p in sorted((P/'starts').glob('*.json')):
 raw=p.read_bytes();d=json.loads(raw);expected=old_records[p.stem];obs=json.loads(expected.splitlines()[0])['observer'];a,row=capture(d,obs,raw);row.update(key=p.stem,match=a==expected and row['exit']==0 and not row['cap']and row['stderr_bytes']==0);nativeold.append(row)
(P/'R1-OLD-NATIVE.json').write_text(json.dumps(nativeold,indent=1)+'\n')
# New actual input generation: literal costs as old reference, same 1+1+1 prefix.
template=json.load(open(P/'starts/03-work-cut.json'))
def case(key,op,x,y,W,C):
 d=copy.deepcopy(template);d.update(batch='dot0405-draw',start=key);d['context']['program']=key;d['context']['schedule']='no-external-interruption';d['grant']={'W':W,'C':C}
 vals={'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'x':x}
 ylab='x'
 if y!=x:vals['y']=y;ylab='y'
 d['pool']=vals;d['admissions']={'input':'x'};d['offered']=['input'];d['builtin_pool']=['empty','none']
 d['program']={'entry':'main','definitions':{'main':{'parameters':['p'],'root':'r','sites':{'r':['prim',op,['a','b']],'a':['local','main.p'],'b':['literal',ylab]}}}}
 d['selection']=['main','r',1]
 return d
panel=[]
for op in ('add','sub'):
 for x in range(16):
  for y in range(16):panel.append((case(f'{op}-{x}-{y}',op,x,y,10,100),'ordinary','grid'))
for key,x,y,W,C in [('visitor-return',5,2,40,5),('visitor-stop',5,2,35,5),('unknown-C',5,2,3,0),('both-short',5,7,3,0)]:
 panel.append((case(key,'add',x,y,W,C),'linked-exact','featured'))
# Old bound 01/07/09 starts at each actual paid event, host phase stop under full grant.
for source in ('01-repeat-add','07-rule-fits','09-analysis','08-jump'):
 doc=json.load(open(P/'starts'/(source+'.json')));rs=[json.loads(l)for l in old_records[source].splitlines()]
 es=[r for r in rs if r['kind']=='private-event'and 'commit'in r['terminal']]
 for e in es:
  for phase in ('before-quote','hold','commit'):
   d=copy.deepcopy(doc);key=f'host-{source}-{e["definition"]}-{e["occurrence"]}-{e["visit"]}-{phase}';d['batch']='dot0405-draw';d['start']=key;d['context']['program']=key;sel=[e['definition'],e['occurrence'],e['visit']];d['context']['schedule']={'selection':sel,'after':phase,'cause':'test'};d['selection']=sel
   panel.append((d,'linked-exact','host'))
# Specific long stops at work 12996 and targeted after 40 private lines.
long=json.load(open(P/'starts/11-thousand.json'));longrs=[json.loads(l)for l in old_records['11-thousand'].splitlines()]
for kind in ('work','construction','hold'):
 d=copy.deepcopy(long);key='long-'+kind;d['batch']='dot0405-draw';d['start']=key;d['context']['program']=key
 if kind=='work':d['grant']['W']=12996
 else:
  e=next(x for i,x in enumerate(longrs)if i>100 and x.get('kind')=='private-event'and 'commit'in x['terminal']and x['event_debit'][1]>0);sel=[e['definition'],e['occurrence'],e['visit']]
  if kind=='construction':d['grant']['C']=e['committed_pair'][1]-1
  else:d['context']['schedule']={'selection':sel,'after':'hold','cause':'test'}
  d['selection']=sel
 panel.append((d,'linked-exact','long'))
# unpaid ruled call work-short and beforequote with its own site
for label,W in [('rule-unpaid',2)]:
 d=json.load(open(P/'starts/07-rule-fits.json'));d['batch']='dot0405-draw';d['start']=label;d['context']['program']=label;d['grant']['W']=W;panel.append((d,'linked-exact','featured'))
# Write exact panel and freeze commitments before first new capture; generated solely from bound archive.
(P/'R1-DRAW-PANEL.json').write_bytes(dump(panel));(P/'R1-DRAW-PANEL.sha256').write_text(sha((P/'R1-DRAW-PANEL.json').read_bytes())+'  R1-DRAW-PANEL.json\n')
print('old archive',len(old_records),'draw',sum(x['match']for x in old),len(old),'native old',sum(x['match']for x in nativeold),len(nativeold),'new plan',len(panel),flush=True)
if '--plan-only'in sys.argv:sys.exit(0)
R=P/'R1-DRAW-RAW';R.mkdir(exist_ok=True);S=P/'R1-DRAW-SVG';S.mkdir(exist_ok=True)
rows=[]
for d,obs,cohort in panel:
 key=d['start'];a,row=capture(d,obs);r={'key':key,'cohort':cohort,'observer':obs,**row,'old':None,'peer':None,'modes':{}}
 if row['exit']==0 and not row['cap']and not row['stderr_bytes']:
  r['old']=attempt(O,a);r['peer']=attempt(Q,a)
  modes=('hybrid',)if cohort=='grid'else('hybrid','ledger','timeline')
  for mode in modes:
   try:s=render(a,mode);checks=verify(a,s,mode);r['modes'][mode]={'accepted':True,'match':all(checks.values()),'checks':checks,'svg_sha256':sha(s.encode())}
   except Exception as e:r['modes'][mode]={'accepted':False,'match':False,'error':str(e)}
   if cohort!='grid' and r['modes'][mode]['accepted']:(S/(key+'-'+mode+'.svg')).write_text(s)
  if cohort!='grid':(R/(key+'.jsonl')).write_bytes(a)
  events=[x for x in map(json.loads,a.splitlines())if x.get('kind')=='private-event'and 'stop'in x['terminal']]
  r['end_events']=[{'site':x['site'],'visit':x['visit'],'requested':x['requested'],'deficits':x['deficits'],'terminal':x['terminal']}for x in events]
 r['match']=bool(r['modes'])and all(x['match']for x in r['modes'].values())
 rows.append(r)
 with (P/'R1-DRAW-RUNS.jsonl').open('a')as f:f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
 if len(rows)%100==0:print('new',len(rows),sum(x['match']for x in rows),flush=True)
print('new complete',len(rows),sum(x['match']for x in rows),collections.Counter((x['cohort'],x['match'])for x in rows),'old refuses grid',sum(x['cohort']=='grid'and x['old']!='ACCEPT'for x in rows),flush=True)
# Changed result and dropped final step and duplicated rule selection: scope/guard controls.
raw=old_records['01-repeat-add'];rs=[json.loads(l)for l in raw.splitlines()]
fault=[]
x=copy.deepcopy(rs);x[-1]['projection']['result']='⟨12,13⟩';fault.append(('changed-result',x,False))
# use ordinary result with no selected event and no missing final unmatched expectation
x=[json.loads(l)for l in old_records['02-new-tuple-case'].splitlines()];x.pop(-2);fault.append(('dropped-final-paid',x,False))
x=[json.loads(l)for l in old_records['07-rule-fits'].splitlines()];idx=next(i for i,r in enumerate(x)if r.get('transition')=='rule-selection');x.insert(idx,copy.deepcopy(x[idx]));fault.append(('duplicated-rule',x,True))
# changed balance must refuse
x=copy.deepcopy(rs);x[3]['settled'][0]+=1;fault.append(('changed-balance',x,True))
frows=[]
for label,x,want in fault:
 b=b''.join(dump(r)for r in x);a=attempt(D,b);svg=None
 if a=='ACCEPT':svg=render(b)
 ok=(a!='ACCEPT')==want and (svg is None or 'not verified' in svg)
 frows.append({'case':label,'expected_refuse':want,'actual':a,'match':ok,'sha256':sha(b)})
 (R/(label+'.jsonl')).write_bytes(b)
 if svg:(S/(label+'.svg')).write_text(svg)
(P/'R1-DAMAGE-CONTROLS.json').write_text(json.dumps(frows,indent=1)+'\n')
print('scope controls',frows,flush=True)
