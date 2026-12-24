from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
def rows(name):
 p=ROOT/name
 return list(map(json.loads,p.read_text().splitlines())) if p.exists() else []
G=rows('GRID-RESULTS.jsonl');P=rows('P13-RESULTS.jsonl');C=rows('CONTROLS.jsonl')
def show(x):
 if not x:return 'UNRECORDED'
 if not x.get('attempted',True):return 'NOT RUN after cap'
 if not x.get('complete'):return f"INCOMPLETE {x['reason']} ({x.get('record_bytes')} B, {x.get('elapsed')} s)"
 w,c=x['paid']
 return f"{w:,}/{c:,}; {x['record_bytes']:,}; {x['elapsed']:.3f}"
s=['# Actual bounded run grid','All complete table entries show W/C; whole record bytes; wall seconds (includes streaming digest/accounting). INCOMPLETE never a success; larger NOT RUN after cap.','| n=m | claim | tuple E3 | tuple E4 | packed E4 | packed/E4 W |','|---:|---|---|---|---|---:|']
for n in (4,8,16,32,64,128,256,512):
 for m in ('SAT','UNSAT'):
  a=[next((x for x in G if x['n']==n and x['mode']==m and x['arm']==arm and x['observer']=='ordinary'),None) for arm in ('tuple-e3','tuple-e4','packed-e4')]
  ratio=f"{a[2]['paid'][0]/a[1]['paid'][0]:.3f}" if a[1] and a[2] and a[1].get('complete') and a[2].get('complete') else '—'
  s.append('| '+str(n)+' | '+m+' | '+' | '.join(map(show,a))+' | '+ratio+' |')
s+=['','## Program 13, ordinary-kind code.0 only, m=3','| n | tuple E4 | packed E4 | packed/E4 W |','|---:|---|---|---:|']
for n in (4,8,16,32,64,128,256):
 a=[next((x for x in P if x['n']==n and x['arm']==arm),None) for arm in ('p13tuple-e4','p13packed-e4')]
 ratio=f"{a[1]['paid'][0]/a[0]['paid'][0]:.3f}" if a[0] and a[1] and a[0].get('complete') and a[1].get('complete') else '—'
 s.append('| '+str(n)+' | '+' | '.join(map(show,a))+' | '+ratio+' |')
s+=['','## Checks',f"Grid {sum(x.get('complete',False) for x in G)} complete / {sum(x.get('attempted',False) for x in G)} launched / {len(G)} logged, {sum(x.get('matches_expected',False) for x in G)} exact expected answers.",f"P13 {sum(x.get('complete',False) for x in P)} complete / {sum(x.get('attempted',False) for x in P)} launched / {len(P)} logged, {sum(x.get('matches_expected',False) for x in P)} exact expected answers.",f"Control {sum(x.get('control_pass',False) for x in C)}/{len(C)} pass."]
(ROOT/'TABLE.md').write_text('\n'.join(s)+'\n');print('\n'.join(s))
