"""Three planted faults on the reference evaluator, plus the three guards that only stop endless runs.
usage: planted.py AUTHOR_DIR LOOMRUN_DIR"""
import sys
sys.path.append(sys.argv[2]);import loomrun
from mutants import *
X={x['id']:x for x in EXTRA}
def grab(d,sub):
    c=sorted([k for k in G if k[0]==d and sub in k[1]],key=lambda k:len(k[1]))[0];return mutate('true',d,G[c])
for d,sub,i in(('f_claim','f_monic(get(payloadb0,one))','constant-second-factor'),('f_irred','f_top(f)','padded-modular-factor'),('f_resvalid','compare(get(a,zero),p)','unreduced-coefficient')):
    m=grab(d,sub);v=val(X[i]['value']);r,W,C,E=metered(m,v);e=loomrun.run(start(m,v,W,C));print(d,sub,'removed:',i,'->',e['status'],e.get('result'),e['paid'],[W,C])
for d,sub,i in(('f_valid','q_isint(get(a,zero))','unsigned-inner-coefficient-shifted'),('f_monic','[compare(q_nat_eq(length(a),zero)','empty-polynomial'),('f_irred','[compare(q_nat_eq(length(f),zero)','modular-factor-empty')):
    m=grab(d,sub);v=val(X[i]['value']);e=loomrun.run(start(m,v,20000,20000));print(d,sub,'removed:',i,'-> grant 20000/20000',e['status'],e['paid'],'model',compile_fast(m)(v,300000))
