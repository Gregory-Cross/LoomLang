"""Table-only shape checker; no source, runtime, capture, or calibration imports.
Returns specific path/member failures; absence of a table row is OPEN, not pass.
"""
import json,pathlib
D=pathlib.Path(__file__).parent/'table'
R=json.loads((D/'CORE-RULES.json').read_text())
T={};Common={}
for f in sorted(D.glob('shapes-*.json')):
 a=json.loads(f.read_text());r=a['root'];T[r]=a['shapes']
 for k,v in a['shapes'].items():Common.setdefault(k,[]).append(v)
def tp(x):return 'null' if x is None else 'bool' if type(x)is bool else 'natural' if type(x)is int and x>=0 else 'number' if type(x)is int else 'string' if type(x)is str else 'array' if type(x)is list else 'object' if type(x)is dict else 'other'
def dis(x,p):
 if p=='$':return 'kind='+str(x.get('kind'))+(':'+x.get('event','') if x.get('kind')=='private-event' else ':'+x.get('transition','') if x.get('kind')=='private-structure' else '')
 for k in ('phase','access','kind','route'):
  if type(x.get(k))is str:return k+'='+x[k]
 return ''
def check(x):
 errs=[];opened=[]
 def e(p,reason,msg):errs.append([p,reason,msg])
 def o(p,msg):opened.append([p,'uncovered-table-row',msg])
 def keys(v,p,req,opt=()):
  if type(v)is not dict:e(p,'type','object');return
  for k in sorted(set(v)-set(req)-set(opt)):e(p+'/'+k,'unknown-member','')
  for k in sorted(set(req)-set(v)):e(p+'/'+k,'missing-member','')
 if type(x)is not dict:return {'errors':[['$','type','object']],'open':[]}
 root=dis(x,'$');kind=x.get('kind')
 if kind not in ('private-event','private-structure','public-projection','pre-entry'):return {'errors':[['$/kind','fixed-word',str(kind)]],'open':[]}
 if x.get('observer') not in ('ordinary','linked-exact'):e('$/observer','fixed-word',x.get('observer'))
 if kind=='private-event':
  ev=x.get('event');p=x.get('phase');allowed=R['event_base'];opt=['pending_construction','pending_primitives','pending_loops','primitive']
  keys(x,'$',allowed,opt)
  if ev not in R['event_kinds']:e('$/event','fixed-word',ev)
  if p not in ('Commit','HostStop','WorkCheck','PairCheck','ConstructionCheck'):e('$/phase','fixed-word',p)
  t=x.get('terminal') or {};stop=t.get('stop') or {};before=stop.get('after')=='before-quote'
  if before:
   for k in ('pending_primitives','pending_loops'):
    if k not in x:e('$/'+k,'missing-member','before-quote')
   if x.get('pending_loops')!=[]:e('$/pending_loops','expected-empty','')
   if x.get('requested') is not None:e('$/requested','expected-null','before-quote')
   if x.get('fragments')!=[]:e('$/fragments','expected-empty','before-quote')
  elif 'pending_loops'in x:e('$/pending_loops','unexpected-member','E3 no loops')
  if 'pending_construction'in x and not x['pending_construction']:e('$/pending_construction','expected-nonempty','')
  if 'pending_primitives'in x and not before and not x['pending_primitives']:e('$/pending_primitives','expected-nonempty','')
  needprimitive=ev in ('add','sub','compare') and not before
  if ('primitive'in x)!=needprimitive:e('$/primitive','missing-member' if needprimitive else 'unexpected-member','after quote arithmetic/compare')
  if p=='Commit':
   if 'commit'not in t:e('$/terminal/commit','missing-member','')
   if x.get('debit_attempted') is not True:e('$/debit_attempted','expected-true','')
  else:
   if 'stop'not in t:e('$/terminal/stop','missing-member','')
   if 'commit'in t:e('$/terminal/commit','unexpected-member','')
  # Source-defined phase grammar (E3-b/e): not an arithmetic or identity oracle.
  f=x.get('fragments')
  if type(f)is list and all(type(y)is dict for y in f):
   phases=tuple(y.get('phase') for y in f)
   allowedseq={()}
   for q in ('WorkCheck','PairCheck'):
    a=('Quote',q);allowedseq.add(a)
    allowedseq.add(a+('FullHold','Stage','Commit'))
    allowedseq.add(a+('FullHold','HostStop','Release'))
    allowedseq.add(a+('FullHold','PositionCheck','Stage','Commit'))
   a=('Quote','WorkCheck','WorkHold','SizePass')
   allowedseq.update([a+('ConstructionCheck','Release'),a+('FullHold','Stage','Commit'),a+('FullHold','HostStop','Release')])
   if phases not in allowedseq:e('$/fragments','phase-order',list(phases))
   if p=='Commit' and (not phases or phases[-1]!='Commit'):e('$/fragments','missing-Commit-fragment','')
   if before and phases:e('$/fragments','unexpected-fragments','')
  else:e('$/fragments','type','array of phase objects')
  if ev=='entry' and x.get('activation') is not None:e('$/activation','expected-null','entry')
  if ev!='entry' and tp(x.get('activation'))!='natural':e('$/activation','type','natural')
  for k in ('balances_before','committed_pair','event_debit','initial','latest_debit','outstanding','settled','requested','deficits','attempted_debit'):
   v=x.get(k)
   if v is None and k in ('requested','deficits','attempted_debit'):continue
   if type(v)is not list or len(v)!=2 or any(tp(a) not in ('natural','null') for a in v):e('$/'+k,'pair-shape','W,C')
  for k in ('held_account','request_prefix','trail_prefix'):
   if x.get(k)!=[]:e('$/'+k,'expected-empty','E3')
 elif kind=='private-structure':
  tr=x.get('transition')
  if tr not in R['structures']:e('$/transition','fixed-word',tr)
  else:
   req=R['structure_base']+R['structures'][tr];opt=[]
   if tr=='let-extension':opt=['initializer_paid_event','initializer_origin']
   if tr=='rule-selection':
    sel=x.get('selection')
    if sel in ('matched','unmatched'):req += ['callee_activation','call_commit_ordinal','rejected','selected' if sel=='matched' else 'failure']
    elif sel!='unreached':e('$/selection','fixed-word',sel)
   keys(x,'$',req,opt)
   if tr=='let-extension' and sum(k in x for k in opt)!=1:e('$/initializer','one-of','paid_event/origin')
 elif kind=='public-projection':
  keys(x,'$',['batch','start','observer','kind','private_projection_accesses','projection'])
  p=x.get('projection',{})
  req=['later_readable_state','public_actions']+(['available','selected_debit'] if x.get('observer')=='linked-exact' else [])
  ks=[k for k in ('result','stop','failure') if k in p]
  if len(ks)!=1:e('$/projection','one-of','result/stop/failure')
  keys(p,'$/projection',req+ks)
  if p.get('later_readable_state')!={}:e('$/projection/later_readable_state','expected-empty','')
  if p.get('public_actions')!=[]:e('$/projection/public_actions','expected-empty','')
  if ('stop'in p) and x.get('private_projection_accesses')!=[]:e('$/private_projection_accesses','expected-empty','stop')
 elif kind=='pre-entry':
  keys(x,'$',['batch','start','observer','kind','report']);p=x.get('report',{});c=p.get('cause')
  if c not in R['grounds']:e('$/report/cause','fixed-word',c)
  else:
   category,loc,lfields,extras=R['grounds'][c];l=p.get('locus',{})
   if loc=='ROOT':loc=l.get('kind');lfields={'input':'handle reference','literal':'definition occurrence reference site','builtin':'reference'}.get(loc,'INVALID')
   if loc=='OP':loc=l.get('kind');lfields={'occurrence':'definition occurrence','definition':'definition'}.get(loc,'INVALID')
   req=['category','cause','detail','phase','subject','locus']+[k for k in extras.split() if not k.startswith('?')]
   opt=[k[1:] for k in extras.split() if k.startswith('?')];keys(p,'$/report',req,opt);keys(l,'$/report/locus',['kind']+lfields.split())
   if l.get('kind')!=loc:e('$/report/locus/kind','fixed-word',loc)
   if p.get('category')!=category or p.get('detail')!=c or p.get('phase')!='pre-entry':e('$/report','report-discriminant','category/detail/phase')
   keys(p.get('subject',{}),'$/report/subject',['kind','program'])
 # Source-defined start context conditional fields; common across all private record families.
 if kind.startswith('private-'):
  z=x.get('start_context',{});p=z.get('descriptors',{}).get('profile')
  keys(z,'$/start_context',R['context_base']+(['meaning_manifest'] if p=='a3b-pair' else []),['canonical_zero'])
  if p not in ('a3a-pair','a3b-pair'):e('$/start_context/descriptors/profile','fixed-word',p)
  keys(z.get('descriptors',{}),'$/start_context/descriptors',['canonical','hash','profile'])
  keys(z.get('grant',{}),'$/start_context/grant',['W','C'])
 # Source-explicit variants missed by calibration; revision from frozen v1.
 def check_stop(t,p):
  if type(t)is not dict:e(p,'type','object');return
  if 'after'in t:
   req='after cause committed_pair committed_prefix definition occurrence outstanding_at_stop phase site visit'.split()
   if t.get('after')!='before-quote':req+=['scheduled_stage']
   keys(t,p,req)
   if t.get('phase')!='HostStop' or t.get('after') not in ('before-quote','hold','commit'):e(p,'host-discriminant','')
   if t.get('after')=='hold' and t.get('scheduled_stage')!='after_full_hold' or t.get('after')=='commit' and t.get('scheduled_stage')!='after_commit':e(p+'/scheduled_stage','fixed-word','')
  else:
   keys(t,p,'axis definition limiting_scope occurrence phase site visit'.split())
   if t.get('axis') not in ('work','construction'):e(p+'/axis','fixed-word',t.get('axis'))
   if t.get('phase') not in ('WorkCheck','PairCheck','ConstructionCheck'):e(p+'/phase','fixed-word',t.get('phase'))
   if t.get('limiting_scope')!='serial-root':e(p+'/limiting_scope','fixed-word','')
 if kind=='private-event':
  t=x.get('terminal',{});keys(t,'$/terminal',['commit'] if x.get('phase')=='Commit' else ['stop'],['stop'] if x.get('phase')=='Commit' else [])
  if 'commit'in t:keys(t['commit'],'$/terminal/commit','activation commit_ordinal definition occurrence site visit'.split())
  if 'stop'in t:check_stop(t['stop'],'$/terminal/stop')
 if kind=='private-structure' and x.get('transition')=='analysis-subject-cut':check_stop(x.get('stop'),'$/stop')
 # Recursively check candidate shape rows; explicit core rules above cover root and preentry pages.
 # Shared ordinary nested writer objects have same path/discriminant independent of event kind.
 def rec(v,p):
  if type(v)is dict:
   if p.startswith('$/terminal') or kind=='private-structure' and x.get('transition')=='analysis-subject-cut' and p.startswith('$/stop'):return
   if p.endswith(('/possible_widths','/deficit_image')):
    if v.get('kind')=='interval':keys(v,p,['kind','lower','upper'])
    elif v.get('kind')=='set':keys(v,p,['kind','members'])
    else:e(p+'/kind','fixed-word',v.get('kind'))
    return
   if p=='$/primitive' and v.get('route')=='unreached':
    keys(v,p,['route','position_check','result_source'])
    for a in ('position_check','result_source'):
     if v.get(a)!='unreached':e(p+'/'+a,'fixed-word','unreached')
    return
   if p.rsplit('/',1)[-1] in ('choices','head_coverage'):
    expected='natural' if p.endswith('/choices') else 'string'
    for k,a in v.items():
     if tp(a)!=expected or p.endswith('/head_coverage') and a not in ('all-variable-head','coverage-unestablished'):e(p+'/'+k,'dynamic-map-value-type',expected)
    return
   if p=='$' or kind=='pre-entry' or p in ('$/start_context','$/start_context/descriptors','$/start_context/grant','$/projection'):pass
   else:
    k=p+'|'+dis(v,p);a=T.get(root,{}).get(k)
    # Other event families can instantiate the same shared writer. Match a table row only when exact keyset exists;
    # otherwise use the local row to diagnose missing/extra, or return OPEN if no table for this context.
    choices=[a] if a else []
    if p.startswith('$/start_context/') or p.startswith('$/terminal/') or p.startswith('$/fragments/') or p.startswith('$/pending_'):
     choices+=Common.get(k,[])
    matching=[s for s in choices if set(v) in map(set,s.get('variants',[]))]
    if matching:
     for name,value in v.items():
      meta=[s['keys'][name] for s in matching if name in s.get('keys',{})]
      types={t for m in meta for t in m['types']}
      if name=='reference' and p=='$/primitive/result_source':types.update(['array','string'])
      if name=='result_source' and p=='$/primitive':types.update(['string','object'])
      if name in ('exact_deficit','exact_width') and p.endswith('/width_evidence'):types.update(['natural','null'])
      if meta and tp(value) not in types:e(p+'/'+name,'type',tp(value))
      fixed={w for m in meta for w in m['fixed']}
      # Explicit source enumerations add values beyond sparse old calibration.
      if name=='classification':fixed.update(['sufficient','short','undetermined'])
      if name=='kind' and p.endswith(('/possible_widths','/deficit_image')):fixed.update(['set','interval'])
      if name in ('cause','detail') and kind!='pre-entry':fixed=set()
      if fixed and type(value)is str and value not in fixed:e(p+'/'+name,'fixed-word',value)
    elif choices:
     s=min((set(a) for q in choices for a in q.get('variants',[])),key=lambda a:len(a^set(v)),default=set())
     for name in sorted(set(v)-s):e(p+'/'+name,'unknown-member-or-new-variant','source review needed')
     for name in sorted(s-set(v)):e(p+'/'+name,'missing-member-or-new-variant','source review needed')
    else:o(p,dis(v,p))
   for k,a in v.items():rec(a,p+'/'+k)
  elif type(v)is list:
   for a in v:rec(a,p+'/*')
 rec(x,'$')
 return {'errors':errs,'open':opened}
if __name__=='__main__':
 import sys
 for l in sys.stdin:
  try:print(json.dumps(check(json.loads(l)),ensure_ascii=False))
  except (ValueError,TypeError,AttributeError) as e:print(json.dumps({'errors':[['$','malformed',str(e)]],'open':[]}))
