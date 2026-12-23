"""Resolved-lexical AST generator. All algorithm computation in the modeled language."""
import json
from pathlib import Path
P=Path(__file__).parent
V=lambda s:['var',s]
L=lambda x:['lit',x]
C=lambda n,*xs:['call',n,*xs]
A=lambda a,b:['add',a,b]
S=lambda a,b:['sub',a,b]
G=lambda a,b:['get',a,b]
N=lambda a:['length',a]
T=lambda *a:['tuple',*a]
B=lambda v,a,b:['let',v,a,b]
Q=lambda a,b,l,e,g:['choose',['compare',a,b],'order',[[0,l],[1,e],[2,g]],None]
IFLT=lambda a,b,y,n:Q(a,b,y,n,n)
IFEQ=lambda a,b,y,n:Q(a,b,n,y,n)
def fn(ps,body):return {'params':ps.split(),'body':body}
def buildmode(d,mode,tag,cell,extras):
 ps=['n']+extras;z=[V(x) for x in extras];row='row_'+tag;go='go_'+tag
 if mode=='table':d[row]=fn(' '.join(ps),['table','i',V('n'),C(cell,V('i'),*z)])
 elif mode=='chain':
  d[row]=fn(' '.join(ps),C(go,L(0),V('n'),*z))
  d[go]=fn(' '.join(['i','n']+extras),IFLT(V('i'),V('n'),T(C(cell,V('i'),*z),C(go,A(V('i'),L(1)),V('n'),*z)),L([])))
 else:
  d[row]=fn(' '.join(ps),C(go,L(0),V('n'),L([]),*z))
  d[go]=fn(' '.join(['i','n','acc']+extras),IFLT(V('i'),V('n'),C(go,A(V('i'),L(1)),V('n'),['append',V('acc'),C(cell,V('i'),*z)],*z),V('acc')))
 return row
def mul():
 # Returning recursion, zero-factor short. Each operation uses normal E3 tariff.
 return fn('a b',IFEQ(V('b'),L(0),L(0),A(V('a'),C('mul',V('a'),S(V('b'),L(1))))))
def program(task,mode):
 d={};x=V('x');i=V('i');n=V('n')
 if task=='squares':
  d['mul']=mul();d['cell']=fn('i',C('mul',i,i));row=buildmode(d,mode,'outer','cell',[]);d['main']=fn('x',C(row,x))
 elif task=='matrix':
  d['mul']=mul()
  # dot(t,k,row,B,j): if t==k return0 else product + recursive sum
  d['dot']=fn('t k r B j',IFLT(V('t'),V('k'),A(C('mul',G(V('r'),V('t')),G(G(V('B'),V('t')),V('j'))),C('dot',A(V('t'),L(1)),V('k'),V('r'),V('B'),V('j'))),L(0)))
  d['mcell']=fn('j r B k',C('dot',L(0),V('k'),V('r'),V('B'),V('j')))
  inner=buildmode(d,mode,'inner','mcell',['r','B','k'])
  d['arow']=fn('i A B cols k',C(inner,V('cols'),G(V('A'),i),V('B'),V('k')))
  outer=buildmode(d,mode,'outer','arow',['A','B','cols','k'])
  d['main']=fn('x',B('A',G(x,L(0)),B('B',G(x,L(1)),B('cols',G(x,L(2)),C(outer,N(V('A')),V('A'),V('B'),V('cols'),N(V('B')))))))
 elif task=='poly':
  d['coef']=fn('i A',IFLT(i,N(V('A')),G(V('A'),i),L(0)))
  d['cell']=fn('i A B',A(C('coef',i,V('A')),C('coef',i,V('B'))))
  row=buildmode(d,mode,'outer','cell',['A','B'])
  d['max']=fn('a b',IFLT(V('a'),V('b'),V('b'),V('a')))
  d['main']=fn('x',B('A',G(x,L(0)),B('B',G(x,L(1)),C(row,C('max',N(V('A')),N(V('B'))),V('A'),V('B')))))
 elif task=='sieve':
  # Transpose proper-divisor incidence: each i determines if any d in [2,i) marks i.
  # This enumerates columns, not stateful Eratosthenes; no host primality operation.
  d['rem']=fn('a d',IFLT(V('a'),V('d'),V('a'),C('rem',S(V('a'),V('d')),V('d'))))
  d['unmarked']=fn('i d',IFLT(V('d'),i,IFEQ(C('rem',i,V('d')),L(0),L(0),C('unmarked',i,A(V('d'),L(1)))),L(1)))
  d['cell']=fn('i',IFLT(i,L(2),L(0),C('unmarked',i,L(2))))
  row=buildmode(d,mode,'outer','cell',[]);d['main']=fn('x',C(row,x))
 elif task=='reverse':
  d['cell']=fn('i A n0',G(V('A'),S(S(V('n0'),L(1)),i)))
  row=buildmode(d,mode,'outer','cell',['A','n0'])
  d['main']=fn('x',B('n',N(x),C(row,n,x,n)))
 elif task=='sort':
  # stable rank: count pairs (value,index) lexicographically smaller; find index with requested rank.
  d['isbefore']=fn('v j target k',Q(V('v'),V('target'),L(1),IFLT(V('j'),V('k'),L(1),L(0)),L(0)))
  d['rank']=fn('j n A k target',IFLT(V('j'),n,A(C('isbefore',G(V('A'),V('j')),V('j'),V('target'),V('k')),C('rank',A(V('j'),L(1)),n,V('A'),V('k'),V('target'))),L(0)))
  d['find']=fn('k n A r',IFLT(V('k'),n,IFEQ(C('rank',L(0),n,V('A'),V('k'),G(V('A'),V('k'))),V('r'),T(G(V('A'),V('k')),V('k')),C('find',A(V('k'),L(1)),n,V('A'),V('r'))),L([])))
  d['cell']=fn('i A n0',C('find',L(0),V('n0'),V('A'),i))
  row=buildmode(d,mode,'outer','cell',['A','n0']);d['main']=fn('x',B('n',N(x),C(row,n,x,n)))
 else:raise ValueError(task)
 return d
fixtures={
 'squares':(4,[0,1,4,9]),
 'matrix':([[[1,2,3],[4,5,6]],[[7,8],[9,10],[11,12]],2],[[58,64],[139,154]]),
 'poly':([[1,2,3],[4,5]],[5,7,3]),
 'sieve':(10,[0,0,1,1,0,1,0,1,0,0]),
 'reverse':([3,1,4,1],[1,4,1,3]),
 'sort':([3,1,4,1],[[1,1],[1,3],[3,0],[4,2]])}
def create():
 p=P/'programs';p.mkdir(exist_ok=True)
 for task,(arg,expected) in fixtures.items():
  for mode in ['chain','append','table']:
   d=program(task,mode);(p/(task+'-'+mode+'.json')).write_text(json.dumps({'task':task,'mode':mode,'input':arg,'definitions':d},ensure_ascii=False,separators=(',',':'))+'\n')
if __name__=='__main__':create()
