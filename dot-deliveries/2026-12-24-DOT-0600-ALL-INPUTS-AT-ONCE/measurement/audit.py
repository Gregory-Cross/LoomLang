import json,re
from pathlib import Path
from networks import fails
HERE=Path(__file__).resolve().parent
def lines(name):
 return list(map(json.loads,(HERE/name).read_text().splitlines()))
nets={x['id']:x for x in lines('NETWORKS.jsonl')}
old={x['id']:x for x in lines('FIRST-R1.jsonl')+lines('PANEL.jsonl')}
replay={x['id']:x for x in lines('REPLAY.jsonl')}
print('id\tstatus\tW\tC\tbytes\tseconds\tanswer\tbad_count\treplay_same_digest')
good=0
for id,d in nets.items():
 r=old.get(id,{})
 same='-'
 if id in replay:
  r=replay[id];same=str(all(r.get(k)==old[id].get(k) for k in ('sha256','start_sha256','bytes')))
 p=r.get('result');m=re.fullmatch(r'sorting\.1\((\d+)\)',p or '')
 match=r.get('complete',False) and ((d['first'] is None and p=='sorting.0(⟨⟩)') or (m and int(m[1])<2**d['n'] and fails(d['n'],d['c'],int(m[1])) and int(m[1])==d['first']))
 if match and same!='False':good+=1;status='PASS'
 else:status=r.get('reason') or ('replay changed bytes' if same=='False' else 'NOT RUN or wrong result')
 w,c=r.get('paid',['-','-'])
 # paid may be partial/miscount; don't present it as full if not PASS
 print(id,status,w if status=='PASS' else '-',c if status=='PASS' else '-',r.get('bytes','-'),r.get('seconds','-'),p,d['bad'],same,sep='\t')
print('PASS',good,'of',len(nets))
faults={x['id']:x for x in lines('FAULTS.jsonl')}
expect={'step-healthy':'sorting.0(⟨⟩)','step-mutant':'sorting.1(1)','bad-healthy':'sorting.1(1)','bad-mutant':'sorting.0(⟨⟩)','find-healthy':'sorting.1(1)','find-mutant':'sorting.1(0)','valid-healthy':'sorting.0(⟨⟩)','valid-mutant':'truth.0(⟨⟩)'}
# Reverse comparator fails both input words 1 and 2; least index is 1.
expect.update({f'malformed-{i}':'truth.0(⟨⟩)' for i in range(4)})
print('fault\tstatus\tactual\texpected')
for i,e in expect.items():
 r=faults.get(i,{})
 print(i,'PASS' if r.get('complete') and r.get('result')==e else r.get('reason') or 'NOT RUN or wrong result',r.get('result'),e,sep='\t')
