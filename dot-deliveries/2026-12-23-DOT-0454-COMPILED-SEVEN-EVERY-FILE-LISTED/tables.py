import pathlib,json,statistics,collections,csv
q=pathlib.Path(__file__).resolve().parent.parent; d=q/'delivery'; inputs=q/'inputs/dot-deliveries'
a=next(inputs.glob('*0435*')); b=next(inputs.glob('*0444*')); models={}
def rows(p):return [json.loads(l) for l in p.read_text().splitlines()]
for f in ['RESULTS.jsonl','SUPPLEMENT.jsonl']:
 for x in rows(a/f):
  if x.get('profile')=='a4-pair':models[x['name']]=x
for x in rows(b/'RESULTS.jsonl'):models[x['kind']+str(x['digits'])]=x
allrows=[x for f in ('BATCH1.jsonl','BATCH2.jsonl') for x in rows(d/f)]
by=collections.defaultdict(list)
for x in allrows:by[x['name']].append(x)
def done(r):return r.get('exit')==0 and r.get('terminal') and not r.get('timed_out')
def med(xs):return statistics.median(xs) if xs else None
old={x['case']:x for f in ('NATIVE.jsonl','NATIVE-100.jsonl') for x in rows(b/f) if x.get('exit')==0 and x.get('match')}
output=[]
for n,m in sorted(models.items()):
 rs=by[n];exact=[x for x in rs if x.get('exact_complete_match')]
 comp=[x for x in rs if done(x.get('compiled',{})) and x['compiled']['live_closed']]
 ref=[x for x in rs if done(x.get('ref',{}))]
 rt=med([x['ref']['elapsed'] for x in ref]) if len(ref)==3 else None
 ct=med([x['compiled']['elapsed'] for x in comp]) if len(comp)==3 else None
 prior=[x for x in comp if n in old and x['compiled']['sha256']==old[n]['sha256'] and x['compiled']['bytes']==old[n]['bytes']]
 output.append(dict(name=n,model_W=m['W'],model_C=m['C'],model_events=m['events'],rows=len(rs),exact_pairs=len(exact),compiled_completed=len(comp),reference_completed=len(ref),
 status=('NOT RUN' if not rs else 'exact triplicate' if len(exact)==3 else 'REFERENCE TIMEOUT' if len(ref)<3 else 'MISMATCH OR INCOMPLETE'),
 compiled_median_s=ct,reference_median_s=rt,speed_ratio=rt/ct if rt is not None and ct else None,
 compiled_max_rss_kib=max((x['compiled']['rss_kib'] for x in comp),default=None),reference_max_rss_kib=max((x['ref']['rss_kib'] for x in ref),default=None),
 compiled_bytes=comp[0]['compiled']['bytes'] if comp else None,distinct_compiled_digests=len(set(x['compiled']['sha256'] for x in comp)),
 build_s=rs[0].get('build_seconds') if rs else None,prior_0444_matches=len(prior) if n in old else 'not present'))
with (d/'TABLE.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=output[0].keys(),delimiter='\t');w.writeheader();w.writerows(output)
summary=dict(total_rows=len(allrows),exact=sum(x.get('exact_complete_match',False) for x in allrows),reference_timeout=sum(x.get('ref',{}).get('timed_out',False) for x in allrows),compiled_complete=sum(done(x.get('compiled',{})) and x['compiled']['live_closed'] for x in allrows),full_triplicate=sum(x['exact_pairs']==3 for x in output),model_cases=len(output),not_run=sum(not x['rows'] for x in output),ratios=[x['speed_ratio'] for x in output if x['speed_ratio'] is not None])
summary['median_ratio']=med(summary['ratios'])
summary['complete_bytes_reference']=sum(x['ref']['bytes'] for x in allrows if done(x.get('ref',{})))
summary['complete_bytes_compiled']=sum(x['compiled']['bytes'] for x in allrows if done(x.get('compiled',{})))
summary['total_elapsed_ref']=sum(x['ref']['elapsed'] for x in allrows)
summary['total_elapsed_compiled']=sum(x['compiled']['elapsed'] for x in allrows)
(d/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
