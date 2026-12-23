from bank import *
import collections
rr=lines(D,'PLAN-*.jsonl');plan={id(r):r for r in rr};p=lines(D,'PATCHED-RUNS-*.jsonl');peer=lines(D,'PEER-RUNS-*.jsonl')
pp={id(r):r for r in p};ee={id(r):r for r in peer};assert len(pp)==len(p) and len(ee)==len(peer)
def outcome(r):
 if r is None:return 'NOT RUN-pending'
 return 'MATCH' if r['matched'] else r['outcome']
def table(filter_=lambda r:True):
 for k in sorted({r['kind'] for r in rr}):
  x=[r for r in rr if r['kind']==k and filter_(r)];print(k,len(x),dict(collections.Counter(outcome(pp.get(id(r))) for r in x)))
print('ALL patched',len(p),'of',len(rr),dict(collections.Counter(outcome(pp.get(id(r))) for r in rr)))
print('prior peer matched');table(lambda r:r['peer_pass'])
print('prior not matched/no native');table(lambda r:not r['peer_pass'])
print('peer repeat',len(peer),dict(collections.Counter(outcome(v) for v in peer)))
print('unmatched actual returns/diagnostics')
for y in p:
 if not y['matched'] and not y['outcome'].startswith('NOT RUN'):
  print(id(y),y['outcome'],y.get('exit'),y.get('incomplete'),y.get('expected'),y.get('actual'),y.get('expected_price'),y.get('paid'),y.get('events'),str(y.get('diagnostic'))[:180] if y.get('outcome')!='incomplete' else '')
# Biggest actual completed from named sampled family. Ordinary only and W <=10m.
for kind,category in [('prime','prime'),('system','curve'),('system','refinement'),('polynomial','curve'),('fraction','curve')]:
 x=[]
 for r in rr:
  if r['kind']!=kind or r['category']!=category or r['observer']!='ordinary' or r['price'][0]>10000000 or outcome(pp.get(id(r)))!='MATCH':continue
  if kind=='prime' and r['expected']!='prime.0(⟨⟩)':continue
  n=r['n'] if kind=='prime' else int(r['key'].split('-')[-1])
  x.append((n,r))
 if x:
  n,r=max(x,key=lambda t:t[0]);v=pp[id(r)];print('MAX actual',kind,category,n,r['key'],r['price'],'bytes',v['stdout_bytes'],'wall',v['wall_s'],'rss',v['rss_kib'])
 else:print('MAX actual',kind,category,'none')
print('Largest complete actual records')
for k in sorted({r['kind'] for r in p}):
 x=[r for r in p if r['kind']==k and r['matched']]
 if x:
  r=max(x,key=lambda r:r['stdout_bytes']);print(k,r['key'],r['stdout_bytes'],r['wall_s'],r['rss_kib'],r['expected_price'])
print('Same exact offered input timing / RSS / bytes')
for k in sorted(set(pp)&set(ee)):
 a,b=pp[k],ee[k]
 print(k,outcome(a),outcome(b),'patched',[a.get('wall_s'),a.get('rss_kib'),a.get('stdout_bytes')],'peer',[b.get('wall_s'),b.get('rss_kib'),b.get('stdout_bytes')])
r=lines(D,'RECORD-COMPARISON.jsonl')
print('paired record subset',len(r),'skeleton match',sum(x['skeleton_match'] for x in r),'full name-normalized match',sum(x['full_name_normalized_match'] for x in r),'unresolved',sum(any(x['unresolved_count']) for x in r),'peer prior hash match',sum(x['old_peer_hash_matches'] for x in r))
classes={}
for x in sorted(r,key=lambda r:plan[id(r)]['price'][2]):
 for z in x['difference_classes']:
  k=tuple(z['class'])
  if k in classes:continue
  path=k[1]
  if 'digit_ranges' in path or 'widths' in path or 'header_size' in path or 'price' in path:section='E4-b quote/width/digit-range table; T10–T12'
  elif 'analysis' in k[0] or 'rule-selection' in k[0] or 'selection' in path:section='E4-e and MEMBERS transition table, T1–T6/T7'
  elif 'reference' in path or 'slots' in path or 'origin' in path or 'bindings' in path:section='E4-c Names / E4-e MEMBERS; name normalization may be unresolved'
  elif 'start_context' in path or 'meaning_manifest' in path:section='E4-a descriptor/document; MEMBERS start_context'
  elif 'fragments' in path or 'publication' in path:section='E4-b charge phases and MEMBERS Stage/Commit'
  else:section='E4-e MEMBERS fields; exact cause UNSURE without further review'
  classes[k]=dict(class_=list(k),first_shortest_observed={q:x[q] for q in ('card','kind','key','observer')},predicted_events=plan[id(x)]['price'][2],first_difference=z,source_location=section,unresolved=x['unresolved_count'])
for k,x in classes.items():
 with (D/'DIFFERENCES.jsonl').open('a') as f:f.write(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
print('observed distinct normalized diff classes',len(classes))
