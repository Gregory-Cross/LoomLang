"""Independent update of prior direct mathematical fraction recurrences (not source graph)."""
import json,sys
from pathlib import Path
import price_recurrences as pr
import integer_prices as zc
from library import unpack,bt
from panel import pgcdentry
sys.setrecursionlimit(18000)
D=Path(__file__).resolve().parent.parent
ROOT=D.parent/'inputs/dot-deliveries/2026-12-22-DOT-0310-FRACTIONS-IN-EDITION-3'
oldmul=zc.nmul
R,plus,K=zc.R,zc.plus,zc.K
def newmul(a,b):
 if not a or not b:return oldmul(a,b)
 return plus(R(4),K(a,0),K(b,0),R(2),K(a,b),R(8),zc.ladder(min(a,b),1,max(a,b)))
def H(n):return (0,0) if n==1 else plus(R(5),(1+bt(n),bt(n)),K(n,n),K(1,1))
def arity(op):return 1 if op in ('fromint','read','neg','inv','harmeach','harmfinal') else 5 if op in ('checkadd','checkmul') else 6 if op=='solve' else 2
def val(r):
 if r['cohort'] in ('pair','valid-check','unary','raw'):return pr.entry(r['op'],unpack(r['payload']))
 if r['cohort']=='harmonic':return pr.harmonic(r['op'],r['payload'])
 if r['op']=='gcd' and r['cohort']=='gcd':return pgcdentry(*unpack(r['payload']))
 return None
priced={r['key']:r for r in map(json.loads,(D/'historical-repriced.jsonl').read_text().splitlines()) if r['kind']=='fraction'}
rs=[json.loads(l) for f in sorted(ROOT.glob('PREDICTIONS-*.jsonl')) for l in f.read_text().splitlines()]
from collections import Counter
cnt=Counter();results=[]
for r in rs:
 zc.nmul=oldmul;old=val(r)
 if old is None:continue
 assert old==(r['W'],r['C']),(r['key'],old,r['W'],r['C'])
 zc.nmul=newmul;new=val(r);new=plus(new,H(arity(r['op'])))
 assert new==tuple(priced[r['key']]['prices']['F'][:2]),(r['key'],new,priced[r['key']]['prices']['F'])
 cnt[r['cohort']]+=1;results.append(dict(key=r['key'],cohort=r['cohort'],old=old,new=new))
(D/'direct-fraction-prices.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in results))
print('independent prior closed recurrences',len(results),dict(cnt),'exact old/new matches')
