"""Generate a candidate source graph only, no starts, runs or accepted proof.
Invoke with exact bound prior generator path and owned empty output directory.
"""
from pathlib import Path
import sys,hashlib,json,subprocess
old=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=False)
s=old.read_text()
# Preserve helper ordinals 0..16 exactly. Insert one new helper at 17;
# entry main moves to 18. Only the H expression is replaced.
needle="nn,p0,a,Fp,Fm,fs,M,T,A,H,D,B,Npos,Nneg=vs('n','p','a','Fp','Fm','fs','M','T','A','H','D','B','Npos','Nneg')"
helper="""u,V,d=vs('u','V','d')
f('heightNat','u V d',eq(d,n(0),V,add(mul(add(u,n(1)),c('heightNat',add(u,n(1)),mul(n(2),V),sub(d,n(1)))),V)))
"""
assert s.count(needle)==1
s=s.replace(needle,helper+needle)
oldh="c('power',add(A,n(2)),q(nn,n(2)))"
newh="c('heightNat',add(mul(n(2),A),n(1)),mul(n(2),c('power',add(add(mul(n(2),A),n(1)),nn),nn)),q(nn,n(2)))"
assert s.count(oldh)==1
s=s.replace(oldh,newh)
assert s.count('namespace LoomE4.Poly682')==1
s=s.replace('namespace LoomE4.Poly682','namespace LoomE4.Poly692Candidate').replace('end LoomE4.Poly682','end LoomE4.Poly692Candidate')
(out/'generator.py').write_text(s)
(out/'empty-certs.json').write_text('[]\n')
subprocess.run([sys.executable,'-B',str(out/'generator.py'),str(out/'graph'),str(out/'empty-certs.json')],check=True)
print('candidate only; no start documents; no execution or adopted proof')
