"""Generate ordinary branch accounting shape from exact bound E4 Pell graph."""
import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='da406d607507a13d4b9e64f1aa8c6893639bc994e7dbc2513553a175229b6565'
defs=json.loads(b)['program']['definitions']
order=['orderNat','eqtag','isnat','mul','pair','finish','loop','main']
def E(k):return f'(.event {k})'
def seq(xs):
 if not xs:return '.empty'
 if len(xs)==1:return xs[0]
 # balanced shape to avoid excessive syntax depth
 i=len(xs)//2;return f'(.seq {seq(xs[:i])} {seq(xs[i:])})'
def choice(xs):
 if not xs:return '.empty'
 if len(xs)==1:return xs[0]
 i=len(xs)//2;return f'(.branch {choice(xs[:i])} {choice(xs[i:])})'
def expr(d,s):
 a=defs[d]['sites'][s];op=a[0];R=lambda x:expr(d,x)
 if op in ('local','literal'):return E(0)
 if op=='let':return seq([R(a[1]),R(a[2])])
 if op=='case_of':return seq([R(a[1]),choice([R(z[1])for z in a[3]]+([R(a[4])] if a[4] is not None else ['.empty']))])
 if op=='call':return seq([*(R(x)for x in a[2]),E(0),E(7) if a[1] in ('loop','finish') else a[1]+'Shape'])
 if op=='prim':return seq([*(R(x)for x in a[2]),E({'mul':1,'add':2,'sub':2,'compare':3}[a[1]])])
 if op=='get':return seq([R(a[1]),R(a[2]),E(4)])
 if op=='length':return seq([R(a[1]),E(5)])
 if op=='case':return seq([R(a[3]),E(6)])
 raise ValueError(op)
out=['import PellLedger673','namespace PellGrant673','set_option maxRecDepth 50000','set_option maxHeartbeats 30000000']
for d in order:
 f=defs[d];s=expr(d,f['root']) if 'root'in f else choice([expr(d,r['body'])for r in f['rules']]);out.append(f'def {d}Shape : Shape := {s}')
out.append('end PellGrant673');Path(sys.argv[2]).write_text('\n'.join(out)+'\n')
