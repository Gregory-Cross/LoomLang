from pathlib import Path
import sys
p=Path(sys.argv[1])
def get(arm):return {l.split()[0]:l.split()[1:] for l in (p/arm/'pins.txt').read_text().splitlines()}
a,b,c=map(get,['base','weak','benign']);assert len(a)==20 and a.keys()==b.keys()==c.keys()
print('| theorem | weak | benign | defs base/weak/benign | closure base/weak/benign |')
print('|---|---|---|---|---|')
for n in sorted(a):
 print('|',n,'|','MOVE' if a[n]!=b[n] else 'STABLE','|','MOVE' if a[n]!=c[n] else 'STABLE','|','/'.join(x[n][1] for x in (a,b,c)),'|','/'.join(x[n][2] for x in (a,b,c)),'|')
print('\nWeak move:',sum(a[n]!=b[n] for n in a),'of 20; benign move:',sum(a[n]!=c[n] for n in a),'of 20.')
