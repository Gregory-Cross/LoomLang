"""Exact finite set cover by 12-bit reachability (same-mask ties smallest index)."""
import sys,json,collections
rows=[json.loads(l) for l in open(sys.argv[1]) if l.startswith('{')]
counts=collections.Counter();cover={0:()}
for r in rows:
 if not r['zero_agrees'] or r['caps']:continue
 m=r['mask']
 for j in range(12):
  if m&(1<<j):counts[j+1]+=1
 for a,b in list(cover.items()):
  k=a|m;c=b+(r['i'],)
  if k not in cover or (len(c),c)<(len(cover[k]),cover[k]):cover[k]=c
print('cases',len(rows),'baseline matches',sum(r['zero_agrees'] for r in rows),'caps',sum(bool(r['caps']) for r in rows))
print('fault counts',sorted(counts.items()),'all-covered',4095 in cover,'minimum',cover.get(4095))
if 4095 in cover:
 by={r['i']:r for r in rows}
 print('kept',json.dumps([by[i] for i in cover[4095]],separators=(',',':')))
