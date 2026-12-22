"""Rebuild R2's bounded scorer from the listed R1 author scorer, without running R1."""
import argparse
from pathlib import Path
P=argparse.ArgumentParser()
P.add_argument('r1',type=Path);P.add_argument('output',type=Path)
A=P.parse_args()
s=A.r1.read_text(encoding='utf-8')
def replace(old,new):
 global s
 assert s.count(old)==1,(s.count(old),old)
 s=s.replace(old,new)
replace('B8 R1: controlled changes are gated to one baseline premise event per test.',
        'B8 R2: controlled changes are gated to one baseline premise event per test.')
replace('from b8_model import parse,run,ReachedSelection','from b8_r2_model import parse,run,ReachedSelection,RUN_STATS\nfrom repair_controls import controls_r2')
replace("        'live_refusal':h,'has_commit_prefix':bool(x['commits'])}", """        'live_refusal':h,'has_commit_prefix':bool(x['commits']),
        'paid_stop':c and at['when']=='commit' and selected is not None and
          selected.get('terminal',{}).get('at')=='after_commit'}""")
replace("  if mode=='tuple_many':", """  if mode=='prior_paid_operand_cut':
   ans=[]
   for f in a['flow']:
    if f['kind']!='primitive_operands' or not f.get('child_cut'):continue
    for site in f['actual_visits'][:-1]:
     prior=next((q for q in reversed(a['commits']) if q['site']==site),None)
     if prior:ans.append(('event',site,prior['visit']))
   return ans
  if mode=='tuple_many':""")
begin=s.index('def alt_data():')
end=s.index('def derive_family(M):',begin)
s=s[:begin]+"""def rule_data(source):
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

"""+s[end:]
replace(""" freeze=json.loads((PACK/'FREEZE.json').read_text())
 assert freeze['limits']==list(CAP)""",""" RUN_STATS.update(purchases=0,max_reaches=0)
 freeze=json.loads((PACK/'FREEZE.json').read_text())
 assert freeze['limits']==list(CAP) and freeze['caps']['mutants']=='CAPPED'""")
replace(" assert len(fixed)==51\n def enr", """ assert len(fixed)==51
 baseline={'observations':OBS,'starts':M[3],'cases':fixed}
 exact=(dump(baseline)+'\\n').encode()
 assert sha(exact)==freeze['baseline']['r1_fixed_sha256'],sha(exact)
 assert len([o for pair in fixed.values() for o in pair])==102
 def enr""")
replace(" old=json.loads((PACK/'R0-CONTROLS.json').read_text())"," old=json.loads((PACK/'INHERITED-NEGATIVE-CONTROLS.json').read_text())")
replace(" controls['historical_missing_grant']={'detected':'report' in fixed['G13'][0] and 'projection' in run(M,{**M[3]['G13'],'grant':{'W':0,'C':3}},'ordinary')}",
""" controls['historical_missing_grant']={'detected':'report' in fixed['G13'][0] and 'projection' in run(M,{**M[3]['G13'],'grant':{'W':0,'C':3}},'ordinary')}
 repair=controls_r2(M,fixed,candidates,select,focal,compare,enr)
 write(out/'REPAIR-CONTROLS.json',repair)""")
replace(" write(out/'FIXED.json',{'observations':OBS,'starts':M[3],'cases':fixed})"," write(out/'FIXED.json',baseline)")
replace("'N':'declared outside panel or standing only'", "'N':'outside panel, unqualified, documentary or separately CAPPED as stated'")
needle=""" stats={'rules':len(rules),'variants':len(alts)"""
replacement=""" no_public=[]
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
        'rules':len(rules),'variants':len(alts)"""
replace(needle,replacement)
replace(" print(dump(stats))\n\nif __name__", """ for n,h in freeze['files'].items():assert sha((PACK/n).read_bytes())==h,n
 print(dump(stats))

if __name__""")
A.output.write_text(s,encoding='utf-8',newline='\n')
