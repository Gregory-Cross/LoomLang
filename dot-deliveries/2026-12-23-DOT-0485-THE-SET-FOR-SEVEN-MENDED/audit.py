import csv,json,lzma,pathlib,hashlib,collections,re
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';S=next((q/'inputs/cloud-deliveries').glob('*set-for-seven'))/'set';pg=next((q/'inputs/dot-deliveries').glob('*0430*'))/'page';patch=next((q/'inputs/cloud-deliveries').glob('*page-and-design'))/'page/PAGE.patch'
rows=list(csv.DictReader((S/'SET.tsv').open(),delimiter='\t'));docs={x['start']:x for x in map(json.loads,(S/'starts.jsonl').open())};expect={(x['name'],x['observer']):x for x in csv.DictReader((S/'expected.tsv').open(),delimiter='\t')}
assert len(rows)==len(docs)==508 and len(expect)==1016;assert set(docs)=={r['name'] for r in rows}
facts={}; seen=set()
for n,o,t in map(json.loads,lzma.open(S/'records.jsonl.xz','rt')):
 b=t.encode();e=expect[n,o];assert len(b)==int(e['bytes']) and hashlib.sha256(b).hexdigest()==e['sha256'];seen.add((n,o))
 if o=='ordinary':
  rec=[x for x in map(json.loads,t.splitlines()) if x.get('kind')=='private-event']
  facts[n]=dict(count=len(rec),deficits=[p.get('deficits') for p in rec],pending=max([len(p.get('pending_primitives',[])) for p in rec]+[0]),size=any(any('SizePass'==f.get('phase') for f in p.get('fragments',[]) if isinstance(f,dict)) for p in rec),exit=int(e['exit']))
assert seen==set(expect)
texts={p.name:p.read_text() for p in pg.glob('*.md')}
# The patch's replacement citations are separate source; do not treat removed lines as operative.
adds='\n'.join(l[1:] for l in patch.read_text().splitlines() if l.startswith('+') and not l.startswith('+++'))
normalized=lambda s:' '.join(s.split())
out=[]
for r in rows:
 F=facts[r['name']];key=r['key'];sentence=r['sentence'];status='UNSURE';correct='UNSURE: semantic key witness not individually established'
 reason='No independent per-key semantic proof; literal citation presence only'
 literal=any(normalized(sentence) in normalized(t) for t in texts.values()) or normalized(sentence) in normalized(adds)
 if key.startswith('E.pending.two') and F['pending']>=2:
  status='WRONG';correct='the operations, `length` and `get` whose operands are being evaluated';reason='Two pending primitive frames reached; citation names calls instead.'
 elif key.startswith(('G.word','G.price','G.grant')) and F['exit']==0:
  status='WRONG';correct='For two natural operands, work is **w = a + b + R + T + γ**';reason='Completed record, no nonzero build-limit outcome. Which individual width/amount predicate witnessed remains unproved.'
 elif key.startswith('H.C0.far'):
  status='WRONG';correct='The far row of `shr.natural` is sized but has no SizePass, since its headers already give c = 1.';reason='Far row exception, not generic C=0 SizePass.'
 elif 'If both fail' in sentence:
  if any(isinstance(x,list) and len(x)==2 and all(isinstance(z,int) and z>0 for z in x) for x in F['deficits']):
   status='RIGHT (bounded)';correct=sentence;reason='Stored line has both positive deficits, work-first rule citation applicable (end order not independently rerun here).'
  elif any(isinstance(x,list) and any(isinstance(z,int) and z>0 for z in x) for x in F['deficits']):
   status='WRONG';correct='The checks: work w ≤ W, construction c ≤ C.';reason='No line with two positive deficits; at least one has a positive deficit.'
 elif key.startswith('E.pending') and F['pending']>0 and 'operations' in sentence:
  status='RIGHT (bounded)';correct=sentence;reason='Stored record reached a pending primitive; exact count-specific key not independently proved.'
 out.append(dict(name=r['name'],key=key,place=r['place'],old_sentence=sentence,literal_found=literal,status=status,proposed_sentence=correct,reason=reason))
with (d/'AUDIT.tsv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(out)
print('bound records',len(seen),'verified exact SHA and length; citation outcomes',collections.Counter(x['status'] for x in out),'literal found',sum(x['literal_found'] for x in out))
# Citation patch only, preserve original start/record bytes. Do not propose unverified changes.
for r,x in zip(rows,out):
 if x['status']=='WRONG':
  r['sentence']=x['proposed_sentence']
  if x['key'].startswith('E.pending'):r['place']='MEMBERS'
  else:r['place']='E4-b'
with (d/'SET-citations.tsv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
