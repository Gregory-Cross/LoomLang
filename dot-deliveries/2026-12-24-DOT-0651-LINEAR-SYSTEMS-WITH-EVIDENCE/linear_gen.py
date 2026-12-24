"""Resolved E4 checker source. Uses exact bound signed+fraction library prefix.
Checker is mathematical witness validation; no solver inside checker."""
import pathlib,sys,json
Q=pathlib.Path(sys.argv[1]);D=pathlib.Path(__file__).parent
P1=next((Q/'inputs/dot-deliveries').glob('*0641*'));P7=next((Q/'inputs/dot-deliveries').glob('*0647*'))
sys.path[:0]=[str(P7),str(P1)]
import fraction_gen as F
import generate as old
V,N,P,C,L,T,S,Qcase,B,Z,LT,Y=(old.V,old.N,old.P,old.C,old.L,old.T,old.S,old.Q,old.B,old.Z,old.LT,old.Y)
from generate import start,signed
# Bound generator is plain and supports no length. Reuse exact source with one
# additional syntactic row; no changes to existing prefix generation.
s=(P1/'generate.py').read_text()
s=s[:s.index('# build private public data starts')]
needle="elif kind=='get':v=['get',child(e[1]),child(e[2])]"
assert needle in s
s=s.replace(needle,needle+"\n   elif kind=='length':v=['length',child(e[1])]")
ns={};exec(compile(s,'graph651-author-extension','exec'),ns);graph=ns['graph']
G=lambda x,i:('get',x,N(i)if isinstance(i,int)else i)
LEN=lambda x:('length',x)
A=lambda a,b:P('add',a,b)
S1=lambda a:P('sub',a,N(1))
EQ=lambda a,b,yes,no:B(a,b,1,yes,no)
GT0=lambda a,yes,no:B(a,N(0),2,yes,no)
IS1=lambda a,yes,no:EQ(a,N(1),yes,no)
TRUE=N(1);FALSE=N(0)
SZ=lambda: C('fromNat',N(0))
FZ=lambda:T(SZ(),N(1))
AND=lambda a,b:IS1(a,b,FALSE)
n,m,i,j,BM,row,w,d,Dn,tag,x,acc,z,qr,nxt=map(V,['n','m','i','j','B','row','w','d','D','tag','x','acc','z','qr','nxt'])
# Typed signed valid, natural payload via compare, negative zero refused.
def checkers(arm):
 l=[]
 def f(name,args,body):l.append((name,args,body))
 # Signed values: actual correct canonical tag, Nat payload with sign condition.
 f('sigOK',['x'],Y(x,EQ(V('a'),V('a'),TRUE,FALSE),GT0(V('a'),TRUE,FALSE)))
 if arm=='F':
  f('cellOK',['x'],EQ(LEN(x),N(2),AND(C('sigOK',G(x,0)),GT0(G(x,1),EQ(C('gcdNat',C('abs',G(x,0)),G(x,1)),N(1),TRUE,FALSE),FALSE)),FALSE))
  zero=FZ;plus='fracAdd';times='fracMul';cmp='fracCmp'
 else:
  f('cellOK',['x'],C('sigOK',x));zero=SZ;plus='add';times='multiply';cmp='compare'
 f('vecOK',['x','i'],Z(i,TRUE,L('j',S1(i),IS1(C('cellOK',G(x,j)),C('vecOK',x,j),FALSE))))
 f('rowsOK',['B','n','i'],Z(i,TRUE,L('j',S1(i),L('row',G(BM,j),EQ(LEN(row),A(n,N(1)),IS1(C('vecOK',row,A(n,N(1))),C('rowsOK',BM,n,j),FALSE),FALSE)))))
 f('rowDot',['row','w','i','acc'],Z(i,acc,L('j',S1(i),C('rowDot',row,w,j,C(plus,acc,C(times,G(row,j),G(w,j)))))))
 f('colDot',['B','w','j','i','acc'],Z(i,acc,L('z',S1(i),C('colDot',BM,w,j,z,C(plus,acc,C(times,G(G(BM,z),j),G(w,z)))))))
 def eqval(a,b,yes,no):
  return ('choose',C(cmp,a,b),'order',[(1,None,yes)],no)
 rhs=G(row,n) if arm=='F' else C('multiply',G(row,n),C('fromNat',d))
 f('yesRows',['B','w','n','d','i'],Z(i,TRUE,L('j',S1(i),L('row',G(BM,j),eqval(C('rowDot',row,w,n,zero()),rhs,C('yesRows',BM,w,n,d,j),FALSE)))))
 f('noCols',['B','w','m','i'],Z(i,TRUE,L('j',S1(i),eqval(C('colDot',BM,w,j,m,zero()),zero(),C('noCols',BM,w,m,j),FALSE))))
 # Input: [n, rows, matrix-scale D, evidence kind, witness, witness scale d].
 # Fraction arm has both scales one, and stores canonical rational cells and witness.
 shape=AND(C('rowsOK',BM,n,m),EQ(LEN(w),n,IS1(C('vecOK',w,n),C('yesRows',BM,w,n,d,m),FALSE),FALSE))
 no=AND(C('rowsOK',BM,n,m),EQ(LEN(w),m,IS1(C('vecOK',w,m),IS1(C('noCols',BM,w,m,n),eqval(C('colDot',BM,w,n,m,zero()),zero(),FALSE,N(2)),FALSE),FALSE),FALSE))
 decision=EQ(tag,N(1),shape,EQ(tag,N(2),no,FALSE))
 main=L('n',G(x,0),L('B',G(x,1),L('D',G(x,2),L('tag',G(x,3),L('w',G(x,4),L('d',G(x,5),L('m',LEN(BM),GT0(Dn,GT0(d,decision,FALSE),FALSE))))))))
 f('main',['x'],EQ(LEN(x),N(6),main,FALSE))
 return l
def build(defs,entry='main'):
 p=graph(F.LIB+F.FR+defs,entry=entry);oldlib=json.loads((P7/'library.json').read_text())
 for n,v in oldlib['program']['definitions'].items():assert p['program']['definitions'][n]==v,n
 for k,v in oldlib['pool'].items():assert p['pool'][k]==v,k
 assert p['declarations']==oldlib['declarations'];return p
if __name__=='__main__':
 for arm in ['I','F']:
  p=build(checkers(arm));(D/f'checker-{arm}.json').write_text(json.dumps(p,separators=(',',':'),ensure_ascii=False)+'\n')
  print(arm,len(p['program']['definitions']),sum(len(v['sites'])for v in p['program']['definitions'].values()))
