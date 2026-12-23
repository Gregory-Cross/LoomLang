from pathlib import Path
import json
P=Path(__file__).parent
# Mathematical fixture invariants, not captured model results used to derive any bound.
par={'sum':(10,1,4,0),'power':(16,1,4,12),'euclid':(6,1,4,4*7),'search':(9,1,5,0),'fib':(32,1,5,0),'nested':(6,3,8,0)}
actual={(x['task'],x['mode']):x for x in map(json.loads,(P/'RESULTS.jsonl').read_text().splitlines())}
print('task\tB\tF\tT\tR\tE_bound\tW_bound\tC_bound\tall_three_within')
for t,(v,F,T,R) in par.items():
 B=max(1,v.bit_length());p=(4*B+4).bit_length();M=5*B+3+4*p;H=max(B,4);E=1+81*(2+2*F+T+R);W=M*E;C=H*E
 ok=all(actual[t,m]['events']<=E and actual[t,m]['paid'][0]<=W and actual[t,m]['paid'][1]<=C for m in ('self','count','while'))
 print(t,B,F,T,R,E,W,C,ok,sep='\t')
