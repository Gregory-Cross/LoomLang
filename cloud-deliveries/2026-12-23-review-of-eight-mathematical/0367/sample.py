"""drawn inputs of the guard bank on the reference evaluator against the reviewer's evaluator: value, work, construction, events"""
from hom import *
import pickle
A,B=pickle.load(open(os.environ['BANK'],'rb')); rng=random.Random(7); P=prog()
ok=[b for b in B if b[3] and b[4]<60000]; no=[b for b in B if not b[3] and b[4]<60000]; n=0; bad=0; kinds={}
for b in rng.sample(ok,25)+rng.sample(no,75):
    m=P.run(b[1]); r=e3.native(doc(b[1])); n+=1; same=r[0]==m[0] and r[1]==e3.show(m[1]) and r[2:]==m[2:]; bad+=not same; k='accepted' if accepted(m) else e3.show(m[1]); kinds[k]=kinds.get(k,0)+1
    if not same: print(b[0],m,r)
print('compared',n,'different',bad,kinds)
