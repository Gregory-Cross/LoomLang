from programs import *
from math import comb,gcd
def U(mode,sched,n,seed,body):return ['unified',mode,sched,n,seed,body]
i=V('i');s=V('carry');x=V('x');n=V('n')
def yes(a,b,tag,yes,no):return Q(CMP(a,b),'order',tag,yes,no)
def mk(task,sched):
 d={};seed=None;mode='row'
 if task=='sum':
  bound=x;seed=L(0);body=A(s,A(i,L(1)));mode='last'
 elif task=='power':
  bound=G(x,1);seed=L(1);body=C('mul',s,G(x,0));mode='last';d['mul']=mul()
 elif task=='factorial':
  bound=x;seed=L(1);body=C('mul',s,A(i,L(1)));mode='last';d['mul']=mul()
 elif task=='squares':
  bound=x;body=C('mul',i,i);d['mul']=mul()
 elif task=='prefix':
  bound=N(x);seed=L(0);body=A(s,G(x,i))
 elif task=='sieve':
  bound=x
  # Columnwise Eratosthenes marking: each d=2..k-1 writes 0 to k if k is a multiple; no primality requirement for d.
  # This does not use prime skipping; same composite mask as exhaustive marking of multiples.
  d['rem']=rem()
  d['mark']=F('k j keep',yes(V('keep'),L(0),1,L(0),yes(C('rem',V('k'),A(V('j'),L(2))),L(0),1,L(0),L(1))))
  d['prime']=F('k',Z(V('k'),L(2),L(0),L(1),U('last',sched,S(V('k'),L(2)),L(1),C('mark',V('k'),i,s))) if sched!='E3' else Z(V('k'),L(2),L(0),L(1),C('marks',V('k'),L(0),L(1))))
  if sched=='E3':d['marks']=F('k j keep',yes(V('j'),S(V('k'),L(2)),0,C('marks',V('k'),A(V('j'),L(1)),C('mark',V('k'),V('j'),V('keep'))),V('keep')))
  body=C('prime',i)
 elif task=='binomial':
  bound=A(x,L(1));d['binom']=F('n k',yes(V('k'),L(0),1,L(1),yes(V('n'),V('k'),1,L(1),A(C('binom',S(V('n'),L(1)),S(V('k'),L(1))),C('binom',S(V('n'),L(1)),V('k'))))))
  body=C('binom',x,i)
 elif task=='search':
  # Result first index, length sentinel. A counted loop stutters when already found.
  bound=N(G(x,0));seed=bound;mode='last'
  body=yes(s,N(G(x,0)),1,yes(G(G(x,0),i),G(x,1),1,i,s),s)
 elif task=='fib':
  bound=x;seed=T(L(0),L(1));body=T(G(s,1),A(G(s,0),G(s,1)));mode='last'
 else:raise ValueError(task)
 if sched!='E3':d['main']=F('x',U(mode,sched,bound,seed,body));return d
 # Generic recursion preserving mathematical result. E3 row is chain (head,tail), not flat row.
 if task=='search':
  d['scan']=F('x i n',yes(i,n,0,yes(G(G(x,0),i),G(x,1),1,i,C('scan',x,A(i,L(1)),n)),n));d['main']=F('x',C('scan',x,L(0),bound));return d
 if mode=='last':
  d['step']=F('x i carry',body)
  d['go']=F('x i n carry',yes(i,n,0,C('go',x,A(i,L(1)),n,C('step',x,i,s)),s))
  d['main']=F('x',C('go',x,L(0),bound,seed));return d
 if seed is None:
  d['step']=F('x i',body)
  d['go']=F('x i n',yes(i,n,0,T(C('step',x,i),C('go',x,A(i,L(1)),n)),L([])))
  d['main']=F('x',C('go',x,L(0),bound))
 else:
  d['step']=F('x i carry',body)
  d['go']=F('x i n carry',yes(i,n,0,B('new',C('step',x,i,s),T(V('new'),C('go',x,A(i,L(1)),n,V('new')))),L([])))
  d['main']=F('x',C('go',x,L(0),bound,seed))
 return d
FIX={'sum':(4,10),'power':([2,4],16),'factorial':(5,120),'squares':(5,[0,1,4,9,16]),'prefix':([2,1,4],[2,3,7]),'sieve':(10,[0,0,1,1,0,1,0,1,0,0]),'binomial':(5,[1,5,10,10,5,1]),'search':([[8,3,7,3,9],7],2),'fib':(5,[5,8])}
ROWS={'squares','prefix','sieve','binomial'}
