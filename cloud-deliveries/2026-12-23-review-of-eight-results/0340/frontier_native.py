"""The frontier's two sides on the real evaluator, grant W=C=10,000,000, records streamed and not kept."""
import sys
from own import *
from native_word import word
from frontier import parts
for a in sys.argv[1:]:
    arm,f,n=a.split(':');n=int(n);p=parts(f,n);pr=load(arm.upper()+'.json');v=p if arm=='constructor' else (p,word(p))
    r=native(pr,v,10**7,10**7);m=run(pr,v,10**7,10**7)
    if r[0]=='result':
        if arm=='constructor':
            q=[];x=m[1]
            while x: q.append(x[0]);x=x[1]
            good=tuple(q)==word(p) and r[1].count('⟨')==n+1 and [int(z) for z in re.findall(r'\d+',r[1])]==q
        else: good=r[1]=='truth.1(⟨⟩)'
    else: good=r[1]=='work'
    print(arm,f,n,r[0],'work refused' if r[0]=='stop' else 'right answer' if good else 'WRONG',*r[2:],'same as model' if r[2:5]==m[2:5] else ('DIFFERENT',m[2:5]),sep='\t',flush=True)
