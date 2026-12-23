"""Create explicit historical comparison ledger and new reference timing table."""
import json,pathlib,statistics,collections
q=pathlib.Path('.');d=q/'inputs/dot-deliveries';o=q/'delivery'
D=next(d.glob('*-0435-*'));E=next(d.glob('*-0436-*'));N=next(d.glob('*-0444-*'))
def rows(f):return [json.loads(l) for l in f.read_text().splitlines()]
models=[x for f in ('RESULTS.jsonl','SUPPLEMENT.jsonl') for x in rows(D/f) if x['profile']=='a4-pair']
hist={x['name']:x for x in rows(E/'CERTS.jsonl')}
recent=collections.defaultdict(list)
for x in rows(o/'REPEAT.jsonl'):recent[x['name']].append(x)
out=['# Exact named cases — not a compiled benchmark','', 'SOURCE: model expectations from sealed 0435 and 0444; earlier actual evaluator measurements from sealed 0436 and 0444, respectively. INFERENCE: times here are observations, not maximum allowed sizes. New six-control repeats in next table. All compiled rows NOT RUN.', '', '| 0435 certificate | model W / C / E | prior evaluator result | seconds | peak RSS KiB | compiled |','|---|---:|---|---:|---:|---|']
for m in sorted(models,key=lambda x:(x['events'],x['name'])):
 n=m['name']; h=hist.get(n)
 status=('COMPLETE model match' if h['match'] else 'TIMEOUT, no terminal') if h else 'NOT RUN'
 out.append(f"| {n} | {m['W']:,} / {m['C']:,} / {m['events']:,} | {status} | {h['seconds'] if h else '—'} | {h['peak_rss_kib'] if h else '—'} | NOT RUN |")
out+=['','| 0444 model case | model W / C / E | prior evaluator result | seconds | compiled |','|---|---:|---|---:|---|']
nh={x['case']:x for f in ('NATIVE.jsonl','NATIVE-100.jsonl') for x in rows(N/f)}
for m in rows(N/'RESULTS.jsonl'):
 k=m['kind']+str(m['digits']);h=nh.get(k)
 out.append(f"| {k} | {m['W']:,} / {m['C']:,} / {m['events']:,} | {'COMPLETE model match' if h and h['match'] else 'NOT RUN' if not h else 'FAILED'} | {h['seconds'] if h else '—'} | NOT RUN |")
out+=['','## New evaluator repeats, same patched image (run on Linux by Dot)','', '| case | matches / attempts | median s | max RSS KiB | bytes per complete record | compiled |','|---|---:|---:|---:|---:|---|']
for n,a in recent.items():
 ok=[x for x in a if x.get('match')];out.append(f"| {n} | {len(ok)}/{len(a)} | {statistics.median(x['seconds'] for x in ok):.6f} | {max(x['peak_rss_kib'] for x in ok)} | {ok[0]['bytes']:,} | NOT RUN |")
(o/'COMPARISON.md').write_text('\n'.join(out)+'\n')
groups=[('Within one second',0,1),('One second to one minute',1,60),('One minute to ten minutes',60,600)]
s=['# What has actually been checked in observed time bands','', 'Evaluator-only historical, single observations (0436 and 0444). These are not predictions or a frontier. All compiled times and maxima NOT RUN. No extrapolation or inferred speedup. Wrong-certificate controls are successful computations returning false, not compiler errors.','', '| observed elapsed band | complete certificates (0436) | complete constants/library/checks (0444) | compiled |','|---|---|---|---|']
for label,a,b in groups:
 x=[n for n,h in hist.items() if h['match'] and a<=h['seconds']<b]
 y=[n for n,h in nh.items() if h['match'] and a<=h['seconds']<b]
 s.append('| '+label+' | '+(', '.join(x) or 'None observed')+' | '+(', '.join(y) or 'None observed')+' | NOT RUN |')
s+=['','The old prime200 attempt ended at 250s with no terminal and prime200-wrong at 5.647s (aggregate budget remaining); both were killed under the stated prior limits, not mathematical refusals. Matrix32 and matrix64 pairs were not executed. Native constant producers at 50/200 places were not executed; do not treat model times as runtime. No largest size ending within ten minutes has been established.','', 'The peer reviewer reports compiled image limits (“record bytes”, “account capacity”, other resource caps) on separate starts; these are peer observations, not reproduced by this card. In particular the peer record-byte case is 1 shifted left by 1,536,006; the peer account-capacity case is 0 shifted left twice by 2^61 with W=2^80. Neither is asserted to be global minimal.']
(o/'TIME-BANDS.md').write_text('\n'.join(s)+'\n')
