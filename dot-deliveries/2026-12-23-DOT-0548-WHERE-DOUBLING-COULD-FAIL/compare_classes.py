"""Compare two independently authored exact target maps on common completed widths."""
import json,sys,pathlib
p=pathlib.Path(sys.argv[1])
def loadCpp(f):
 s=f.read_text().splitlines()
 assert s[-1].endswith('status EXACT_CLASS'),('not complete',f)
 d={int(a[1]):int(a[2]) for l in s if (a:=l.split())[0]=='T'}
 assert len(d)==sum(l.startswith('T ') for l in s)
 return d
def loadPy(f):
 a=json.loads(f.read_text().splitlines()[-1]);assert 'targets' in a
 return {int(k):v for k,v in a['targets'].items()}
def check(d,E,W):
 z={n:e for n,e in d.items() if n.bit_length()<=W and e<=E}
 bad=[(n,e,z.get(n//2)) for n,e in z.items() if n>1 and n%2==0 and z.get(n//2,E+1)>e]
 return len(z),sum(n%2==0 for n in z),bad
def compare(a,b,E,W):
 a={n:e for n,e in a.items() if n.bit_length()<=W and e<=E};b={n:e for n,e in b.items() if n.bit_length()<=W and e<=E}
 mis=[(n,a.get(n),b.get(n)) for n in sorted(set(a)|set(b)) if a.get(n)!=b.get(n)]
 print('E',E,'W',W,'A',len(a),'B',len(b),'mismatches',len(mis),'first',mis[:3])
 print('A check',check(a,E,W),'B check',check(b,E,W))
 return not mis
if (p/'E11.log').exists() and (p/'E11.log').read_text().strip().endswith('status EXACT_CLASS'):
 a=loadCpp(p/'E11.log');b=loadPy(p/'reader-E11.jsonl');assert compare(a,b,11,26)
if (p/'E12.log').exists() and (p/'E12.log').read_text().strip().endswith('status EXACT_CLASS'):
 a=loadCpp(p/'E12.log');b=loadPy(p/'reader-E12-W24.jsonl');assert compare(a,b,12,24)
 print('lead full E12',check(a,12,28))
 if (p/'reader-E12-R2.jsonl').exists():assert compare(a,loadPy(p/'reader-E12-R2.jsonl'),12,28)
if len(sys.argv)>2:
 old=loadPy(pathlib.Path(sys.argv[2]))
 a=loadPy(p/'reader-E11.jsonl');assert compare(a,old,10,24)
