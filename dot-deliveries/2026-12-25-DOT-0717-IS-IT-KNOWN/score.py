import csv, pathlib, collections, re
p=pathlib.Path(__file__).resolve().parent
for rd in (1,2):
 rows=list(csv.DictReader((p/f'KEY-R{rd}.tsv').open(),delimiter='\t'))
 key={r['ID']:r['Truth'] for r in rows}
 outcomes={}
 for f in sorted(p.glob(f'READER-R{rd}*.md')):
  for line in f.read_text().splitlines():
   m=re.match(r'^\|\s*(\d{2})\s*\|\s*(?:\*\*)?(KNOWN|NOT FOUND|FALSE)(?:\*\*)?',line)
   if not m: m=re.match(r'^##\s+(\d{2})\s+[—–-]\s+(KNOWN|NOT FOUND|FALSE)',line)
   if not m: continue
   i,v=m.groups(); assert i in key and i not in outcomes,(f,i)
   outcomes[i]={'KNOWN':'K','NOT FOUND':'O','FALSE':'F'}[v]
 print('round',rd,'assigned',len(key),'scored',len(outcomes),'missing',sorted(set(key)-set(outcomes)))
 for name,truth in [('frozen',key),('date-adjusted',{**key,**({'09':'F'} if rd==1 else {})})]:
  matrix=collections.Counter((truth[i],o) for i,o in outcomes.items())
  print(name,dict(sorted(matrix.items())))
  k=[i for i in outcomes if truth[i]=='K']; nf=[i for i,o in outcomes.items() if o=='O']
  print('known missed',sum(outcomes[i]!='K' for i in k),'/',len(k),'known among not found',sum(truth[i]=='K' for i in nf),'/',len(nf),'wrong not found',sum(truth[i]!='O' for i in nf),'/',len(nf))
