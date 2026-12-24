from pathlib import Path
from collections import Counter
root=Path('inputs/dot-deliveries')
pats=[('frame simplification','rw [sem_'),('option bind','Option.bind_some'),('primitive expression','primEvent .'),('case split','by_cases h:'),('recursive rank','termination_by'),('tuple read','getEvent'),('quote','Quote'),('run bridge','value_of_run')]
print('| package | modules | bytes | '+ ' | '.join(x[0] for x in pats)+' | repeated identical nonblank lines, excess bytes |')
print('|---'+'|---'*11+'|')
for d in sorted(root.glob('*')):
 if not any(x in d.name for x in ['0595','0596','0600','0604']):continue
 fs=sorted(d.glob('*.lean')) if '0595' not in d.name else sorted((d/'proof').glob('*.lean'))
 lines=[line for f in fs for line in f.read_text().splitlines(True)]
 row=[d.name.split('-DOT-')[1].split('-')[0],str(len(fs)),str(sum(f.stat().st_size for f in fs))]
 for _,p in pats:
  hit=[l for l in lines if p in l]
  row.append(f'{len(hit)}/{sum(len(l.encode()) for l in hit)}')
 hit=Counter(l for l in lines if l.strip())
 row.append(str(sum((n-1)*len(l.encode()) for l,n in hit.items())))
 print('| '+' | '.join(row)+' |')
