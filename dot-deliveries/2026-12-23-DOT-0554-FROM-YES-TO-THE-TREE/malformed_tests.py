"""Frozen 5,000 exact-JSON unmetered tests, including malformed Value shapes.
No native or paid proof claim. Check ordinary prime-tag yes only."""
import sys,pathlib,json,hashlib
root=pathlib.Path(sys.argv[1]);prior=next((root/'dot-deliveries').glob('*0547*'))
s=(prior/'ast_model.py').read_text()
exec(s[:s.index('# Reuse frozen generation')])
from functools import lru_cache
s=(prior/'panel.py').read_text();exec(s[s.index('leaf={'):s.index('def cap():')])
yes=case('prime',1,0);false=case('truth',2,0);h=hashlib.sha256();count={}
for i in range(5000):
 n=i%100+2;mode=(i//100)%50
 c=cert(n) if isprime(n) else full(n,2);encoded=encode(c)
 if mode==0:v=(n,case('claim',3,0,encoded))
 elif mode==1:v=n
 elif mode==2:v=()
 elif mode==3:v=(n,)
 elif mode==4:v=(n,case('claim',3,0,encoded),0)
 elif mode==5:v=(case('truth',2,0),case('claim',3,0,encoded))
 elif mode==6:v=(n,case('foreign',3,0,encoded))
 elif mode==7:v=(n,case('claim',4,0,encoded))
 elif mode==8:v=(n,case('claim',3,1,(2,2)))
 elif mode==9:v=(n,case('claim',3,2,()))
 elif mode==10:v=(n,case('claim',3,0,n))
 elif mode==11:v=(n,case('claim',3,0,case('pcert',2,0,0)))
 elif mode==12:v=(n,case('claim',3,0,case('pcert',2,1,())))
 elif mode==13:v=(n,case('claim',3,0,case('pcert',2,1,(2,))))
 elif mode==14:v=(n,case('claim',3,0,case('pcert',2,1,(case('truth',2,0),()))))
 elif mode==15:v=(n,case('claim',3,0,case('pcert',2,1,(2,0))))
 elif mode==16:v=(n,case('claim',3,0,case('pcert',2,1,(2,(0,)))))
 elif mode==17:v=(n,case('claim',3,0,case('pcert',2,1,(2,((2,1,1),)))))
 elif mode==18:v=(n,case('claim',3,0,case('pcert',2,1,(2,((case('truth',2,0),1,1,encode(leaf)),)))))
 elif mode==19:v=(n,case('claim',3,0,case('pcert',3,0,())))
 else:
  c=cases(n)[mode-20];v=(n,case('claim',3,0,encode(c)))
 value=call(prog,'check',[v])
 accepted=(value==yes)
 expected=mode==0 and isprime(n) or mode>=20 and valid(n,c)
 assert accepted==expected,(i,v,value,expected)
 assert not accepted or isprime(n)
 count[str(mode)]=count.get(str(mode),0)+int(accepted)
 h.update(json.dumps([i,v,value,expected],separators=(',',':')).encode()+b'\n')
print(json.dumps(dict(total=5000,yes=sum(count.values()),per_mode_yes=count,sha256=h.hexdigest(),mismatch=0)))
