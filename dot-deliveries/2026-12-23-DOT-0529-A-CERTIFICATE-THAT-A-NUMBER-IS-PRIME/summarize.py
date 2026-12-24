"""Summarize completed observations, never promote incomplete or unlaunched cases."""
import collections,json,hashlib
from pathlib import Path
p=Path(__file__).parent
corpus=[json.loads(l) for l in (p/'CORPUS.jsonl').open()]
rows=[json.loads(l) for l in (p/'RUNS.jsonl').open()] if (p/'RUNS.jsonl').exists() else []
by={r['key']:r for r in rows};assert len(by)==len(rows)
counts=collections.Counter(x['kind'] for x in corpus)
summ=collections.defaultdict(collections.Counter)
for r in rows:
 q=summ[r['kind']];q['attempted']+=1;q[r['comparison']]+=1
 for x in ('reference','model'):
  st=r[x+'_status'];q[x+'-'+st]+=1
  if st==r['expected']:q[x+'-expected']+=1
  if st not in (r['expected'],'incomplete','pre-entry','refusal'):q[x+'-wrong-value']+=1
# Exact division and prices independent of full stream hash.
pred={}
for l in (p/'DIVISION-PREDICTED.tsv').read_text().splitlines()[1:]:
 k,n,b,d,w,c=l.split('\t');pred[k]=tuple(map(int,(d,w,c)))
price=[];mismatch=[]
for r in rows:
 k=r['key']
 if k not in pred or r['reference_status']!='prime':continue
 s=r['reference'];a=(s['ndiv'],*s['div']);z=pred[k]
 price.append((k,r['width'],*s['paid'],*a,'match' if a==z else 'different'))
 if a!=z:mismatch.append(k)
with (p/'ACTUAL-PRICE.tsv').open('w') as f:
 print('key\twidth\twork\tconstruction\tdivision_count\tdivision_work\tdivision_construction\tpredicted_component',file=f)
 for q in price:print(*q,sep='\t',file=f)
# Verify the stream extraction against independent model's extracted amounts.
extraction=[]
for r in rows:
 if r['comparison']!='match':continue
 x,y=r['reference'],r['model']
 if tuple(x.get('paid') or ())!=tuple(map(int,y.get('paid') or ())) or x.get('ndiv')!=y.get('ndiv') or tuple(x.get('div') or ())!=tuple(map(int,y.get('div') or ())):extraction.append(r['key'])
group=collections.defaultdict(list)
for k,b,w,c,d,dw,dc,v in price:group[b].append((w,c,d,dw,dc))
with (p/'ACTUAL-WIDTH.tsv').open('w') as f:
 print('width\tcases\ttotal_work_min\ttotal_work_max\ttotal_C_min\ttotal_C_max\tdiv_count_min\tdiv_count_max\tdiv_work_min\tdiv_work_max\tdiv_C_min\tdiv_C_max',file=f)
 for b,zz in sorted(group.items()):print(b,len(zz),*(y for i in range(5) for y in (min(v[i] for v in zz),max(v[i] for v in zz))),sep='\t',file=f)
mutants=[r for r in corpus if r['kind']=='mutant']
mutpass=0
for r in mutants:
 a=by.get(r['key']);b=by.get('control-'+r['key'])
 if a and b and a['comparison']==b['comparison']=='match' and a['reference_status']==a['expected'] and b['reference_status']==b['expected'] and a['expected']!=b['expected']:mutpass+=1
wrong=collections.defaultdict(collections.Counter)
for x in corpus:
 if x['kind']!='wrong':continue
 k=x['key'].rsplit('-',1)[0].removeprefix('wrong-');wrong[k]['planned']+=1
 r=by.get(x['key'])
 if r:
  wrong[k]['attempted']+=1
  if r['comparison']=='match' and r['reference_status']==r['model_status']=='not-shown':wrong[k]['both_not_shown']+=1
with (p/'WRONG-BY-KIND.tsv').open('w') as f:
 print('kind\tplanned\tattempted\tboth_not_shown_exact',file=f)
 for k,z in sorted(wrong.items()):print(k,z['planned'],z['attempted'],z['both_not_shown'],sep='\t',file=f)
with (p/'MUTATION-RESULTS.tsv').open('w') as f:
 print('mutation\tbasis_expected\tbasis_actual_ref\tbasis_actual_model\tmutant_expected\tmutant_actual_ref\tmutant_actual_model\tfull_matches_both',file=f)
 for x in mutants:
  a=by.get(x['key'],{});b=by.get('control-'+x['key'],{})
  print(x['key'],('not-shown' if x['expected']=='prime' else 'prime'),b.get('reference_status','NOT RUN'),b.get('model_status','NOT RUN'),x['expected'],a.get('reference_status','NOT RUN'),a.get('model_status','NOT RUN'),a.get('comparison')==b.get('comparison')=='match',sep='\t',file=f)
full={}
for l in (p/'FULL-PRICE-PREDICTED.tsv').read_text().splitlines()[1:]:
 k,res,w,c,d,dw,dc,nc=l.split('\t');full[k]=[res,*map(int,(w,c,d,dw,dc))]
full_checked=0;full_diff=[]
for r in rows:
 if r['reference_status'] not in ('prime','not-shown'):continue
 rec=r['reference'];got=[r['reference_status'],*rec['paid'],rec['ndiv'],*rec['div']]
 full_checked+=1
 if got!=full[r['key']]:full_diff.append(r['key'])
with (p/'SUMMARY.md').open('w') as f:
 def pr(*x):print(*x,file=f)
 pr('# Actual panel so far (final only once sealed)\n')
 pr('Frozen starts:',len(corpus),'Attempted pairs:',len(rows),'Unlaunched:',len(corpus)-len(rows))
 pr('Each attempted pair receives the same start bytes. Full canonical stdout hashes and lengths compared, exit checked. Unlaunched != failed. Incomplete != certificate rejection.\n')
 pr('| Group | Planned | Attempted | full byte match | completed byte diff | incomplete | Reference expected | Model expected |')
 pr('|---|---:|---:|---:|---:|---:|---:|---:|')
 for k,n in counts.items():
  c=summ[k];pr('|',k,'|',n,'|',c['attempted'],'|',c['match'],'|',c['different'],'|',c['incomplete'],'|',c['reference-expected'],'|',c['model-expected'],'|')
 pr('\nReference statuses:',dict(collections.Counter(r['reference_status'] for r in rows)))
 pr('Second evaluator statuses:',dict(collections.Counter(r['model_status'] for r in rows)))
 pr('False positive on intended healthy (unmutated) not-shown input:',sum(r['reference_status']=='prime' and r['expected']=='not-shown' and r['kind']!='mutant' for r in rows),'reference;',sum(r['model_status']=='prime' and r['expected']=='not-shown' and r['kind']!='mutant' for r in rows),'second evaluator.')
 pr('Price extraction mismatches on full-stream matching cases:',extraction)
 pr('Actual detected mutation+healthy-control pairs (matching full streams on both, different positive vs negative result):',mutpass,'of 15.')
 pr('Actual full debit and division component (conditional recurrence check):',full_checked-len(full_diff),'of',full_checked,'matched; differences',full_diff)
 pr('Actual complete healthy-prime division component vs prediction:',len(price)-len(mismatch),'of',len(price),'matched.',('Mismatch keys: '+str(mismatch)) if mismatch else '')
 pr('Bytes hashed on actual reference:',sum(r['reference'].get('size',0) for r in rows))
 pr('Bytes hashed on second evaluator:',sum(r['model'].get('size',0) for r in rows))
 for r in rows:
  if r['comparison']!='match' or r['reference_status']!=r['expected'] or r['model_status']!=r['expected']:
   pr('-',r['key'],r['comparison'],'expected',r['expected'],'reference',r['reference_status'],'model',r['model_status'],r['reference'].get('error',''),r['model'].get('error',''))
 pr('\nThe price component table by width for all positive certificates is conditional mathematical prediction; ACTUAL-PRICE.tsv contains successful unmutated native samples only. MODEL-COVERAGE.tsv is supplemental unfuelled AST simulation, not evaluator evidence.')
# Two shelf answers only complete actual runs count as measured.
ex=p/'examples/11-prime-certificate'
answers=[]
for file,key,expected in [('input-1.json','prime-7','prime.0(⟨⟩)'),('input-2.json','control-mutant-root-not-bound','not-shown.0(⟨⟩)')]:
 r=by.get(key);z={'input':file,'ending':{'result':expected},'sha256':hashlib.sha256((ex/file).read_bytes()).hexdigest()}
 if r and r['reference_status']==r['expected']:
  z['paid']=r['reference']['paid'];z['standing']='run on Linux by Dot'
 else:z['paid']=None;z['standing']='NOT RUN (expected only)'
 answers.append(z)
(ex/'answers.json').write_text(json.dumps(answers,ensure_ascii=False,indent=2)+'\n')
