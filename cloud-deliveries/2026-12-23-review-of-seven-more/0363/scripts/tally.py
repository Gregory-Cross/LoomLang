import collections,json,re
from lib import *
import big
D=collections.Counter()
dead={'blocks','pairLoop','plain','plainPair','plainWord','pow2','weight','zeroRows','bridge'}
for l in open(B+'/cover.txt'):
    if l.startswith('silent'):
        _,w,s,*k=l.split();n=s.split(':')[0]
        D[w,'order.2 arm' if k[0]=='order.2' else 'uncalled' if w=='x' and n in dead else 'after strong' if n=='extCheck' else 'undecided' if w=='x' and s in('successor:s14','successor:s36','successor:s43','strong:s33') else 'implied']+=1
print(D,sum(D.values()));t=collections.Counter()
for s in json.load(open('../ADDED-TESTS.json')):t[s['prog'],s['claim']]+=len(s['catches']);t[s['prog'],'inputs']+=1
print(t)
P={r['key']:r for r in map(json.loads,open(B+'/arch/PREDICTIONS.jsonl'))};P.update({r['key']:r for r in map(json.loads,open(A+'/EXTENSION-PREDICTIONS.jsonl'))})
for a,k in(('golay24-strong','extended-Golay24-strong'),('golay23-ext','Golay23-extension'),('golay23-plain','Golay23-plain'),('hamming15-plain','Hamming15-plain'),('simplex15-strong','simplex15-strong'),('rm14-strong','RM1-4-strong')):print(a,'same input as the author',big.J[a][1]()==frz(P[k]['input']))
