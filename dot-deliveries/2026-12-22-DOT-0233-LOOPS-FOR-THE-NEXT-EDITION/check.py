"""Third trace invariant and cross-model comparator; never executes inputs."""
import json,collections
from pathlib import Path
here=Path(__file__).parent
def read(s):return {(x['mode'],x['id']):x['record'] for x in map(json.loads,(here/s).read_text().splitlines())}
a=read('A.jsonl');b=read('B.jsonl')
assert a==b and len(a)==160
panel={x['id']:x for x in json.load(open(here/'PANEL.json'))}
mcount=collections.defaultdict(collections.Counter)
diff=[]
for (mode,id),r in a.items():
 c=panel[id];prior=0;pair=c['grant'][:];visit=collections.Counter();used=set();sample=None
 for e in r['events']:
  assert e['prior']==prior and e['pre']==pair
  visit[e['site']]+=1;assert visit[e['site']]==e['visit']
  if e['quote'] is not None:
   assert e['deficits']==[max(q-p,0) for q,p in zip(e['quote'],pair)]
  if e['commit'] is None:
   assert e['debit']==[0,0] and e['post']==pair
   assert 'Commit' not in e['fragments'] and 'Stage' not in e['fragments']
   if e['terminal']=='scheduled-hold':
    assert e['fragments'][-1]=='Release'
   if e['terminal'] in ('work','construction'):
    assert e['terminal']==('work' if e['deficits'][0] else 'construction')
  else:
   prior+=1
   assert e['commit']==prior and e['debit']==e['quote'] and e['debit'][0]>0
   pair=[p-q for p,q in zip(pair,e['debit'])];assert min(pair)>=0 and e['post']==pair
   if e['kind']=='turn':
    i=e['stage']['counter'];w=max(1,i.bit_length());v=e['stage']['formed']
    assert r['values'][v]==['nat',i]
    assert e['debit'][0]==(1 if mode=='F' else w+1)
    if mode!='R':assert e['debit'][1]==w
   if e['kind']=='call':
    assign=e['stage']['assignment'];assert len(assign)==1 and not set(assign)&used and max(assign)<prior
    used.update(assign)
   if [e['site'],e['visit']]==c['selection']:sample=[e['debit'],pair[:]]
  mcount[mode]['attempts']+=1
 assert r['paid']==prior and r['final']==pair and prior<=c['grant'][0]
 if sample is None:sample=[[0,0],pair]
 assert [r['linked']['selected_debit'],r['linked']['available']]==sample
 assert r['ordinary']=={k:v for k,v in r['linked'].items() if k not in ('available','selected_debit')}
 mcount[mode]['commits']+=prior
 mcount[mode]['returns' if 'returned' in r['end'] else r['end']['stop']]+=1
 if mode!='base':
  orig=a['base',id];flags=[k for k in ('ordinary','linked') if orig[k]!=r[k]]
  if orig!=r:flags.insert(0,'record')
  if not flags:flags=['none']
  diff.append((id,mode,'+'.join(flags)))
for mode,x in mcount.items():print(mode,dict(x))
for mode in ['F','K','R']:
 print(mode,collections.Counter(d[2] for d in diff if d[1]==mode))
print('Agreement:',len(a),'full records,',2*len(a),'observer projections. All invariants pass.')
with (here/'PANEL-RESULTS.md').open('w') as f:
 f.write('# Finite model results\n\nA and B identical. R = complete normalized logical record change, O = ordinary projection change, L = linked projection change. A dash = no change. Alternative F flat work; K wrong-kind before seed; H index-hit construction waiver (mode R in scripts). End, pair, and paid event count for frozen base; all full traces in A/B JSONL.\n\n| ID | Case | End | Pair left | Commits | F | K | H |\n|---|---|---|---|---:|---|---|---|\n')
 codes={(id,m):s.replace('record','R').replace('ordinary','O').replace('linked','L').replace('none','—') for id,m,s in diff}
 for id,p in panel.items():
  x=a['base',id]; e=x['ordinary'].get('result',x['ordinary'].get('stop'))
  f.write(f"| {id} | {p['name']} | {json.dumps(e,separators=(',',':'))} | {x['final']} | {x['paid']} | {codes[id,'F']} | {codes[id,'K']} | {codes[id,'R']} |\n")
 f.write('\n## Count totals\n\n')
 for mode,x in mcount.items():f.write(f'- {mode}: {dict(x)}\n')
