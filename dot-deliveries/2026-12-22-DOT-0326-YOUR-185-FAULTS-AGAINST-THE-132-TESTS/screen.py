import json,pathlib,hashlib
Q=pathlib.Path(__file__).resolve().parents[1];D=Q/'delivery';P=next((Q/'inputs/dot-deliveries').glob('*0304*'));S=Q.parent/'workshop-base/build/program.ml';base=S.read_bytes();lines=base.decode().split('\n');sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(base)=='c346513d113660a600c675b810f1fa84004e28afa1836ee5ac089f0b15c458d9'
mut=[x for name in ('MUTATIONS.json','SUPPLEMENT-MUTATIONS.json','UNIT-MUTATIONS.json') for x in json.load((P/name).open())];assert len(mut)==185
safe={
  95:'Release list supplied to refusal record after Core.stop; no actual release changed.',98:'Fragment label on already computed hold record; not reserve.',99:'Fragment label on prepared interruption record; actual stop/release unchanged.',100:'JSON committed_prefix_after field only.',102:'JSON latest_debit field on already decided refusal.',103:'Local make_record after counter, not actual commit.',104:'Local make_record after counter, not actual commit.',105:'Width-evidence classification string only.',106:'Width-evidence classification string only.',107:'Refusal exact_deficit report after work refusal decided; Core.stop remains.',108:'JSON evidence members list, not width calculation.',121:'JSON route label after checked index, no index condition changed.',123:'Origins gathered into source JSON only; actual reference arguments unchanged.',127:'Serialized let site field, after binding determined.',147:'Order of pattern access evidence array after evaluation.',149:'Rejected candidate evidence accumulator, actual rule order index+1 unchanged.',150:'Post-exhaustion failure payload ordering only; no live argument change.',151:'Position depth in empty-payload access evidence only.',159:'JSON else-selection kind, selected body and evaluator unchanged.',163:'w.selected exact observation pair; no actual balance mutation and only read by projection.',173:'Public projection Cut axis string after outcome determined.',174:'Projected available pair if no selected commit; no actual balance mutation.',175:'Display delimiter within tuple rendering; traversal unchanged.'}
hist={r['id']:r for r in map(json.loads,(P/'MUTATION-RESULTS-01.jsonl').open())}
res=[];ok=[]
for m in mut:
 no=int(m['id'][1:]);r={'id':m['id'],'rule':m['rule'],'description':m['reason'],'historical_0304_e3_noticed':hist[m['id']]['e3_noticed']}
 if no in safe:
  ll=lines[:];eligible=True
  for e in m['edits']:
   j=e['line']-1
   if ll[j].count(e['old'])!=1:eligible=False;break
   ll[j]=ll[j].replace(e['old'],e['new'],1)
  if eligible and sha('\n'.join(ll).encode())==m['source_sha256']:
   r.update(scope='eligible-output-only',reason=safe[no],predicted='noticed' if r['historical_0304_e3_noticed'] else 'missed',mutated_source_sha256=m['source_sha256']);ok.append(m['id'])
  else:r.update(scope='NOT RUN',reason='exact old span/source hash not matched; no adjustment',predicted='unknown')
 else:r.update(scope='NOT RUN',reason='Not in independently confirmed output-only subset; admission, allocation, control, accounting state, ownership, operational arithmetic, interruption or unproved invariance.',predicted='unknown')
 res.append(r)
(D/'SCREEN.json').write_text(json.dumps(res,indent=2)+'\n');print('eligible',len(ok),ok);print('predicted missed',[x['id'] for x in res if x['predicted']=='missed']);print('source match rejected',[x['id'] for x in res if x['reason'].startswith('exact old')])
