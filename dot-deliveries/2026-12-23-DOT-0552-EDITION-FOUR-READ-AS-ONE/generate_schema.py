"""Transcribe E4 MEMBERS tables mechanically; source-keyed semantic overlay, never read records."""
import re,json,pathlib,copy,hashlib,sys
P=pathlib.Path
def ref(n):return ['ref',n]
def const(x):return ['const',x]
def enum(*x):return ['enum',list(x)]
def arr(x):return ['array',x]
def union(*a):return ['or',*a]
def tup(*a):return ['tuple',*a]
def row(k,f,w='',v='',n=0):return [k,f,w,v,n]
def obj(rows,rules=()):return ['object',sorted(rows,key=lambda r:r[0].encode()),list(rules)]
def fields(**kw):return obj([row(k,v) for k,v in kw.items()])
def get(o,k):return next(r for r in o[1] if r[0]==k)
def setf(o,k,f):get(o,k)[1]=f
def opt(o,k,w):get(o,k)[2]=w
def req(o,k):get(o,k)[2]=''
def remove(o,k):o[1]=[r for r in o[1] if r[0]!=k]
def add(o,*rs):o[1]=sorted(o[1]+list(rs),key=lambda r:r[0].encode())
def eq(p,v):return ['eq',p,v]
def inside(p,v):return ['in',p,v]
def neg(p):return ['not',p]
def both(*p):return ['and',*p]
def cond(o,test,require,forbid,otherwise=True):
 f=[k for k in forbid if k not in require];o[2].append(['if',test,[require,f],[f,require] if otherwise else [[],[]]])
def one(o,*k):o[2].append(['one',list(k)])
def where(pred,v):return ['where',pred,v]
def form(f):
 if f.startswith('list of '):
  z=f[8:]
  if ', ' in z:return arr(union(*[form(x) for x in z.split(', ')]))
  return arr(form(z))
 if ' or ' in f:return union(*[form(x) for x in f.split(' or ')])
 m=re.fullmatch(r'\[[^]]+\]\(#t-([^)]*)\)',f)
 if m:return ref(m[1])
 if f.startswith('`'):return const(json.loads(f.strip('`')))
 if f in ('number','text','truth','map','list'):return f
 if f in ('reference','requested','deficits','pair'):return ref(f)
 raise ValueError(f)
def read_tables(path):
 out={};anchor=None;heading='';rows=None
 for n,l in enumerate(path.read_text().splitlines(),1):
  if l.startswith('<a id="t-'):anchor=l.split('"')[1][2:];rows=None
  if l.startswith('**') and l.endswith('**'):heading=l[2:-2]
  if l.startswith('| Member | When | Form | Value |'):
   rows=[];out.setdefault(anchor,[]).append((heading,rows));continue
  if rows is not None and l.startswith('| `'):
   k,w,f,v=[x.strip() for x in re.split(r'(?<!\\)\|',l)[1:-1]]
   spec=form(f)
   # Exact literals, simple exhaustive alternatives and bare numeric constants.
   if v.startswith('`') and (m:=re.fullmatch(r'`([^`]+)`(?:, `([^`]+)`)*(?:,? or `([^`]+)`)?',v)) and f=='text':spec=enum(*re.findall(r'`([^`]+)`',v))
   if f=='number' and v.isdecimal():spec=const(int(v))
   if f=='number' and v.startswith('from 1'):spec='positive'
   rows.append(row(k.strip('`'),spec,w,v,n))
  elif not l.startswith('|'):rows=None
 return out
def build(path,e3):
 t=read_tables(path);d={k:[obj(rows) for _,rows in v] for k,v in t.items()}
 def group(k,i):return d[k][i]
 def single(k):return group(k,0)
 def rule_map(k,f,val):setf(single(k),f,val)
 ops='add sub compare mul divmod shl shr and or xor'.split()
 events='entry literal local call tuple case length get'.split()+ops
 d['pair']=[tup('number','number')];d['requested']=[tup(union('number','null'),union('number','null'))];d['deficits']=d['requested']
 d['reference']=[union('text',tup(const('formed'),'positive'),const(['canonical','natural-zero']),const(['builtin','empty-tuple']),const(['builtin','none']))]
 d['supplier']=[union(ref('paid_event'),ref('origin'))]
 d['branch_binding']=[copy.deepcopy(group('source',4))];d['rule_binding']=[copy.deepcopy(group('source',5))]
 one(group('source',3),'initializer_origin','initializer_paid_event')
 one(single('operand'),'origin','paid_event')
 # Ready arguments have paid_event always; completed arguments instead use one alternative.
 completed=copy.deepcopy(single('argument'));one(completed,'origin','paid_event');d['completed_argument']=[completed]
 req(single('argument'),'paid_event');setf(single('pending-argument'),'completed',arr(ref('completed_argument')))
 for i,ev in enumerate([['entry'],['literal'],['local'],['local'],['local'],['local'],['call'],['case'],['tuple','length','get']+ops]):
  d['source'][i]=where(inside(['@','event'],ev),group('source',i))
 # Common record context types, copied map names constrained where the page fixes contents.
 ctx=single('start_context');setf(ctx,'choices',['mapof','number']);setf(ctx,'grant',fields(C='number',W='number'));setf(ctx,'descriptors',fields(canonical=const('K0'),hash=const('H0'),profile=const('a4-pair')))
 setf(ctx,'selection',tup('text','text','number'));setf(ctx,'offered',tup('text'));setf(ctx,'export',const('b'));setf(ctx,'scope',const('serial-root'))
 setf(ctx,'schedule',union(const('no-external-interruption'),fields(selection=tup('text','text','positive'),after=enum('before-quote','hold','commit'),cause='text')))
 rule_map('meaning_manifest','head_coverage',['mapof',enum('all-variable-head','coverage-unestablished')]);rule_map('meaning_manifest','possible_effects',union(const([]),const(['unmatched-call'])))
 # Exact quote/Stage row families are discriminated by event. Nested price/route remains a separate shape constraint.
 quote_events=[['entry','literal','local'],['call'],['tuple','case'],['length','get'],['add'],['sub'],['add'],['sub'],['compare'],ops[3:]]
 for i,ev in enumerate(quote_events):d['fragment-quote'][i]=where(inside(['@','event'],ev),group('fragment-quote',i))
 stage_events=[['entry','call'],['literal','local'],['tuple','case'],['length'],['length','get'],[z for z in ops if z not in ('compare','divmod')],['compare'],ops,['divmod'],['divmod']]
 for i,ev in enumerate(stage_events):
  o=group('stage',i)
  if i==5:setf(o,'binary_digits',['regex','[01]+'])
  if i==4:setf(o,'route',enum('in-range','out-of-range','wrong-kind'))
  d['stage'][i]=where(inside(['@','event'],ev),o)
 d['stage-phase']=[copy.deepcopy(o) for o in d['stage']]
 for z in d['stage-phase']:add(z[2],row('phase',const('Stage')))
 d['fragment']=[union(ref('fragment-quote'),ref('fragment-check'),ref('fragment-size'),ref('fragment-commit'),ref('stage-phase'))]
 ev=single('private-event');setf(ev,'event',enum(*events));setf(ev,'observer',enum('ordinary','linked-exact'));setf(ev,'phase',enum('Commit','HostStop','WorkCheck','PairCheck','ConstructionCheck'));setf(ev,'fragments',arr(ref('fragment')))
 before=both(eq(['phase'],'HostStop'),eq(['fragments'],[]))
 cond(ev,before,['pending_loops','pending_primitives'],[],False);cond(ev,neg(before),[],['pending_loops'],False)
 cond(ev,both(inside(['event'],ops),neg(before)),['primitive'],['primitive'])
 setf(ev,'pending_construction',['nonempty',ref('pending-construction')]);setf(ev,'outstanding',const([0,0]))
 cond(ev,eq(['event'],'entry'),[],[],False)
 terminal=single('terminal');cond(terminal,eq(['@','phase'],'Commit'),['commit'],['commit']);cond(terminal,neg(eq(['@','phase'],'Commit')),['stop'],[],False)
 stop=group('stop',0);setf(stop,'axis',enum('work','construction'));setf(stop,'phase',enum('WorkCheck','PairCheck','ConstructionCheck'))
 stop=group('stop',1);setf(stop,'after',enum('before-quote','hold','commit'));setf(stop,'scheduled_stage',enum('after_commit','after_full_hold'));cond(stop,inside(['after'],['hold','commit']),['scheduled_stage'],['scheduled_stage'])
 for edge,stage in [('hold','after_full_hold'),('commit','after_commit')]:stop[2].append(['assert',['or',neg(eq(['after'],edge)),eq(['scheduled_stage'],stage)]])
 primitive=single('primitive');setf(primitive,'route',enum('unreached','wrong-kind','natural-add','natural-sub','natural-compare',*[op+'.natural' for op in ops[3:] if op!='divmod'],*[op+'.wrong-kind' for op in ops[3:]],'shl.zero','divmod.zero','divmod.short','divmod.funded'))
 header=single('operand_header');setf(header,'kind',enum('natural','tuple','case'));cond(header,eq(['kind'],'natural'),['width'],['width']);cond(header,both(eq(['@','event'],'length'),eq(['kind'],'tuple')),['arity'],['arity'])
 price=single('e4_price');setf(price,'route',enum(*[o+'.natural' for o in ops[3:] if o!='divmod'],'shl.zero','divmod.zero','divmod.short','divmod.funded'))
 cond(price,inside(['route'],['divmod.zero','divmod.short','divmod.funded']),['divisor_classification'],['divisor_classification'])
 cond(price,inside(['route'],['divmod.short','divmod.funded']),['K'],['K'])
 # shl.zero is paired; final MEMBERS Quote fixes known construction.
 zero=eq(['e4_price','route'],'shl.zero')
 group('fragment-quote',9)[2][2].append(['field_if',zero,'requested',tup('number',const(1)),ref('requested')])
 price[2].append(['assert',['or',neg(eq(['route'],'shl.zero')),both(eq(['@','event'],'shl'),eq(['a'],1))]])

 cond(price,eq(['@','requested'],[None,None]),[],['R','T','gamma','p'])
 # conditional certified row complement; when not certified all are present.
 cond(price,neg(eq(['@','requested'],[None,None])),['R','T','gamma','p'],[],False)
 cond(group('fragment-check',2),eq(['@','requested'],[None,None]),['work_certificate'],['work_certificate'])
 setf(single('width_evidence'),'classification',enum('sufficient','short','undetermined'))
 expressions={'add':'bits(left+right)','sub':'bits(max(left-right,0))','mul':'bits(left*right)','divmod':'3+bits(quotient)+bits(remainder)','shl':'bits(left<<right)','shr':'bits(left>>right)','and':'bits(left&right)','or':'bits(left|right)','xor':'bits(left^right)'}
 setf(single('symbolic_deficit'),'expression',enum(*['max(0,'+v+'-C)' for v in expressions.values()]))
 setf(single('symbolic_deficit'),'profile',const('a4-pair'));setf(single('symbolic_work'),'profile',const('a4-pair'))
 setf(single('natural_stage'),'binary_digits',['regex','[01]+']);setf(single('natural_stage'),'role',enum('quotient','remainder'))
 mm=single('mismatch');setf(mm,'reason',enum('non-case','different-tag','non-empty-payload'));cond(mm,eq(['reason'],'different-tag'),['expected','observed'],['expected','observed']);setf(mm,'expected',tup('text','number','number'));setf(mm,'observed',tup('text','number','number'))
 ma=single('match_access');setf(ma,'access',enum('pattern-header','pattern-payload-reference','empty-payload-header'));cond(ma,eq(['access'],'pattern-payload-reference'),['obtained_reference'],['obtained_reference']);cond(ma,neg(eq(['access'],'pattern-payload-reference')),['header'],['header'])
 # common structure fields are prose, not rows.
 common=[row(k,v,'','common to all, MEMBERS 1023',1023) for k,v in dict(activation='number',available=ref('pair'),batch='text',committed_prefix='number',definition='text',kind=const('private-structure'),observer=enum('ordinary','linked-exact'),occurrence='text',site='text',start='text',start_context=ref('start_context'),transition='text').items()]
 for i,tag in enumerate(['analysis-enter','analysis-select','analysis-subject-cut','let-extension','rule-selection']):
  o=group('private-structure',i);add(o,*copy.deepcopy(common));setf(o,'transition',const(tag))
  if i<3:setf(o,'choice',tup('text','number'))
  if i==3:one(o,'initializer_origin','initializer_paid_event')
  if i==4:
   setf(o,'selection',enum('matched','unmatched','unreached'));setf(o,'phase',enum('RuleSelection','WorkCheck'));cond(o,neg(eq(['selection'],'unreached')),['call_commit_ordinal','callee_activation','rejected'],['call_commit_ordinal','callee_activation','rejected']);cond(o,eq(['selection'],'matched'),['selected'],['selected']);cond(o,eq(['selection'],'unmatched'),['failure'],['failure']);o[2].append(['assert',['or',both(eq(['selection'],'unreached'),eq(['phase'],'WorkCheck')),both(neg(eq(['selection'],'unreached')),eq(['phase'],'RuleSelection'))]])
 proj=single('projection');one(proj,'result','stop','failure');cond(proj,eq(['@','observer'],'linked-exact'),['available','selected_debit'],['available','selected_debit'])
 for a in ['public-projection','pre-entry']:setf(single(a),'observer',enum('ordinary','linked-exact'))
 stop_proj=['root_has',['@','projection','stop']];setf(single('public-projection'),'private_projection_accesses',union(where(stop_proj,const([])),where(neg(stop_proj),arr(ref('projection_access')))))
 setf(group('public_stop',0),'axis',enum('work','construction'))
 pa=single('projection_access');setf(pa,'access',enum('natural-payload','construction-header','construction-slot'));cond(pa,eq(['access'],'construction-slot'),['position','obtained_reference'],['position','obtained_reference']);cond(pa,['root_has',['@','projection','failure']],['failure_argument'],['failure_argument'])
 # E3-d report conditional extras and locus shapes, source table (hand type mapping not oracle).
 report=single('report');base=copy.deepcopy(report)
 kinds={'export':{'export':'text'},'selection':{'selection':tup('text','text','number')},'handle':{'admission_map':'text','offered':arr('text')},'declaration':{'declaration_position':'number'},'input':{'handle':'text','reference':ref('reference')},'literal':{'definition':'text','occurrence':'text','reference':ref('reference'),'site':'text'},'builtin':{'reference':ref('reference')},'constructor':{'definition':'text','occurrence':'text'},'occurrence':{'definition':'text','occurrence':'text'},'definition':{'definition':'text'},'rule-head':{'definition':'text','rule':'number'},'pattern':{'definition':'text','rule':'number','parameter_position':'positive','payload_depth':'number'}}
 groups=[('configuration','missing-required-grant','export',''),('configuration','visit-zero unknown-occurrence','selection',''),('admission','structural-selection','selection',''),('admission','unadmitted-handle','handle',''),('admission','built-in-choice-redeclared duplicate-choice-declaration','declaration','choice'),('admission','choice-descriptor-outside-program root-case-number-out-of-range','input literal builtin','alternative catalogue_reference choice count path'),('admission','undeclared-choice','constructor','choice alternative'),('admission','case-number-out-of-range','constructor','choice alternative count'),('admission','undeclared-analysis-choice','occurrence','choice'),('admission','duplicate-branch-number branch-number-out-of-range','occurrence','choice position alternative count?'),('admission','incomplete-case-coverage','occurrence',''),('admission','empty-rule-definition','definition',''),('admission','rule-head-arity','rule-head','expected observed'),('admission','duplicate-pattern-variable','pattern','variable'),('admission','undeclared-pattern-choice','pattern','choice'),('admission','pattern-alternative-out-of-range','pattern','choice alternative count'),('profile','missing-operation-row','occurrence definition','operation profile')]
 types=dict(alternative='number',catalogue_reference=ref('reference'),choice='text',count='number',path=arr('text'),position='number',expected='number',observed='number',variable='text',operation=enum('analysis','rule-selection'),profile=enum('a3a-pair','a3b-pair','a4-pair'))
 d['report']=[]
 for cat,causes,loci,extras in groups:
  o=copy.deepcopy(base);setf(o,'category',const(cat));setf(o,'cause',enum(*causes.split()));setf(o,'detail',enum(*causes.split()));setf(o,'subject',fields(kind=const('program'),program='text'));setf(o,'locus',union(*[fields(kind=const('rule-head' if k=='pattern' else k),**kinds[k]) for k in loci.split()]))
  for k in extras.split():add(o,row(k.rstrip('?'),types[k.rstrip('?')],'resolved choice' if k.endswith('?') else '','E3-d ground extras',100))
  d['report'].append(o)
 # Finite cardinalities and local discriminators written in the tables.
 for k in ('stage','stage-phase'):
  vv=d[k]
  # plain entry binds one parameter; ordinary call has positive arity
  o=vv[0][2];setf(o,'bindings',union(where(eq(['@','event'],'entry'),tup(ref('binding'))),where(eq(['@','event'],'call'),['nonempty',ref('binding')])))
  o=vv[2][2];setf(o,'header',union(where(eq(['@','event'],'tuple'),ref('tuple_header')),where(eq(['@','event'],'case'),ref('case_header'))));setf(o,'slots',union(where(eq(['@','event'],'case'),tup(ref('reference'))),where(eq(['@','event'],'tuple'),arr(ref('reference')))))
  o=vv[3][2];setf(o,'accesses',const([]));o[2].append(['field_if',eq(['route'],'tuple'),'result_source',fields(kind=const('arity'),reference=ref('reference')),ref('result_source')])
  o=vv[4][2];o[2].append(['field_if',eq(['route'],'in-range'),'accesses',tup(ref('slot_access')),const([])]);o[2].append(['field_if',eq(['route'],'in-range'),'result_source',fields(kind=const('field-slot'),reference=ref('reference')),fields(kind=const('admitted-none'),reference=ref('reference'))])
  o=vv[6][2];setf(o,'slots',tup(ref('reference')));setf(o,'header',fields(kind=const('case'),choice=const('order'),count=const(3),alternative=enum(0,1,2)))
  for j in (8,9):
   o=vv[j][2];setf(o,'slots',tup(ref('reference'),ref('reference')));setf(o,'header',fields(kind=const('tuple'),arity=const(2)))
  setf(vv[8][2],'slot_origins',tup(fields(reference=ref('reference'),source=const('descriptor-canonical-zero')),fields(reference=ref('reference'),source=const('obtained-dividend'))))
  setf(vv[9][2],'natural_stages',tup(where(eq(['role'],'quotient'),ref('natural_stage')),where(eq(['role'],'remainder'),ref('natural_stage'))))
  setf(vv[5][2],'binary_digits',['regex','(?:0|1[01]*)'])
  for field,value in [('binary_digits','0'),('natural',0),('width',1),('digit_ranges',[])]:vv[5][2][2].append(['assert',['or',neg(eq(['@','primitive','route'],'shl.zero')),eq([field],value)]])
 d['tuple_header']=[copy.deepcopy(group('header',0))];d['case_header']=[copy.deepcopy(group('header',1))]
 setf(d['source'][7][2],'operands',tup(ref('operand')))
 o=d['source'][8][2];setf(o,'operands',union(where(eq(['@','event'],'tuple'),arr(ref('operand'))),where(eq(['@','event'],'length'),tup(ref('operand'))),where(inside(['@','event'],['get']+ops),tup(ref('operand'),ref('operand')))))
 for i in (3,4,5,6,7,8,9):
  o=d['fragment-quote'][i][2];setf(o,'operand_headers',union(where(eq(['@','event'],'length'),tup(ref('operand_header'))),where(neg(eq(['@','event'],'length')),tup(ref('operand_header'),ref('operand_header')))))
 setf(single('wrong_price'),'contributions',tup('number','number'))
 setf(single('symbolic_deficit'),'operands',tup(ref('reference'),ref('reference')));setf(single('symbolic_work'),'operands',tup(ref('reference'),ref('reference')))
 setf(group('order_witness',0),'widths',tup('number','number'));setf(group('order_witness',1),'digit_ranges',tup(ref('digit_range'),ref('digit_range')))
 setf(single('digit_range'),'position',enum(1,2));setf(single('digit_range'),'sweep',enum('column','compare','dividend','divisor','remainder-emission','amount','copy'))
 setf(single('result_source'),'kind',enum('arity','field-slot','admitted-none','constructed-sum','constructed-difference','order-case','constructed-product','formed-tuple','constructed-shift','constructed-bits'))
 setf(single('natural_stage'),'binary_digits',['regex','(?:0|1[01]*)'])
 # Explicit list order for two-form analysis reads; root selection locally identifies the shape.
 d['analysis_header_access']=[copy.deepcopy(group('analysis_access',0))];d['analysis_payload_access']=[copy.deepcopy(group('analysis_access',1))]
 setf(group('private-structure',1),'accesses',union(where(eq(['@','selection','kind'],'branch'),tup(ref('analysis_header_access'),ref('analysis_payload_access'))),where(neg(eq(['@','selection','kind'],'branch')),tup(ref('analysis_header_access')))))
 pp=single('public-projection');pa=ref('projection_access')
 st=['root_has',['@','projection','stop']];nr=['type',['@','projection','result'],'number'];tr=['type',['@','projection','result'],'text'];fa=['root_has',['@','projection','failure']]
 setf(pp,'private_projection_accesses',union(where(st,const([])),where(nr,tup(where(eq(['access'],'natural-payload'),pa))),where(tr,['head',where(eq(['access'],'construction-header'),pa),pa]),where(fa,['nonempty',pa])))
 setf(single('projection_access'),'observer',enum('ordinary','linked-exact'))
 # All shape nodes preserve source row provenance and original conditional prose.
 return {'format':'loom-shape-proposal-1','edition':'E4','page_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'line':union(*[ref(k) for k in ('private-event','private-structure','public-projection','pre-entry')]),'defs':{k:union(*v) if len(v)>1 else v[0] for k,v in d.items()}}
def edition3(e4,page):
 # Explicit deltas of E3-a/e/h vs E4. Reuse only common row families; no corpus inference.
 q=copy.deepcopy(e4);q['edition']='E3';q['page_sha256']=hashlib.sha256(page.read_bytes()).hexdigest();d=q['defs']
 def variants(k):return d[k][1:] if d[k][0]=='or' else [d[k]]
 def replace_variants(k,v):d[k]=union(*v) if len(v)>1 else v[0]
 ev=d['private-event'];setf(ev,'event',enum(*'entry literal local call tuple case length get add sub compare'.split()))
 ctx=d['start_context'];setf(ctx,'descriptors',fields(canonical=const('K0'),hash=const('H0'),profile=enum('a3a-pair','a3b-pair')));opt(ctx,'meaning_manifest','a3b-pair only (E3-e)');cond(ctx,eq(['descriptors','profile'],'a3b-pair'),['meaning_manifest'],['meaning_manifest'])
 replace_variants('fragment-quote',variants('fragment-quote')[:9])
 # E3-h digit reads: natural size pass, same-width comparison with sweep.
 d['digit_read']=fields(digit=enum(0,1),index='number',position=enum(1,2),reference=ref('reference'))
 d['compare_digit_read']=copy.deepcopy(d['digit_read']);add(d['compare_digit_read'],row('sweep',const('compare'),'','E3-h digit read',187))
 d['stage_access']=fields(access=const('natural-payload'),phase=const('Stage'),position=enum(1,2),reference=ref('reference'))
 z=d['fragment-size'];remove(z,'widths');remove(z,'digit_ranges');add(z,row('digit_reads',arr(ref('digit_read')),'','E3-h SizePass',254))
 for k in ('stage','stage-phase'):
  vv=variants(k)[:8];o=vv[5][2];remove(o,'digit_ranges');add(o,row('accesses',tup(ref('stage_access'),ref('stage_access')),'','E3-h natural Add/Sub Stage',280));vv[5][1]=inside(['@','event'],['add','sub']);replace_variants(k,vv)
 for i,o in enumerate(variants('order_witness')):
  remove(o,'digit_ranges');add(o,row('digit_reads',const([]) if i==0 else arr(ref('compare_digit_read')),'','E3-h order_witness',289))
 for k in ('width_evidence',):
  o=d[k];setf(o,'minimum','number')
 replace_variants('numbers',variants('numbers')[:2])
 for o in variants('numbers'):
  for k in ('lower','upper'):
   if k in [r[0] for r in o[1]]:setf(o,k,'number')
 setf(d['symbolic_deficit'],'profile',enum('a3a-pair','a3b-pair'));setf(d['symbolic_deficit'],'price_row',enum('add','sub'));setf(d['symbolic_deficit'],'expression',enum('max(0,bits(left+right)-C)','max(0,bits(max(left-right,0))-C)'))
 for o in variants('fragment-check'):
  if 'work_certificate' in [r[0] for r in o[1]]:remove(o,'work_certificate');o[2]=[c for c in o[2] if 'work_certificate' not in str(c)]
 setf(d['primitive'],'route',enum('unreached','wrong-kind','natural-add','natural-sub','natural-compare'))
 # Remove entirely unreferenced E4-only defs and update their references in the reachable graph.
 def refs(x):
  if isinstance(x,list):
   if len(x)==2 and x[0]=='ref':yield x[1]
   else:
    for z in x:yield from refs(z)
  elif isinstance(x,dict):
   for z in x.values():yield from refs(z)
 keep=set();pending=list(refs(q['line']))
 while pending:
  k=pending.pop()
  if k not in keep:keep.add(k);pending.extend(refs(d[k]))
 q['defs']={k:v for k,v in d.items() if k in keep}
 return q
if __name__=='__main__':
 path=P(sys.argv[1]);e3=P(sys.argv[2]);q=build(path,e3);P(sys.argv[3]).write_text(json.dumps(q,ensure_ascii=False,separators=(',',':'))+'\n')
 if len(sys.argv)>4:P(sys.argv[4]).write_text(json.dumps(edition3(q,e3),ensure_ascii=False,separators=(',',':'))+'\n')
