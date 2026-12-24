"""Blind page-derived synthetic starts/records; no checker import or old panel."""
import copy,json,hashlib
def wire(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()+b'\n'
def sha(x):return hashlib.sha256(x).hexdigest()
def place(d,o):return dict(definition=d,occurrence=o,site=d+'.'+o)
def pay(d,o,a,i):return dict(**place(d,o),activation=a,commit_ordinal=i,visit=1)
def base(i,complex=False,observer='ordinary'):
 x='x';v=i+10;payload=v if i in (0,9) else 100+i;pr=x if payload==v else 'y'
 pool={x:v}
 if complex:
  if payload!=v:pool[pr]=payload
  pool['c']=['case','truth',2,1,pr]
 root={'parameters':['p'],'sites':{'r':['local','d.p']},'root':'r'}
 defs={'d':root}
 if complex:
  defs={'d':{'parameters':['p'],'sites':{'r':['call','f',['a']],'a':['local','d.p']},'root':'r'},
  'f':{'parameters':['p'],'rules':[{'patterns':[['var','b0']],'body':'L'}],
       'sites':{'L':['let','r0','out'],'r0':['case_of','subj','truth',[[1,'br']],'els'],
                'subj':['literal','c'],'br':['literal',pr],'els':['literal',x],'out':['local','f.r0.b0']}}}
 d=dict(batch=f'blind{i}',start=f'a{i}',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',scope='serial-root',schedule='no-external-interruption'),pool=pool,admissions={'h':x},offered=['h'],builtin_pool=[],grant={'W':20,'C':0},declarations=[],program={'entry':'d','definitions':defs},selection=['f','out',1] if complex else ['d','r',1])
 env=dict(batch=d['batch'],start=d['start'],observer=observer)
 ctx={**d['context'],'admitted_input':x,'choices':{'option':2,'order':3,'truth':2},'entry':'d','grant':d['grant'],'meaning_manifest':{'head_coverage':{'f':'all-variable-head'} if complex else {},'possible_effects':[]},'offered':d['offered'],'selection':d['selection']}
 rows=[]
 def event(dn,o,a,op,k,stage,src,pending=None,prepay=None):
  p=pay(dn,o,1 if a is None else a,k)
  q=dict(phase='Quote',requested=[1,0])
  if prepay is not None:q['prepayment']=prepay
  fs=[q,dict(phase='WorkCheck',affordable=True),dict(phase='FullHold',pair=[1,0],unreserved=[20-k,0]),dict(phase='Stage',**stage),dict(phase='Commit',debit=[1,0],paid_event=p,publication=stage)]
  rows.append(dict(**env,**place(dn,o),activation=a,attempted_debit=[1,0],balances_before=[21-k,0],committed_pair=[k,0],committed_prefix_after=k,committed_prefix_before=k-1,debit_attempted=True,deficits=[0,0],event=op,event_debit=[1,0],fragments=fs,held_account=[],holds_consumed=[[1,0]],holds_reached=[[1,0]],holds_released=[],initial=[20,0],kind='private-event',latest_debit=[1,0],outstanding=[0,0],pending_arguments=pending or [],phase='Commit',request_prefix=[],requested=[1,0],settled=[20-k,0],source=src,start_context=ctx,terminal={'commit':p},trail_prefix=[],visit=1))
  return p
 def structure(dn,o,a,k,tr,**extra):rows.append(dict(**env,**place(dn,o),activation=a,available=[20-k,0],committed_prefix=k,kind='private-structure',start_context=ctx,transition=tr,**extra))
 eb=dict(binder='d.p',bound_by_commit=1,reference=x)
 event('d','entry',None,'entry',1,dict(activation=1,bindings=[eb],definition='d'),dict(binder='d.p',handle='h',reference=x))
 if not complex:event('d','r',1,'local',2,dict(reference=x),eb); k=2
 else:
  pa=event('d','a',1,'local',2,dict(reference=x),eb,pending=[dict(**place('d','r'),activation=1,child='a',completed=[],position=1,target='f')])
  pre=[dict(position=1,reference=x,paid_event=pa)]
  event('d','r',1,'call',3,dict(activation=2,bindings=[dict(binder='f.p',bound_by_commit=3,reference=x)],definition='f'),dict(child_sites=['a'],formals=['f.p'],target='f'),prepay=pre)
  rb=dict(activation=2,argument_paid_event=pa,argument_reference=x,binder='f.r0.b0',bound_at_prefix=3,parameter_position=1,payload_depth=0,reference=x,rule=0)
  structure('d','r',1,3,'rule-selection',target='f',visit=1,ready_arguments=pre,phase='RuleSelection',call_commit_ordinal=3,callee_activation=2,rejected=[],selection='matched',selected=dict(rule=0,body=place('f','L'),substitution=[rb],accesses=[]))
  shared=dict(choice=['truth',2],subject_prefix_before=3,subject_site=place('f','subj'),visit=1)
  structure('f','r0',2,3,'analysis-enter',**shared)
  ps=event('f','subj',2,'literal',4,dict(reference='c'),dict(literal='c',reference='c'))
  bb=dict(activation=2,analysis_site=place('f','r0'),analysis_visit=1,binder='f.r0.b0',bound_at_prefix=4,branch_position=0,reference=pr,subject_origin=ps,subject_reference='c')
  structure('f','r0',2,4,'analysis-select',**shared,subject_reference='c',subject_origin=ps,subject_header=dict(kind='case',choice='truth',count=2,alternative=1),selection=dict(kind='branch',binding=bb,body=place('f','br'),position=0),accesses=[dict(access='subject-header',phase='AnalysisSelection',reference='c'),dict(access='payload-reference',phase='AnalysisSelection',reference='c',obtained_reference=pr)])
  pb=event('f','br',2,'literal',5,dict(reference=pr),dict(literal=pr,reference=pr))
  structure('f','L',2,5,'let-extension',binder='f.L',bound_at_prefix=5,let_site=place('f','L'),reference=pr,initializer_paid_event=pb)
  event('f','out',2,'local',6,dict(reference=x),rb); k=6
 proj=dict(result=v,public_actions=[],later_readable_state={})
 if observer=='linked-exact':proj.update(selected_debit=[1,0],available=[20-k,0])
 rows.append(dict(**env,kind='public-projection',projection=proj,private_projection_accesses=[dict(access='natural-payload',observer=observer,phase='Projection',reference=x)]))
 return d,rows,payload,pr
def setat(d,path,v):
 for p in path[:-1]:d=d[p]
 d[path[-1]]=v
SMUT=[
 ('missing-top',lambda d:d.pop('selection')),
 ('extra-top',lambda d:d.update(extra=1)),
 ('duplicate-key',None),('signed-zero',None),('UTF16',None),('UTF32',None),('BOM',None),('escaped-string',None),('fraction',None),
 ('unknown-profile',lambda d:setat(d,['context','descriptors','profile'],'bad')),
 ('unknown-schedule',lambda d:setat(d,['context','schedule'],'bad')),
 ('schedule-extra',lambda d:setat(d,['context','schedule'],dict(selection=['d','r',2],after='hold',cause='test',extra=0))),
 ('schedule-edge',lambda d:setat(d,['context','schedule'],dict(selection=['d','r',2],after='else',cause='test'))),
 ('schedule-site',lambda d:setat(d,['context','schedule'],dict(selection=['d','unknown',1],after='hold',cause='test'))),
 ('schedule-zero',lambda d:setat(d,['context','schedule'],dict(selection=['d','r',0],after='hold',cause='test'))),
 ('schedule-cause',lambda d:setat(d,['context','schedule'],dict(selection=['d','r',2],after='hold',cause=1))),
 ('selection-length',lambda d:setat(d,['selection'],['d','r'])),
 ('selection-type',lambda d:setat(d,['selection'],['d','r','1'])),
 ('batch-numeric',lambda d:setat(d,['batch'],7)),
 ('build-null',lambda d:setat(d,['context','build'],None)),
 ('offered-string',lambda d:setat(d,['offered'],'h')),
 ('builtin-string',lambda d:setat(d,['builtin_pool'],'x')),
 ('parameter-string',lambda d:setat(d,['program','definitions','d','parameters'],'p')),
 ('pool-duplicate',lambda d:d['pool'].update(y=d['pool']['x'])),
 ('pool-dangling',lambda d:d['pool'].update(y=['tuple',['missing']])),
 ('pool-cycle',lambda d:d['pool'].update(y=['tuple',['y']])),
 ('site-disconnected',lambda d:d['program']['definitions']['d']['sites'].update(orphan=['literal','x'])),
 ('local-unresolved',lambda d:setat(d,['program','definitions','d','sites','r'],['local','d.q'])),
 ('parameter-dot',lambda d:setat(d,['program','definitions','d','parameters'],['p.q'])),
 ('site-reserved',lambda d:d['program']['definitions']['d'].update(root='entry',sites={'entry':['local','d.p']}) )
]
def start_case(i,j):
 d,r,_,_=base(i); name,fn=SMUT[j]
 if fn:fn(d)
 # Mirror envelopes/context exactly for those fields that still exist.
 for e in r:
  for key in ('batch','start'):
   if key in d:e[key]=d[key]
  if 'start_context' in e:
   e['start_context'].update(d['context'])
   for k in ('offered','selection'):
    if k in d:e['start_context'][k]=d[k]
 sb=wire(d)
 if name=='duplicate-key':sb=sb.replace(b'{',b'{"batch":"dup",',1)
 if name=='signed-zero':sb=sb.replace(b'"C":0',b'"C":-0')
 if name=='UTF16':sb=sb.decode().encode('utf-16')
 if name=='UTF32':sb=sb.decode().encode('utf-32')
 if name=='BOM':sb=b'\xef\xbb\xbf'+sb
 if name=='escaped-string':sb=sb.replace(b'"A"',b'"\\u0041"',1)
 if name=='fraction':sb=sb.replace(b'"C":0',b'"C":0.0')
 return name,sb,b''.join(map(wire,r)),'ordinary'
RMUT=['expired-branch-source','rule-argument-origin','branch-binding-prefix','rule-binding-position','let-initializer-origin','variable-rule-access','rule-body','branch-position','analysis-visit','analysis-subject-origin','callee-activation','outside-activation','outside-stage-ref','formed-name-read','pending-frame-delete','pending-child','call-prepayment-ref','entry-binding-ref','call-debit','literal-construction','hold-released','phase-order','projection-value','selected-debit','available','projection-access-repeat','let-deleted','analysis-duplicated','projection-truncated','extra-structure-member']
def rec_case(i,j):
 d,r,payload,pr=base(i,True,'linked-exact'); r=copy.deepcopy(r)
 out=r[9]; rule=r[3]; branch=r[6]; subject=r[5]; let=r[8]; call=r[2]; proj=r[10]
 # deepcopy preserves aliases; explicitly break or mirror only desired copies.
 def resultref(row,ref):
  row['fragments'][3]['reference']=ref;row['fragments'][4]['publication']['reference']=ref
 if j==0:
  out['source']=copy.deepcopy(branch['selection']['binding']); resultref(out,pr)
  proj['projection']['result']=payload;proj['private_projection_accesses'][0]['reference']=pr
 elif j==1:out['source']=copy.deepcopy(out['source']);out['source']['argument_paid_event']=copy.deepcopy(call['terminal']['commit'])
 elif j==2:branch['selection']['binding']['bound_at_prefix']=3
 elif j==3:rule['selected']['substitution'][0]['parameter_position']=2
 elif j==4:let['initializer_paid_event']=copy.deepcopy(subject['terminal']['commit'])
 elif j==5:rule['selected']['accesses']=[dict(access='pattern-header',header={'kind':'natural'},parameter_position=1,payload_depth=0,phase='RuleSelection',reference='x')]
 elif j==6:rule['selected']['body']=place('f','out')
 elif j==7:branch['selection']['position']=1
 elif j==8:
  r[4]['visit']=2;branch['visit']=2;branch['selection']['binding']['analysis_visit']=2
 elif j==9:branch['subject_origin']=copy.deepcopy(call['terminal']['commit']);branch['selection']['binding']['subject_origin']=copy.deepcopy(call['terminal']['commit'])
 elif j==10:rule['callee_activation']=1
 elif j==11:
  out['activation']=1;out['fragments'][4]['paid_event']['activation']=1;out['terminal']['commit']['activation']=1
 elif j==12:resultref(out,'c')
 elif j==13:resultref(out,['formed',1])
 elif j==14:r[1]['pending_arguments']=[]
 elif j==15:r[1]['pending_arguments'][0]['child']='r'
 elif j==16:call['fragments'][0]['prepayment'][0]['reference']='c';rule['ready_arguments'][0]['reference']='c'
 elif j==17:r[0]['fragments'][3]['bindings'][0]['reference']='c';r[0]['fragments'][4]['publication']['bindings'][0]['reference']='c'
 elif j==18:call['event_debit']=[0,0];call['attempted_debit']=[0,0];call['fragments'][4]['debit']=[0,0]
 elif j==19:subject['event_debit']=[1,1];subject['attempted_debit']=[1,1];subject['fragments'][4]['debit']=[1,1]
 elif j==20:out['holds_released']=[[1,0]]
 elif j==21:out['fragments'][1],out['fragments'][2]=out['fragments'][2],out['fragments'][1]
 elif j==22:proj['projection']['result']+=1
 elif j==23:proj['projection']['selected_debit']=[0,0]
 elif j==24:proj['projection']['available'][0]+=1
 elif j==25:proj['private_projection_accesses'].append(copy.deepcopy(proj['private_projection_accesses'][0]))
 elif j==26:del r[8]
 elif j==27:r.insert(7,copy.deepcopy(r[6]))
 elif j==28:r.pop()
 elif j==29:r[8]['not-a-member']=1
 return RMUT[j],wire(d),b''.join(map(wire,r)),'linked-exact'
def specs():
 for category,fn in [('start',start_case),('record',rec_case)]:
  for i in range(10):
   for j in range(30):
    name,s,r,o=fn(i,j)
    yield dict(category=category,i=i,j=j,mutation=name,expected='illegal-start' if category=='start' else 'wrong-record',start_sha256=sha(s),record_sha256=sha(r),observer=o),s,r,o
if __name__=='__main__':
 for p,s,r,o in specs():print(json.dumps(p,sort_keys=True))
