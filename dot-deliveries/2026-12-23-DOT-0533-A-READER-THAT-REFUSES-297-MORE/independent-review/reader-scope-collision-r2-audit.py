"""Synthetic, legal lexical collision; derive both records without checker utilities."""
import copy,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'delivery'))
import reader
def wire(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()+b'\n'
def place(d,o):return dict(definition=d,occurrence=o,site=d+'.'+o)
def pay(d,o,a,i):return dict(**place(d,o),activation=a,commit_ordinal=i,visit=1)
def run(wrong):
 x='x';z=['canonical','natural-zero'];case='c'
 d=dict(batch='i',start='collision',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',scope='serial-root',schedule='no-external-interruption'),pool={'x':1,'z':0,'c':['case','truth',2,1,'z']},admissions={'h':'x'},offered=['h'],builtin_pool=[],grant={'W':10,'C':0},declarations=[],program={'entry':'d','definitions':{
 'd':{'parameters':['p'],'sites':{'r':['call','f',['a']],'a':['local','d.p']},'root':'r'},
 'f':{'parameters':['p'],'rules':[{'patterns':[['var','b0']],'body':'L'}],'sites':{'L':['let','r0','out'],'r0':['case_of','subj','truth',[[1,'br']],'els'],'subj':['literal','c'],'br':['literal','z'],'els':['literal','x'],'out':['local','f.r0.b0']}}
 }},selection=['f','out',1])
 obs='ordinary'
 env=dict(batch=d['batch'],start=d['start'],observer=obs)
 ctx={**d['context'],'admitted_input':x,'canonical_zero':z,'choices':{'option':2,'order':3,'truth':2},'entry':'d','grant':d['grant'],'meaning_manifest':{'head_coverage':{'f':'all-variable-head'},'possible_effects':[]},'offered':d['offered'],'selection':d['selection']}
 rows=[]
 def event(d,o,a,op,i,stage,src,pending=None,prepay=None):
  p=pay(d,o,1 if a is None else a,i)
  q=dict(phase='Quote',requested=[1,0])
  if prepay is not None:q['prepayment']=prepay
  fs=[q,dict(phase='WorkCheck',affordable=True),dict(phase='FullHold',pair=[1,0],unreserved=[10-i,0]),dict(phase='Stage',**stage),dict(phase='Commit',debit=[1,0],paid_event=p,publication=stage)]
  rows.append(dict(**env,**place(d,o),activation=a,attempted_debit=[1,0],balances_before=[11-i,0],committed_pair=[i,0],committed_prefix_after=i,committed_prefix_before=i-1,debit_attempted=True,deficits=[0,0],event=op,event_debit=[1,0],fragments=fs,held_account=[],holds_consumed=[[1,0]],holds_reached=[[1,0]],holds_released=[],initial=[10,0],kind='private-event',latest_debit=[1,0],outstanding=[0,0],pending_arguments=pending or [],phase='Commit',request_prefix=[],requested=[1,0],settled=[10-i,0],source=src,start_context=ctx,terminal={'commit':p},trail_prefix=[],visit=1))
  return p
 def structure(d,o,a,i,transition,**extra):
  rows.append(dict(**env,**place(d,o),activation=a,available=[10-i,0],committed_prefix=i,kind='private-structure',start_context=ctx,transition=transition,**extra))
 eb=dict(binder='d.p',bound_by_commit=1,reference=x)
 event('d','entry',None,'entry',1,dict(activation=1,bindings=[eb],definition='d'),dict(binder='d.p',handle='h',reference=x))
 pa=event('d','a',1,'local',2,dict(reference=x),eb,pending=[dict(**place('d','r'),activation=1,child='a',completed=[],position=1,target='f')])
 pre=[dict(position=1,reference=x,paid_event=pa)]
 pc=event('d','r',1,'call',3,dict(activation=2,bindings=[dict(binder='f.p',bound_by_commit=3,reference=x)],definition='f'),dict(child_sites=['a'],formals=['f.p'],target='f'),prepay=pre)
 rb=dict(activation=2,argument_paid_event=pa,argument_reference=x,binder='f.r0.b0',bound_at_prefix=3,parameter_position=1,payload_depth=0,reference=x,rule=0)
 structure('d','r',1,3,'rule-selection',target='f',visit=1,ready_arguments=pre,phase='RuleSelection',call_commit_ordinal=3,callee_activation=2,rejected=[],selection='matched',selected=dict(rule=0,body=place('f','L'),substitution=[rb],accesses=[]))
 shared=dict(choice=['truth',2],subject_prefix_before=3,subject_site=place('f','subj'),visit=1)
 structure('f','r0',2,3,'analysis-enter',**shared)
 ps=event('f','subj',2,'literal',4,dict(reference=case),dict(literal='c',reference=case))
 bb=dict(activation=2,analysis_site=place('f','r0'),analysis_visit=1,binder='f.r0.b0',bound_at_prefix=4,branch_position=0,reference=z,subject_origin=ps,subject_reference=case)
 structure('f','r0',2,4,'analysis-select',**shared,subject_reference=case,subject_origin=ps,subject_header=dict(kind='case',choice='truth',count=2,alternative=1),selection=dict(kind='branch',binding=bb,body=place('f','br'),position=0),accesses=[dict(access='subject-header',phase='AnalysisSelection',reference=case),dict(access='payload-reference',phase='AnalysisSelection',reference=case,obtained_reference=z)])
 pb=event('f','br',2,'literal',5,dict(reference=z),dict(literal='z',reference=z))
 structure('f','L',2,5,'let-extension',binder='f.L',bound_at_prefix=5,let_site=place('f','L'),reference=z,initializer_paid_event=pb)
 ref=z if wrong else x
 event('f','out',2,'local',6,dict(reference=ref),bb if wrong else rb)
 rows.append(dict(**env,kind='public-projection',projection=dict(result=0 if wrong else 1,public_actions=[],later_readable_state={}),private_projection_accesses=[dict(access='natural-payload',observer=obs,phase='Projection',reference=ref)]))
 b=wire(d);record=b''.join(map(wire,rows))
 return dict(wrong=wrong,expected='NO' if wrong else 'YES',verdict=reader.read(b,record,obs),start_sha256=hashlib.sha256(b).hexdigest(),record_sha256=hashlib.sha256(record).hexdigest(),lines=len(rows))
for wrong in [False,True]:print(json.dumps(run(wrong),sort_keys=True))
