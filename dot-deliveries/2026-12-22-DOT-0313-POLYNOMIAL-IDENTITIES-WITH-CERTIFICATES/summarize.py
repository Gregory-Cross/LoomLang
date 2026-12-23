import pathlib,json,collections,hashlib
D=pathlib.Path(__file__).resolve().parent
def load(folder,pat):
 return [json.loads(l) for p in sorted(folder.glob(pat)) for l in p.read_text().splitlines()]
old=load(D/'r0','PREDICTIONS-*.jsonl');new=load(D,'PREDICTIONS-*.jsonl')
assert len(old)==len(new)==203
def idx(r):return r['key'],r.get('observer','ordinary')
assert [idx(r) for r in old]==[idx(r) for r in new]
for a,b in zip(old,new):
 assert (a['key'],a['op'],a['payload'],a['cohort'],a['shown'])==(b['key'],b['op'],b['payload'],b['cohort'],b['shown'])
 assert b['W']-a['W']==b['E']-a['E']>=0 and (b['W']-a['W'])%2==0 and a['C']==b['C']
 assert b['model_rows'].get('local',0)-a['model_rows'].get('local',0)==b['model_rows'].get('call',0)-a['model_rows'].get('call',0)==(b['W']-a['W'])//2
 assert {k:v for k,v in a['model_rows'].items() if k not in ('local','call')}=={k:v for k,v in b['model_rows'].items() if k not in ('local','call')}
print('R0/R1 all 203 value predictions identical; only paired local/call events changed; C same.')
for fold in [D/'r0',D]:
 x=load(fold,'NATIVE-RUNS-*.jsonl'); assert len(set((r['key'],r['observer']) for r in x))==len(x)
 print(fold.name or 'R1','count',len(x),'passes',sum(bool(r['passed']) for r in x),collections.Counter(r['outcome'] for r in x),collections.Counter(r.get('incomplete') for r in x))
 for c in sorted(set(r['cohort'] for r in x)):
  y=[r for r in x if r['cohort']==c]
  print(c,len(y),sum(bool(r['passed']) for r in y))
 if fold==D:
  print('Total committed',sum(r['stdout']['E'] for r in x if r['passed']), 'W',sum(r['stdout']['paid'][0] for r in x if r['passed']),'C',sum(r['stdout']['paid'][1] for r in x if r['passed']))
  print('Max stdout',max((r['stdout']['bytes'],r['key']) for r in x))
