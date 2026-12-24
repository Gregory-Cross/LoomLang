"""Independent admission/coherent-envelope probes, synthetic records only."""
import copy,json,hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'delivery'))
import reader
def wire(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()+b'\n'
def sha(x):return hashlib.sha256(x).hexdigest()
def make():
 return dict(batch='i',start='i',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',scope='serial-root',schedule='no-external-interruption'),pool={'x':0},admissions={'h':'x'},offered=['h'],builtin_pool=[],grant={'W':10,'C':0},declarations=[],program={'entry':'d','definitions':{'d':{'parameters':['p'],'sites':{'r':['local','d.p']},'root':'r'}}},selection=['d','r',1])
def construct(d,obs):
 # independent direct two-commit formula for this one local-return program.
 val=d['pool']['x'];r=['canonical','natural-zero'] if val==0 else 'x'
 g=[d['grant']['W'],d['grant']['C']]
 ctx=copy.deepcopy(d['context'])
 ctx.update(admitted_input=r,choices={'option':2,'order':3,'truth':2},entry='d',grant=d['grant'],meaning_manifest={'head_coverage':{},'possible_effects':[]},offered=d['offered'],selection=d['selection'])
 if val==0:ctx['canonical_zero']=r
 envelope=dict(batch=d['batch'],start=d['start'],observer=obs)
 bind=dict(binder='d.p',bound_by_commit=1,reference=r)
 result=[]
 for i,occ,stage,src in [(1,'entry',dict(activation=1,definition='d',bindings=[bind]),dict(binder='d.p',handle='h',reference=r)),(2,'r',dict(reference=r),bind)]:
  p=dict(definition='d',occurrence=occ,site='d.'+occ,visit=1,activation=1,commit_ordinal=i)
  before=[g[0]-i+1,g[1]];after=[g[0]-i,g[1]]
  fs=[dict(phase='Quote',requested=[1,0]),dict(phase='WorkCheck',affordable=True),dict(phase='FullHold',pair=[1,0],unreserved=after),dict(phase='Stage',**stage),dict(phase='Commit',debit=[1,0],paid_event=p,publication=stage)]
  result.append(dict(**envelope,activation=None if i==1 else 1,attempted_debit=[1,0],balances_before=before,committed_pair=[i,0],committed_prefix_after=i,committed_prefix_before=i-1,debit_attempted=True,deficits=[0,0],definition='d',event='entry' if i==1 else 'local',event_debit=[1,0],fragments=fs,held_account=[],holds_consumed=[[1,0]],holds_reached=[[1,0]],holds_released=[],initial=g,kind='private-event',latest_debit=[1,0],occurrence=occ,outstanding=[0,0],pending_arguments=[],phase='Commit',request_prefix=[],requested=[1,0],settled=after,site='d.'+occ,source=src,start_context=ctx,terminal={'commit':p},trail_prefix=[],visit=1))
 proj=dict(result=val,public_actions=[],later_readable_state={})
 if obs=='linked-exact':proj.update(selected_debit=[1,0],available=[g[0]-2,g[1]])
 result.append(dict(**envelope,kind='public-projection',projection=proj,private_projection_accesses=[dict(access='natural-payload',observer=obs,phase='Projection',reference=r)]))
 return result
def put(d,path,value):
 o=d
 for k in path[:-1]:o=o[k]
 o[path[-1]]=value
def probe(name,path=None,value=None,byte=None,obs='ordinary',wrong_result=False,expected='NO'):
 d=make()
 if path:put(d,path,value)
 b=wire(d)
 if byte:b=byte(b)
 rec=construct(d,obs)
 if wrong_result:rec[-1]['projection']['result']=1
 rec=b''.join(map(wire,rec))
 verdict=reader.read(b,rec,obs)
 return dict(name=name,expected=expected,verdict=verdict,start_sha256=sha(b),record_sha256=sha(rec),start_bytes=len(b),record_bytes=len(rec),start_patch={'path':path,'value':value} if path else None,observer=obs)
cases=[
 ('healthy',None,None,None,'ordinary',False,'YES'),
 ('healthy-linked',None,None,None,'linked-exact',False,'YES'),
 ('wrong-result',None,None,None,'ordinary',True,'NO'),
 ('scope-control',['context','scope'],'elsewhere'),
 ('arbitrary-schedule-string',['context','schedule'],'never-interrupt'),
 ('schedule-extra-member',['context','schedule'],dict(selection=['d','r',2],after='commit',cause='c',extra=1)),
 ('schedule-unknown-site',['context','schedule'],dict(selection=['d','missing',1],after='commit',cause='c')),
 ('schedule-zero-visit',['context','schedule'],dict(selection=['d','r',0],after='commit',cause='c')),
 ('schedule-unknown-after',['context','schedule'],dict(selection=['d','r',1],after='other',cause='c')),
 ('schedule-number-cause',['context','schedule'],dict(selection=['d','r',2],after='commit',cause=42)),
 ('schedule-list',['context','schedule'],[]),
 ('schedule-null',['context','schedule'],None),
 ('selection-null',['selection'],None),
 ('selection-empty-array',['selection'],[]),
 ('selection-number-occurrence',['selection'],['d',1,1]),
 ('selection-string-visit',['selection'],['d','r','1']),
 ('selection-extra-member',['selection'],['d','r',1,2]),
 ('batch-number',['batch'],1),
 ('start-number',['start'],1),
 ('context-build-number',['context','build'],1),
 ('context-admission-null',['context','admission'],None),
 ('context-program-list',['context','program'],[]),
 ('parameter-container-string',['program','definitions','d','parameters'],'p'),
 ('offered-container-string',['offered'],'h'),
 ('builtin-pool-container-string',['builtin_pool'],'x'),
 ('profile-unknown',['context','descriptors','profile'],'unrecognized-profile'),
 ('negative-zero-pool',None,None,lambda b:b.replace(b'"x":0',b'"x":-0')),
 ('UTF16-start',None,None,lambda b:b.decode().encode('utf-16')),
 ('UTF32-start',None,None,lambda b:b.decode().encode('utf-32')),
]
if __name__=='__main__':
 for c in cases:
  print(json.dumps(probe(*c),sort_keys=True),flush=True)
