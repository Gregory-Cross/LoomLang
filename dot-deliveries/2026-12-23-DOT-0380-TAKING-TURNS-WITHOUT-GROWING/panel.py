"""All 3000 drawn programs x both binding policies, all-tail and SCC arms."""
from model import *
from collections import defaultdict

def plain_events(r):return [e[:6]+e[7:] for e in r['trace']]
def signature(r):
 return dict(W=r['W'],C=r['C'],E=r['E'],peak=r['peak'],need=r['need'],maxR=r['maxR'],maxV=r['maxV'],formed=r['formed'],terminal=r['terminal'],trace_sha=sha(enc(r['trace'])),struct_sha=sha(enc(r['struct'])),calls_sha=sha(enc(r['calls'])),jumps=r['jumps'],moves=r['moves'],move_cycles=r['move_cycles'],rows=r['rows'])
def check_pair(a,b):
 assert all(a[k]==b[k] for k in ('W','C','E','formed','terminal','struct','calls','rows')),(a['terminal'],b['terminal'])
 assert plain_events(a)==plain_events(b)
 assert len(a['room_events'])==len(b['room_events'])
 for (V,R,g),(v,r,h) in zip(a['room_events'],b['room_events']):assert v<=V and r<=R and v+r+h<=V+R+g,((V,R,g),(v,r,h))
 assert b['peak']<=a['peak'] and b['need']<=a['need']

def main():
 A=Path(P/'DRAW.jsonl');assert not (P/'PREDICTIONS.jsonl').exists();acc=defaultdict(Counter);features=Counter();global_features=Counter()
 with (P/'PREDICTIONS.jsonl').open('x') as f:
  for line in A.open():
   r=json.loads(line);d=r['doc'];o=dict(key=r['key'],cycle=r['cycle'],turns=r['turns'],arity=r['arity'],features=r['features'],doc_sha256=sha(enc(d)),rooms=room_and_reads(d)[0]);features.update(r['features'])
   for p in ('scope','last'):
    base=Model(d,p,'none').run();new=Model(d,p,'all').run();group=Model(d,p,'scc').run();check_pair(base,new);check_pair(base,group);assert 'result' in base['terminal'];calls=[x for x in base['calls']if x[0].startswith('f') and x[2].startswith('f')];assert len(calls)==r['turns'] and {x[0] for x in calls}=={'f'+str(i) for i in range(r['cycle'])};assert new['jumps']>=r['turns'] and group['jumps']==r['turns'];o[p]=dict(base=signature(base),all=signature(new),scc=signature(group));m=acc[(p,r['cycle'])];m.update(programs=1,actual_cross_calls=len(calls),base_R=base['maxR'],all_R=new['maxR'],group_R=group['maxR'],base_peak=base['peak'],all_peak=new['peak'],group_peak=group['peak'],moves=new['moves'],move_cycles=new['move_cycles'],events=base['E'],strict_all=int(new['peak']<base['peak']),strict_scc=int(group['peak']<base['peak']));global_features.update(base['rows']);global_features.update(x[0] for x in base['struct'])
   f.write(enc(o).decode());f.flush()
   if (r['index']+1)%100==0:print('model',r['index']+1,flush=True)
 S=dict(by_policy_cycle={str(k):dict(v) for k,v in acc.items()},syntactic_features=dict(features),executed_rows=dict(global_features));(P/'MODEL-SUMMARY.json').write_bytes(enc(S));print(S,flush=True)
if __name__=='__main__':main()
