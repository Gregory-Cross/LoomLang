"""Join old exact archived 0592 safe summaries to new measured safe results."""
import sys,json
from pathlib import Path
q=Path(__file__).resolve().parent
old=Path(sys.argv[1])
def jsonl(p):return list(map(json.loads,p.read_text().splitlines()))
oldrows=jsonl(old/'GRID-RESULTS.jsonl')
oldp13=jsonl(old/'P13-RESULTS.jsonl')
new=jsonl(q/'RESULTS.jsonl')
def fmt(a):
 if a is None:return 'NOT RUN'
 if not a.get('complete'):
  return ('INCOMPLETE '+str(a['reason'])+'; '+str(a.get('record_bytes',''))+' B') if a.get('attempted') else 'NOT RUN after cap'
 w,c=a['paid'];return f'{w:,}/{c:,}; {a["record_bytes"]:,} B; {a["elapsed"]:.3f}s'
grid={(a['n'],a['mode'],a['arm']):a for a in oldrows if a['observer']=='ordinary'}
fold={(a.get('n'),a['mode']):a for a in new}
print('# Comparison table\nOld columns are exact bound 0592 archive (not rerun). New columns actual current source-matched E4; paid W/C, whole record bytes, wall seconds, ordinary observer. NOT RUN / INCOMPLETE are not outcomes.')
print('|n=m|claim|tuple E3|tuple E4|packed scan E4|packed fold E4|fold/scan W|fold/tuple E4 W|')
print('|--:|--|--|--|--|--|--:|--:|')
def ratio(a,b):return f'{a["paid"][0]/b["paid"][0]:.3f}' if a and b and a.get('complete') and b.get('complete') else '—'
for n in (4,8,16,32,64,128,256,512):
 for mode in ('SAT','UNSAT'):
  a,b,c=[grid.get((n,mode,k)) for k in ('tuple-e3','tuple-e4','packed-e4')];d=fold.get((n,mode))
  print('|'+ '|'.join(map(str,(n,mode,fmt(a),fmt(b),fmt(c),fmt(d),ratio(d,c),ratio(d,b))))+'|')
print('\n## Program 13 ordinary-kind code.0 only (m=3)')
print('|n|tuple E4|packed scan E4|packed SWAR E4|fold/scan W|fold/tuple W|')
print('|--:|--|--|--|--:|--:|')
pr={(a['n'],a['arm']):a for a in oldp13}
for n in (4,8,16,32,64,128,256,512):
 a,b=pr.get((n,'p13tuple-e4')),pr.get((n,'p13packed-e4'));d=fold.get((n,'plain-code0'))
 print('|'+ '|'.join(map(str,(n,fmt(a),fmt(b),fmt(d),ratio(d,b),ratio(d,a))))+'|')
