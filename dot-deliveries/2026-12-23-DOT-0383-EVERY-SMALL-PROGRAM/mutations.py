"""Model-only faults, no unsafe code or native changes."""
from compare import readplan,enc
from model import model,MUTANTS
from collections import Counter
import json,sys
P=readplan()
m=[set() for _ in P];first={};size={}
for i,(n,k,ast,d,obs) in sorted(enumerate(P),key=lambda x:(x[1][0],x[0])):
    base=model(d,obs)
    for f in MUTANTS:
        try:v=model(d,obs,f)
        except Exception as e:v={'exception':repr(e)}
        if v!=base:
            m[i].add(f)
            if f not in first:first[f]={'n':n,'i':i,'key':k,'observer':obs,'ast':ast,'base':base,'mutant':v}
left=set(first);chosen=[]
while left:
    i=max(range(len(P)),key=lambda j:(len(m[j]&left),-P[j][0],-j))
    newly=sorted(m[i]&left)
    chosen.append({'i':i,'key':P[i][1],'observer':P[i][-1],'n':P[i][0],'ast':P[i][2],'detects':sorted(m[i]),'new':newly})
    left-=m[i]
# 100 distinct documents (not purchases), diversify cover by new outcome and syntax as far as possible
used={x['key'] for x in chosen}; test=list(chosen)
for i,(n,k,ast,d,obs) in sorted(enumerate(P),key=lambda x:(x[1][0],x[0])):
    if k in used:continue
    if d['context']['schedule']!='no-external-interruption' or '-G' in k or obs!='linked-exact':continue
    test.append({'i':i,'key':k,'observer':obs,'n':n,'ast':ast,'detects':sorted(m[i]),'new':[]});used.add(k)
    if len(test)>=100:break
assert len(test)==100 and len({x['key'] for x in test})==100
D={'mutants':list(MUTANTS),'detected':len(first),'not_detected':sorted(set(MUTANTS)-set(first)),'first':first,'greedy_cover':chosen,'hundred':test}
open(sys.argv[1],'wb').write(enc(D)+b'\n')
print('mutants',len(first),'of',len(MUTANTS),'cover',len(chosen),'not seen',D['not_detected'])
