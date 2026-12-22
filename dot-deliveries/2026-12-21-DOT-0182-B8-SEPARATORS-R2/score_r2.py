#!/usr/bin/env python3
"""B8 R2: controlled changes are gated to one baseline premise event per test."""
import argparse,csv,hashlib,itertools,json,sys
from collections import Counter,defaultdict
from pathlib import Path
from b8_r2_model import parse,run,ReachedSelection,RUN_STATS
from repair_controls import controls_r2

PACK=Path(__file__).resolve().parent
OBS=('ordinary','linked-exact')
CAP=(51,16,16,128,64)
PREF='docs/spec/evaluator/'
PRIMITIVE=set('funded short zero cmp_equal cmp_different wrong'.split())
PAIR=set('short zero cmp_equal cmp_different tuple_form case_form'.split())
PUBLIC={'O','X','OX'}
OLD_BAD={
 'R24/G04':'R24.a','R25/G04':'R25','Z09/G07':'Z09.a','D12/G24':'D12.a',
 'C08/G49':'C08.a','C12/G49':'C12.a','C10/G43':'C10','R21/G23':'R21',
 'R45/G02':'R45.a','R45/G24':'R45.a',
}

def sha(b):return hashlib.sha256(b).hexdigest()
def dump(o):return json.dumps(o,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def write(p,o):p.write_text(dump(o)+'\n',encoding='utf-8')
def tsv(p):return list(csv.DictReader(p.open(encoding='utf-8'),delimiter='\t'))
def output_tsv(p,header,rows):
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n')
  w.writerow(header);w.writerows(rows)
def scope(d):
 if 'report' in d:
  return {'preentry_report':d['report'],**({'erroneous_projection':d['projection']} if 'projection' in d else {})}
 return d['projection']
def private(d):return {k:v for k,v in d.items() if k not in ('projection','faults')}
def structural_diff(a,b,p=''):
 if a==b:return None
 if type(a)!=type(b):return {'field':p or '/', 'baseline':a,'altered':b}
 if isinstance(a,dict):
  for k in sorted(a.keys()|b.keys(),key=lambda k:(k=='purchased',k)):
   q=p+'/'+k
   if k not in a or k not in b:
    return {'field':q,'baseline':a[k] if k in a else {'absent':True},'altered':b[k] if k in b else {'absent':True}}
   n=structural_diff(a[k],b[k],q)
   if n:return n
 if isinstance(a,list):
  for i,(x,y) in enumerate(zip(a,b)):
   n=structural_diff(x,y,f'{p}/{i}')
   if n:return n
  return {'field':p+'/#length','baseline':len(a),'altered':len(b)}
 return {'field':p or '/','baseline':a,'altered':b}

def compare(b,a):
 oa,xa=b;ob,xb=a
 o=structural_diff(scope(oa),scope(ob))
 if 'projection' in xa and 'projection' in xb:
  x=structural_diff(scope(xa).get('purchased',{'absent':True}),scope(xb).get('purchased',{'absent':True}),'/purchased')
 elif o is None:x=structural_diff(scope(xa),scope(xb))
 else:x=None
 p=(structural_diff(private(oa),private(ob)) or structural_diff(private(xa),private(xb))) if not o and not x else None
 code='OX' if o and x else 'O' if o else 'X' if x else 'P' if p else 'R'
 d={k:v for k,v in [('ordinary',o),('additional_exact',x),('private',p)] if v}
 if code!='R':assert any(z['faults'] for z in a),(code,d)
 return code,d

def select(selector,row,b):
 """Only baseline site/visit with actual arm, check, end and sample may count."""
 if selector=='absent':return []
 layer,*spec=selector.split(':')
 a,x=b
 if layer=='pre':
  mode=spec[0];issues=a.get('report',{}).get('alternatives',[])
  test={
   'report':'report' in a,
   'unresolved':any(t['cause'].startswith('unresolved handle ') for t in issues),
   'missing':any(t['cause'].startswith('missing grant ') for t in issues),
   'admitted_zero':'report' not in a and set(row['grant'])==set('WC') and 0 in row['grant'].values()}
  return [('pre','',0)] if test[mode] else []
 if 'report' in a:return []
 if layer=='run':
  assert spec==['entered'];return [('event','[entry]',1)]
 if layer=='sample':
  s=x['selection']
  at=s['sample_at']; c=any(z['site']==s['site'] and z['visit']==s['visit'] for z in x['commits'])
  selected=next((z for z in x['attempts'] if z['site']==s['site'] and z['visit']==s['visit']),None)
  h=selected is not None and 'Release' in selected['phases'] and not c
  test={'committed':c and at['when']=='commit',
        'without_commit':not c and at['when']=='admitted_end',
        'unreached':not s['syntax_reached'] and not s['attempted'] and not c,
        'no_quote':not s['attempted'] and not c,
        'live_refusal':h,'has_commit_prefix':bool(x['commits']),
        'paid_stop':c and at['when']=='commit' and selected is not None and
          selected.get('terminal',{}).get('at')=='after_commit'}
  return [('sample',s['site'],s['visit'])] if test[spec[0]] else []
 if layer=='flow':
  mode=spec[0]
  if mode=='prior_paid_operand_cut':
   ans=[]
   for f in a['flow']:
    if f['kind']!='primitive_operands' or not f.get('child_cut'):continue
    for site in f['actual_visits'][:-1]:
     prior=next((q for q in reversed(a['commits']) if q['site']==site),None)
     if prior:ans.append(('event',site,prior['visit']))
   return ans
  if mode=='tuple_many':
   return [('event',s,v) for s,v,k,_ in a['reached'] if k=='tuple' and len(row['_sites'][s][1])>=2]
  ans=[]
  for t in a['flow']:
   kind=t['kind']; cut=t.get('child_cut')
   test={'prim':kind=='primitive_operands','child_cut':bool(cut),
         'operand_cut':bool(cut) and kind=='primitive_operands',
         'child_cut_first':bool(cut) and len(t.get('actual_visits',()))==1,
         'alias':bool(t.get('alias')) and len(t.get('actual_visits',()))==2,
         'let':kind=='let_extend','case_match':kind=='case_match'}
   if test[mode]:ans.append(('event',t['site'],t['visit']))
  return ans
 assert layer=='ev'
 names,mode=spec
 arms=set(names.split(','))
 if names=='primitive':arms=PRIMITIVE
 if names=='pair':arms=PAIR
 ans=[]
 for q in a['attempts']:
  if names!='all' and q['row'] not in arms:continue
  ph=q['phases'];d=q.get('deficits',{});end=q.get('terminal',{})
  committed='Commit' in ph;pair='PairCheck' in ph;refund=end.get('at')=='PairCheck'
  wr=end.get('at')=='WorkCheck' and end.get('cause')=='work'
  wc=len(q['widths'])==2
  img=d.get('construction_enclosure')
  sign=d.get('sign')
  schedule=row['schedule']
  test={
   'any':True,'paid':committed,'prior_paid':bool(q['prefix_paid_before'][0]),
   'has_zero':any(z['kind']=='natural' and z['reference']=='v0' for z in q['args']),
   'equalwidth':wc and q['widths'][0]==q['widths'][1],
   'width1':wc and q['widths'][1]==1,
   'width2':wc and q['widths'][1]>=2,
   'width1_work':wr and wc and q['widths'][1]==1,
   'width2_work':wr and wc and q['widths'][1]>=2,
   'work_refusal':wr,'measured':'SizePass' in ph and 'ConstructionCheck' in ph,
   'cons_refusal':end.get('at')=='ConstructionCheck',
   'host_hold':end.get('at')=='after_full_hold',
   'host_commit':end.get('at')=='after_commit',
   'schedule_refusal':bool(schedule) and schedule['site']==q['site'] and schedule['visit']==q['visit'] and end.get('kind')=='allowance',
   'pair_both':refund and d.get('W',0)>0 and d.get('C',0)>0,
   'pair_refusal':refund,'passed_pair':pair and 'FullHold' in ph,
   'work_pair':refund and d.get('W',0)>0,
   'work_positive_c':wr and q['before'][1]>0,
   'sign_undetermined':wr and sign=='undetermined',
   'sign_short':wr and sign=='short','sign_sufficient':wr and sign=='sufficient',
   'image_multi':wr and img is not None and img[0]!=img[1],
   'image_single':wr and img is not None and img[0]==img[1],
   'wrong_div':q.get('dispatch',{}).get('primitive')=='divmod',
   'wrong_cmp':q.get('dispatch',{}).get('primitive')=='compare',
   'strict_witness':committed and 'first_different_position' in q.get('witness',{}),
   'identity_witness':committed and q.get('witness',{}).get('method')=='qualified identity',
   'repeated':len({z['reference'] for z in q['args']})<len(q['args']),
   'many_paid':committed and len(q['args'])>=2,
   'zero_c_paidwork':q['before'][1]==0 and 'WorkHold' in ph and 'SizePass' in ph}
  if test[mode]:ans.append(('event',q['site'],q['visit']))
 return ans

def rule_data(source):
 alt={r['id']:r['one_changed_rule'] for r in tsv(PACK/'R2-MUTANTS.tsv')}
 assert len(alt)==CAP[3]==128
 result={}
 for a in tsv(PACK/'R2-CLAUSE-MAP.tsv'):
  k=a['id'];assert k not in result
  src=source/Path(a['source']).name
  assert src.read_text(encoding='utf-8').splitlines()[int(a['line'])-1].strip(),k
  ms=[] if a['alternatives']=='—' else a['alternatives'].split(',')
  assert bool(ms)==(a['selector']!='absent') and all(m in alt for m in ms), (k,ms)
  result[k]={**a,'line':int(a['line']),'alternatives':ms}
 assert {m for q in result.values() for m in q['alternatives']}==set(alt)
 return result,alt

def derive_family(M):
 def kc(row):return dump([row['program'],row['map'],row['offers'],row['schedule'],row['selection'],row['grant']])
 def expand(domain,n):
  for x in (n-1,n,n+1):
   if x>=0:domain.add(x)
 cand={};raw=0;thr={}
 for gid,r in M[3].items():
  g=r['grant']
  if set(g)!=set('WC'):options=[g];detail={'original':g,'unchanged_incomplete':True}
  else:
   W={0,g['W']};C={0,g['C']};hi={**r,'grant':{'W':10**9,'C':10**9}};basis=[]
   if all(h in M[1][r['map']] for h in r['offers']):
    b=run(M,hi,'ordinary')
    reaches=[z for z in b['reached'] if z[:2]==r['selection'][1:]]
    assert len(reaches)==1
    arrival=reaches[0][-1]
    try:run(M,hi,'ordinary',threshold_probe=True);raise AssertionError('selected Quote absent')
    except ReachedSelection as e:pw,pc,w,c=e.args[0]
    basis=[('enter',1,0),('reach occurrence',10**9-arrival[0],10**9-arrival[1]),('reach selected quote',pw,pc),('pay selected',pw+w,pc+c)]
    for _,u,v in basis:expand(W,u);expand(C,v)
   if len(W)>CAP[1] or len(C)>CAP[2]:raise ValueError('CAPPED axis choices '+gid)
   options=[{'W':w,'C':c} for w,c in itertools.product(sorted(W),sorted(C))]
   detail={'original':g,'centers':basis,'W':sorted(W),'C':sorted(C)}
  thr[gid]=detail
  for gg in options:
   raw+=1
   hh={**r,'grant':gg}
   key=kc(hh)
   if key not in cand:cand[key]=[hh,[]]
   cand[key][1].append(gid)
 if raw>CAP[0]*CAP[1]*CAP[2]:raise ValueError('CAPPED raw start count')
 def order(pair):
  row,ids=pair
  g=row['grant'];bad=set(g)!=set('WC')
  return (M[2][row['program']]['nodes'],10**18 if bad else sum(g.values()),g.get('W',10**18),row['program'],ids[0])
 return raw,thr,sorted(cand.values(),key=order)

def focal(M,row,b,selector,m,cache):
 anchors=select(selector,row,b)
 if not anchors:return '-',{},None,None,len(anchors)
 best=('R',{},None,None,len(anchors))
 weight={'R':0,'P':1,'X':2,'O':3,'OX':4}
 for anchor in anchors:
  key=(m,anchor)
  if key not in cache:
   altered=tuple(run(M,row,o,m,focus=anchor) for o in OBS)
   assert all(tuple(f)==anchor for d in altered for f in d['faults'])
   code,diffs=compare(b,altered)
   cache[key]=(code,diffs,altered)
  code,diffs,altered=cache[key]
  if best[2] is None or weight[code]>weight[best[0]]:
   best=(code,diffs,anchor,altered,len(anchors))
  if code=='OX':break
 return best

def finish_start(index,row,ids,b,code,diffs,anchor,altered,h,equal,sites):
 j=0 if code in ('O','OX') else 1
 return {'result':'separator','candidate_rank':index+1,'observer_index':j,
         'earlier_comparisons':2*index+j if anchor is None else equal,
         'earlier_equal_digest':h.hexdigest(),
         'start':{k:v for k,v in row.items() if k not in ('_sites','key','line')},'source_keys':ids,
         'program_sites':sites,'focus':anchor,'baseline':scope(b[j]),'altered':scope(altered[j]),
         'first_difference':diffs['ordinary' if j==0 else 'additional_exact']}

def summary(di):
 return Counter(di)

def execute(source,out):
 src=source/PREF
 RUN_STATS.update(purchases=0,max_reaches=0)
 freeze=json.loads((PACK/'FREEZE.json').read_text())
 assert freeze['limits']==list(CAP) and freeze['caps']['mutants']=='CAPPED'
 for n,h in freeze['files'].items():assert sha((PACK/n).read_bytes())==h,n
 for row in freeze['public_specs']:
  assert sha((source/row['path']).read_bytes())==row['sha256'],row['path']
 rules,alts=rule_data(src)
 M=parse(src/'CASES-DIVMOD-COMPARE.md')
 fixed={gid:tuple(run(M,row,o) for o in OBS) for gid,row in M[3].items()}
 assert len(fixed)==51
 baseline={'observations':OBS,'starts':M[3],'cases':fixed}
 exact=(dump(baseline)+'\n').encode()
 assert sha(exact)==freeze['baseline']['r1_fixed_sha256'],sha(exact)
 assert len([o for pair in fixed.values() for o in pair])==102
 def enr(row):return {**row,'_sites':M[2][row['program']]['sites']}
 tracks={(rid,m):r['selector'] for rid,r in rules.items() for m in r['alternatives']}
 matrix={rid:{'alternatives':r['alternatives'],'selector':r['selector'],'codes':[],'anchors':[]} for rid,r in rules.items()}
 af={m:[] for m in alts}; fixed_witness={m:{} for m in alts};focal_witness={}
 for gid,r in M[3].items():
  r=enr(r)
  b=fixed[gid]
  assert scope(b[0])=={k:v for k,v in scope(b[1]).items() if k!='purchased'}
  local={}
  for m in alts:
   alt=tuple(run(M,r,o,m) for o in OBS)
   code,diffs=compare(b,alt);af[m].append(code)
   if diffs and code not in fixed_witness[m]:
    fixed_witness[m][code]={'source':gid,'difference':diffs,'mutated_anchors':sorted(set(tuple(f) for d in alt for f in d['faults']))}
  for rid,rule in rules.items():
   a=matrix[rid]; anchors=select(rule['selector'],r,b)
   a['anchors'].append(anchors)
   if not rule['alternatives']:
    a['codes'].append(['N']);continue
   codes=[]
   for m in rule['alternatives']:
    code,di,anchor,alt,count=focal(M,r,b,rule['selector'],m,local)
    codes.append(code)
    if di and (rid,m,code) not in focal_witness:
     focal_witness[(rid,m,code)]={'row':rid,'alternative':m,'grade':code,'start':gid,'focus':anchor,'difference':di}
   a['codes'].append(codes)
 raw,thr,candidates=derive_family(M)
 assert len(candidates)<=raw
 write(out/'THRESHOLDS.json',{'axis_cap':16,'raw_candidate_labels':raw,'canonical_candidates':len(candidates),
     'rule':'enter, selected syntax reach, selected Quote, selected exact pay; +/-1 around supplied centers','rows':thr})
 old=json.loads((PACK/'INHERITED-NEGATIVE-CONTROLS.json').read_text())
 controls={}
 for key,rid in OLD_BAD.items():
  prior,gid=key.split('/')
  cell=matrix[rid];i=list(fixed).index(gid)
  j=cell['codes'][i]
  historical=old[key]
  sem=historical['tags']
  expected_old=historical['code'].split('/')
  prior_scope=historical['selector'].split('|')
  restated='T0' in prior_scope or bool(set(prior_scope)&set(sem))
  assert restated and all(z!='-' for z in expected_old),(key,historical)
  assert j==['-']*len(j) and not cell['anchors'][i],(key,j)
  controls[key]={'corrected_row':rid,'historical_code':historical['code'],'new_code':j,'detected_old_credit':True}
 # Positive controls prevent an all-absent "fix"; inspect actual events.
 pos=[('R21','G19','P'),('R24.a','G07','P'),('R25','G11','P'),('Z09.a','G11','P'),('C08.a','G45','P'),
      ('C08.b','G43','P'),('R04','G12','O'),('R12.b','G30','O'),('R36.a','G04','O'),
      ('D10','G24','P'),('L03.a','G24','X')]
 for rid,gid,grade in pos:
  ac=matrix[rid]['codes'][list(fixed).index(gid)]
  assert grade in ac or grade=='O' and 'OX' in ac,(rid,gid,ac)
  controls[rid+'/'+gid]={'expected':grade,'actual':ac,'detected':True}
 G=fixed['G04'][1]['selection'];G05=fixed['G05'][1]['selection'];G02=fixed['G02'][1]['selection']
 assert not G['syntax_reached'] and not G['attempted']
 assert G05['syntax_reached'] and not G05['attempted']
 assert G02['syntax_reached'] and G02['attempted'] and G02['sample_at']['when']=='admitted_end'
 for gid,row in M[3].items():
  assert list(fixed)[int(gid[1:])-1]==gid
  a,x=fixed[gid]
  if 'report' in a:assert not x['reached'] and not x['attempts'];continue
  assert [i+j for i,j in zip(x['final_available'],x['prefix_paid'])]==[row['grant']['W'],row['grant']['C']]
  s=x['selection'];at=s['sample_at'];pair=x['projection']['purchased']
  if at['when']=='commit':
   xx=x['commits'][at['ordinal']-1]
   assert [xx['site'],xx['visit']]==[s['site'],s['visit']] and pair=={'debit':xx['debit'],'available':xx['after']}
  else:assert pair=={'debit':[0,0],'available':x['final_available']}
 r=M[3]['G23']
 no,ignore=[run(M,r,'ordinary',m) for m in ('WIDTH_ONE_IS_ZERO','WIDTH_ONE_IGNORE_IDENTITY')]
 nn=next(a['dispatch'] for a in no['attempts'] if a['site']=='n0')
 ii=next(a['dispatch'] for a in ignore['attempts'] if a['site']=='n0')
 assert scope(no)==scope(ignore) and nn['identity_test_performed'] is False
 assert ii['identity_test_performed'] is True and ii['identity_equal'] is False and ii['identity_used'] is False
 controls['width_one_distinct_actions']={'ordinary_outputs_equal':True,'not_compared':nn,'compared_and_ignored':ii}
 r=M[3]['G50']
 pure,changed=[run(M,r,'ordinary',m) for m in (None,'COMPARE_FRESH_SAME_PAYLOAD')]
 po,co=[next(t['payload_origin'] for t in a['attempts'] if t['site']=='n0') for a in (pure,changed)]
 assert scope(pure)==scope(changed) and po['selected_from']['site'] is None and co['selected_from']['site']==['d0','n0',1]
 controls['compare_payload_equal_print']={'ordinary_outputs_equal':True,'admitted':po,'constructed':co}
 controls['historical_absent_debit']={'detected':structural_diff(scope(fixed['G04'][1]),{**scope(fixed['G04'][1]),'purchased':{'available':[0,3]}}) is not None}
 controls['historical_missing_row']={'detected':len([z for z in fixed if z!='G07'])!=len(M[3])}
 controls['historical_missing_grant']={'detected':'report' in fixed['G13'][0] and 'projection' in run(M,{**M[3]['G13'],'grant':{'W':0,'C':3}},'ordinary')}
 repair=controls_r2(M,fixed,candidates,select,focal,compare,enr)
 write(out/'REPAIR-CONTROLS.json',repair)
 assert all(q['detected'] for k,q in controls.items() if k.startswith('historical_'))
 write(out/'CONTROLS.json',controls)
 # Every accepted alternative is searched, even if it already has a fixed
 # separator. Focal searches independently audit every clause/mutation cell
 # whose fixed panel has no caused public distinction.
 todo=set(alts)
 fl=set(k for k in tracks if not any(matrix[k[0]]['codes'][i][matrix[k[0]]['alternatives'].index(k[1])] in PUBLIC for i in range(51)))
 gh={m:hashlib.sha256() for m in todo};fh={k:hashlib.sha256() for k in fl}
 gc={};fc={};gprivate=Counter();fprivate=Counter();fanch=Counter();gcomparisons=0;fcomparisons=0
 per_prefix=Counter()
 for i,(raw_row,ids) in enumerate(candidates):
  if not todo and not fl:break
  row=enr(raw_row)
  b=tuple(run(M,row,o) for o in OBS)
  local={}
  for m in sorted(todo):
   alt=tuple(run(M,row,o,m) for o in OBS);code,diffs=compare(b,alt)
   gcomparisons+=1
   if code in PUBLIC:
    gc[m]=finish_start(i,row,ids,b,code,diffs,None,alt,gh[m],0,row['_sites']);todo.remove(m)
   else:
    gprivate[m]+=int(code=='P')
    gh[m].update((dump([i+1,code,scope(b[0]),scope(b[1])])+'\n').encode())
  for key in sorted(fl):
   rid,m=key
   code,diffs,anchor,alt,n=focal(M,row,b,tracks[key],m,local)
   fcomparisons+=1
   fanch[key]+=int(bool(n))
   if code in PUBLIC:
    fc[key]=finish_start(i,row,ids,b,code,diffs,anchor,alt,fh[key],per_prefix[key],row['_sites'])
    fl.remove(key)
   else:
    per_prefix[key]+=1
    fprivate[key]+=int(code=='P')
    fh[key].update((dump([i+1,code,anchor,scope(b[0]),scope(b[1])])+'\n').encode())
 for m in sorted(todo):
  gc[m]={'result':'finite exhaustion','earlier_comparisons':2*len(candidates),'earlier_equal_digest':gh[m].hexdigest(),
         'private_start_differences':gprivate[m]}
 for key in sorted(fl):
  fc[key]={'result':'finite exhaustion' if fanch[key] else 'premise absent in grant family',
           'earlier_comparisons':per_prefix[key], 'premise_start_count':fanch[key],
           'earlier_equal_digest':fh[key].hexdigest(),'private_start_differences':fprivate[key]}
 write(out/'FIXED.json',baseline)
 write(out/'MATRIX.json',{'row_order':list(fixed),'legend':{'-':'no exact premise event','N':'outside panel, unqualified, documentary or separately CAPPED as stated',
   'R':'premise reached, no causal difference demonstrated','P':'private-only causal difference','O':'ordinary/pre-entry causal difference',
   'X':'extra linked-exact causal difference','OX':'both public observations differ'},'clauses':matrix,'alternative_flags':af,
   'first_fixed_comparison_by_grade':fixed_witness,'causal_witnesses':list(focal_witness.values())})
 write(out/'MINIMAL.json',{'order':['reachable syntax nodes','W+C','W','program','first source row','observer ordinary then linked-exact'],
  'candidate_count':len(candidates),'certificates':gc,'focal_certificates':{'/'.join(k):v for k,v in fc.items()},
  'global_start_mutant_pairs':gcomparisons,'focal_start_clause_mutant_pairs':fcomparisons})
 r=Counter()
 pairs=[]
 for rid,q in matrix.items():
  for j,m in enumerate(q['alternatives']):
   ix=[i for i,cs in enumerate(q['codes']) if cs[j] in PUBLIC]
   if ix:continue
   cert=fc[(rid,m)]
   pairs.append((rid,m,cert['result'],cert.get('start',{}).get('program','—'),
                 dump(cert.get('start',{}).get('grant',{})),','.join(cert.get('source_keys',[])) or '—',
                 cert.get('observer_index','—'),cert.get('private_start_differences','—'),rules[rid]['assertion']))
   r[cert['result']]+=1
 output_tsv(out/'MISSING-PUBLIC.tsv',['rule','alternative','bounded_disposition','program','grant','named_seed_rows','observer_ordinary_0_linked_1','private_only_starts','premise'],pairs)
 output_tsv(out/'CLAUSES.tsv',['id','prior','source','line','heading','standing','selector','alternatives','assertion'],
   ([q[k] if k!='alternatives' else ','.join(q[k]) or '—' for k in ['id','prior','source','line','heading','standing','selector','alternatives','assertion']] for q in rules.values()))
 output_tsv(out/'ALTERNATIVES.tsv',['id','one_changed_rule'],sorted(alts.items()))
 output_tsv(out/'OBSERVATION-CLASSES.tsv',['row','ordinary_kind','selected_syntax_reached','selected_quote','sample','selected_debit','available','stop_site','stop_stage'],(
  [gid,('pre-entry' if 'report' in a else 'return' if 'return' in a['projection'] else a['projection']['stop']['cause']),
   b.get('selection',{}).get('syntax_reached','ABSENT'),b.get('selection',{}).get('attempted','ABSENT'),
   b.get('selection',{}).get('sample_at',{}).get('when','ABSENT'),
   scope(b).get('purchased',{}).get('debit','ABSENT'),scope(b).get('purchased',{}).get('available','ABSENT'),
   next((q['site'] for q in b['attempts'] if 'terminal' in q),'ABSENT'),
   next((q['terminal']['at'] for q in b['attempts'] if 'terminal' in q),'ABSENT')] for gid,(a,b) in fixed.items()))
 output_tsv(out/'COMPARE-PROVENANCE.tsv',['row','site','visit','ordinal','payload_ref','payload_resolution','payload_source_site','selecting_site','witness','operand_sources'],(
  [gid,q['site'],q['visit'],q['payload_origin']['ordinal'],q['payload_origin']['selected_from']['reference']['reference'],
   q['payload_origin']['selected_from']['kind'],dump(q['payload_origin']['selected_from']['site']),
   dump(q['payload_origin']['selection_at']),q['witness']['method'],dump(q['witness']['ordered_inputs'])]
   for gid,(a,_) in fixed.items() for q in a['attempts'] if q['row'] in ('cmp_equal','cmp_different') and 'Commit' in q['phases']))
 oldstat=Counter('O' if set(c)&{'O','OX'} else 'X' if 'X' in c else 'survive' for c in af.values())
 glob=Counter(v['result'] for v in gc.values())
 surf=Counter('absent' if z['selector']=='absent' else 'fixed public' if any(set(cs)&PUBLIC for cs in matrix[rid]['codes']) else
      'threshold public' if any(fc[(rid,m)]['result']=='separator' for m in z['alternatives']) else
      'private/fixed reached only' if any(set(cs)&{'P','R'} for cs in matrix[rid]['codes']) else
      'threshold private/reached' if any(fc[(rid,m)]['result']=='finite exhaustion' for m in z['alternatives']) else 'premise absent'
      for rid,z in rules.items())
 no_public=[]
 for m in sorted(alts):
  if set(af[m])&PUBLIC:continue
  z=gc[m]
  no_public.append((m,'private only' if 'P' in af[m] else 'no fixed difference',z['result'],
      z.get('start',{}).get('program','—'),dump(z.get('start',{}).get('grant',{})),
      ','.join(z.get('source_keys',[])) or '—',
      z.get('observer_index','—'),z.get('private_start_differences','—'),
      z.get('candidate_rank','—'),alts[m]))
 output_tsv(out/'FIXED-PUBLIC-SURVIVORS.tsv',('alternative','fixed_scope','search_result','program','grant',
  'seed_rows','observer_0_ordinary_1_linked','threshold_private_starts','candidate_rank','single_change'),no_public)
 public_rows={r for r,q in matrix.items() if any(set(cs)&PUBLIC for cs in q['codes'])}
 first_public={(r,m) for (r,m),v in fc.items() if v['result']=='separator' and r not in public_rows}
 legacy=freeze['baseline']
 stats={'mutant_capacity':'CAPPED','remedy_control_groups':len(repair),
        'r1_fixed_byte_identity':True,'r1_fixed_sha256':sha(exact),
        'r1_threshold_clause_competitor_pairs':legacy['threshold_clause_competitor_pairs'],
        'r1_new_public_rows':legacy['new_public_rows'],
        'r2_new_public_rows':len({r for r,m in first_public}),
        'r2_threshold_clause_competitor_pairs':r['separator'],
        'variant_runs_including_controls_search_and_baselines':RUN_STATS['purchases'],
        'max_reached_occurrences_all':RUN_STATS['max_reaches'],
        'rules':len(rules),'variants':len(alts),'fixed_observations':2*len(fixed),'fixed_changed_observations':2*len(fixed)*len(alts),
        'fixed_partition':oldstat,'rules_partition':surf,'global_search':glob,'focal_search':r,'raw_candidates':raw,
        'candidate_count':len(candidates),'max_axis':max(max(len(z.get('W',[])),len(z.get('C',[]))) for z in thr.values()),
        'fixed_max_occurrences':max(len(d[0]['reached']) for d in fixed.values()),'global_start_mutant_pairs':gcomparisons,
        'focal_start_clause_mutant_pairs':fcomparisons,'old_bad_credit_controls':len(OLD_BAD),'positive_anchor_controls':len(pos),
        'paid_natural_comparisons':sum(q['row'] in ('cmp_equal','cmp_different') and 'Commit' in q['phases'] for a,_ in fixed.values() for q in a['attempts'])}
 write(out/'COUNTS.json',stats)
 for n,h in freeze['files'].items():assert sha((PACK/n).read_bytes())==h,n
 print(dump(stats))

if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('public_sources',type=Path)
 p.add_argument('output',type=Path)
 a=p.parse_args()
 if a.output.resolve()==PACK:raise SystemExit('use a fresh output directory; published evidence is not edited')
 a.output.mkdir(parents=True,exist_ok=False)
 try:execute(a.public_sources,a.output)
 except ValueError as x:
  if str(x).startswith('CAPPED'):
   print(str(x),file=sys.stderr);sys.exit(3)
  raise
