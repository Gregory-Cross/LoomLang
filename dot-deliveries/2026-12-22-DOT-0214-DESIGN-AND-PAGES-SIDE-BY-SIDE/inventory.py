"""Line-addressed inventory only; no repository code imported or executed."""
from pathlib import Path
import re
from collections import Counter
p=Path(__file__).resolve().parents[1]
d=(p/'inputs/docs/design/DESIGN.md').read_text().splitlines()
s='0'
units=[]
i=0
while i<len(d):
 l=d[i].strip()
 m=re.match(r'\*\*§(\d+\.\d+)',l)
 if m:s=m.group(1)
 if l.startswith(('#','<a id=')) or not l:
  i+=1;continue
 start=i
 if l.startswith('```'):
  i+=1
  while i<len(d) and not d[i].startswith('```'): i+=1
  i=min(i+1,len(d))
 elif l.startswith('|') or l.startswith('- ') or re.match(r'^\d+\. ',l) or m:
  i+=1
 else:
  i+=1
  while i<len(d) and d[i].strip() and not re.match(r'^(?:#|<a id=|\*\*§|\||- |\d+\. |```)',d[i]):i+=1
 units.append((s,start+1,i,' '.join(d[start:i]).strip()))
# Reclassify by interval intersection; no claim that this adjudicates every sentence.
import csv
maps=list(csv.DictReader((p/'delivery/MAP.tsv').open(),delimiter='\t'))
ranges=[]
for row in maps:
 for rr in row['lines'].split(','):
  rr=rr.strip()
  if re.fullmatch(r'\d+(-\d+)?',rr):
   a,b=(map(int,rr.split('-')) if '-' in rr else (int(rr),int(rr)))
   assert 1<=a<=b<=len(d),row
   ranges.append((a,b,row['id']))
  else: raise ValueError(rr)
assert len({r['id'] for r in maps})==len(maps)
pure_plans={249,264,431,432,1081,2489}
counts=Counter()
with (p/'delivery/CENSUS.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 w.writerow(['section','start','end','classification','intersection_row_ids'])
 for s,a,b,t in units:
  ids=sorted(set(j for x,y,j in ranges if x<=b and y>=a))
  if a>=2888:
   c='TEST-INDEX-ITEM' if t.startswith('- ') else 'TEST-INDEX-OTHER'
  elif a>=2680:c='OPEN-INDEX'
  elif a==b and a in pure_plans:c='PURE-PLAN-OR-TEST'
  elif ids:c='MAP-INTERSECTION'
  else:c='UNREVIEWED-SEPARATELY'
  counts[c]+=1
  w.writerow([s,a,b,c,','.join(ids)])
print('UNITS',len(units),'LINES',len(d))
for k,v in sorted(counts.items()):print(k,v)
print('MAP',len(maps),dict(Counter(r['disposition'] for r in maps)))
q=list(csv.DictReader((p/'delivery/QUOTES.tsv').open(),delimiter='\t'))
for r in q:
 line=(p/'inputs'/r['file']).read_text().splitlines()[int(r['line'])-1]
 assert r['literal'] in line,r
print('QUOTES',len(q),'all exact line substrings')
print('REVERSE',len(list(csv.DictReader((p/'delivery/REVERSE.tsv').open(),delimiter='\t'))))
