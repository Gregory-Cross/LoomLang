from h import *
import re
def ask(path,val):
    s=re.sub(r'(?m)^input.*$','input '+val,open(path).read()); s=re.sub(r'(?m)^grant.*$','grant 900000 90000',s); return t(s,tail=False)[0]
S=sys.argv[1]
for w in 'mp':
    bad=0
    for n in [1,2,3,4,6,7,16,28,30,36,49,60,97,100,120]:
        bad+= ask(f'{S}/trial/{w}/d-first.loom',str(n))!=str(sum(n%i==0 for i in range(1,n+1)))
    for tt,k in [((),0),((0,),0),((5,),6),((5,7,7),7),((1,2,3,4),4),((1,2,3,4),1),((9,9,9),9),((2**70,1),2**70),((1,2,3),0),((3,1,3,1),1),((0,0,1),1),((8,),8),((7,6,5),5),((7,6,5),8),((1,),0)]:
        want='"option.1(%d)"'%tt.index(k) if k in tt else '"option.0(⟨⟩)"'
        bad+= ask(f'{S}/trial/{w}/f-first.loom',f'<<{", ".join(map(str,tt))}>, {k}>')!=want
    print(w,'first versions, 15 + 15 inputs of mine, wrong:',bad)
