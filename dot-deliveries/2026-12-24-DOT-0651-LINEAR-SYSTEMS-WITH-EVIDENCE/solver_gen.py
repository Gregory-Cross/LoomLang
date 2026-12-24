"""Ordinary exact fraction Gaussian elimination, forward elimination/back substitution.
Solver uses linked rows without converting/rebuilding whole dense arrays; skip zeros.
Only square nonsingular benchmark interface. No evidence supplied to it.
"""
from linear_gen import *
r,p,rs,rest,sol,factor,tail,h,ans=map(V,['r','p','rs','rest','sol','factor','tail','h','ans'])
OF=lambda a:('case','option',1,a)
NONE=Qcase('option',0)
E=lambda a:EQ(LEN(a),N(0),TRUE,FALSE)
EMPTY=T()
HEAD=lambda a:G(a,0)
TAIL=lambda a:G(a,1)
CONS=lambda a,b:T(a,b)
def opt(v,binder,yes,no=NONE):return ('choose',v,'option',[(1,binder,yes)],no)
def zero(a,yes,no):return Y(G(a,0),Z(V('a'),yes,no),no)
defn=[]
def def_(n,args,body):defn.append((n,args,body))
# Pick first nonzero pivot; preserve skipped rows in remaining list.
skip=opt(C('pivotPick',TAIL(rs)),'v',OF(T(G(V('v'),0),CONS(r,G(V('v'),1)))))
pick=zero(HEAD(r),skip,OF(T(r,TAIL(rs))))
def_('pivotPick',['rs'],EQ(LEN(rs),N(0),NONE,L('r',HEAD(rs),pick)))
# subtract scaled pivot tail from row tail, skipping if pivot coefficient zero.
def_('rowElimTail',['r','p','factor'],EQ(LEN(r),N(0),EMPTY,
 CONS(zero(HEAD(p),HEAD(r),C('fracSub',HEAD(r),C('fracMul',factor,HEAD(p)))),
      C('rowElimTail',TAIL(r),TAIL(p),factor))))
def_('oneElim',['r','p'],zero(HEAD(r),TAIL(r),
 opt(C('fracDiv',HEAD(r),HEAD(p)),'factor',C('rowElimTail',TAIL(r),TAIL(p),factor))))
def_('allElim',['rs','p'],EQ(LEN(rs),N(0),EMPTY,
 CONS(C('oneElim',HEAD(rs),p),C('allElim',TAIL(rs),p))))
# Back substitute dot of pivot tail (coefficients+rhs) and solution tail; return rhs - dot.
def_('backValue',['r','sol','acc'],EQ(LEN(sol),N(0),C('fracSub',HEAD(r),acc),
 C('backValue',TAIL(r),TAIL(sol),
  zero(HEAD(r),acc,C('fracAdd',acc,C('fracMul',HEAD(r),HEAD(sol)))))))
# Recursion removes one row and one column. Option none for missing pivot.
finish=opt(C('fracDiv',C('backValue',TAIL(p),sol,FZ()),HEAD(p)),'ans',OF(CONS(ans,sol)))
rec=opt(C('solveRows',C('allElim',rest,p),S1(n)),'sol',finish)
picked=L('p',G(V('v'),0),L('rest',G(V('v'),1),rec))
def_('solveRows',['rs','n'],Z(n,OF(EMPTY),opt(C('pivotPick',rs),'v',picked)))
# explicit input (n, linked rows); return option of linked canonical solution
def_('solverMain',['x'],C('solveRows',G(x,1),G(x,0)))
if __name__=='__main__':
 p=build(defn,'solverMain');(D/'solver.json').write_text(json.dumps(p,separators=(',',':'),ensure_ascii=False)+'\n')
 print('solver defs',len(defn),'sites',sum(len(p['program']['definitions'][n]['sites'])for n,_,_ in defn))
