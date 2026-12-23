from pathlib import Path
import json,collections,statistics
p=Path(__file__).resolve().parent
d=p/'../delivery'
def rows(name):return list(map(json.loads,(p/name).read_text().splitlines())) if (p/name).exists() else []
def fmt(x):return f'{x:.4g}'
def range_table(log,arms,units):
 g=collections.defaultdict(list)
 for r in rows(log):g[r['width'],r['arm']].append(float(r['result'])*units if r['exit']==0 and r['capped'] is None and r['result'] else None)
 out=['| bits | '+ ' | '.join(arms)+' |','|---:|'+'---:|'*len(arms)]
 for w in sorted({k[0] for k in g}):
  vals=[]
  for a in arms:
   samples=g[w,a];x=[v for v in samples if v is not None]
   vals.append((f'{fmt(statistics.median(x))} [{fmt(min(x))}, {fmt(max(x))}]; {len(x)}/{len(samples)}' if x else f'capped {len(samples)}' if samples else 'NOT RUN'))
  out.append('| '+str(w)+' | '+' | '.join(vals)+' |')
 return '\n'.join(out)
out=['# Measurements (actual Linux author runs)', '', 'INFERENCE: time per operation median [minimum, maximum], complete/attempted counts; microseconds (µs). Microbench times inside process, Core separate; exact raw rows under logs/ archives.',range_table('micro.jsonl',['original','inplace','horner','read','price','compare'],1e6),'','Core actual component times, seconds (input preparation excluded):',range_table('coremicro.jsonl',['read','pack'],1),'']
for pop in ['A','B']:
 r=[x for x in rows('numbers.jsonl') if x['id'].startswith(pop)]
 out.append(f'Population {pop}: {len(r)} rows')
 out.append('| Arm | Complete | Equal to oracle | No oracle | Incomplete | Different |')
 out.append('|---|---:|---:|---:|---:|---:|')
 for arm in ['original','inplace','horner','oracle']:
  q=[x['cases'][arm] for x in r];n=sum(x['complete'] for x in q);e=sum(x['complete'] and x['equals_oracle'] is True for x in q);u=sum(x['complete'] and x['equals_oracle'] is None for x in q)
  out.append(f'| {arm} | {n} | {e} | {u} | {len(q)-n} | {n-e-u} |')
 for x in r:
  incomplete=[arm for arm,a in x['cases'].items() if not a['complete'] or a['equals_oracle'] is not True]
  if incomplete:out.append(f'- {x["id"]}, {x["width"]} bits: {", ".join(incomplete)} not a complete oracle agreement.')
 out.append('')
s=rows('suites.jsonl')
out.append(f'## Suite comparisons ({len(s)}/904 rows)')
out.append('| Suite | Rows | Base regular | Base probe | Patch1 regular | Patch1 probe |')
out.append('|---|---:|---:|---:|---:|---:|')
for suite in dict.fromkeys(x['suite'] for x in s):
 q=[x for x in s if x['suite']==suite];out.append('| '+suite+f' | {len(q)} | '+' | '.join(str(sum(x['pairs'][k]['equal'] for x in q)) for k in ['base/regular','base/probe','patch1/regular','patch1/probe'])+' |')
out.append('')
if (p/'suite-summary.json').exists():
 summaries=json.loads((p/'suite-summary.json').read_bytes())
 out.append('Bound suite identity (each completed suite, across all 8 images):')
 for x in summaries:
  out.append(f"- {x['suite']}: record digests {sum(a['match_bound_records'] for a in x['arms'].values())}/8; diagnostic digests {sum(a['match_bound_diagnostic'] for a in x['arms'].values())}/8.")
out.append('')
r=rows('e2e.jsonl')
out.append(f'## End-to-end {len(r)}/60 pairs')
out.append('| Mode | Op | Bits | Observer | Complete original/new | Exact pairs | Correct returned old/new | Median wall s old/new (complete only) |')
out.append('|---|---|---:|---|---:|---:|---:|---:|')
g=collections.defaultdict(list)
for x in r:g[x['mode'],x['op'],x['width'],x['observer']].append(x)
for (mode,op,w,obs),xs in g.items():
 counts=[sum(x['arms'][m]['complete'] for x in xs) for m in ['original','horner']]
 correct=[sum(x['arms'][m]['independent_result_equal'] is True for x in xs) for m in ['original','horner']]
 medians=[fmt(statistics.median(v)) if (v:=[x['arms'][m]['wall_s'] for x in xs if x['arms'][m]['complete']]) else '—' for m in ['original','horner']]
 out.append(f'| {mode} | {op} | {w} | {obs} | {counts[0]}/{counts[1]} of {len(xs)} each | {sum(x["exact_pair"] for x in xs)} | {correct[0]}/{correct[1]} | {medians[0]}/{medians[1]} |')
(d/'MEASUREMENTS.md').write_text('\n'.join(out)+'\n')
