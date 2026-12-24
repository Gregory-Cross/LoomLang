"""Pure source generation using bound 0641 resolved-graph generator.
Original signed prefix compared bytewise at definition and pool-entry level.
"""
import sys,pathlib,json,copy
Q=pathlib.Path(sys.argv[1]);P64=next((Q/'inputs/dot-deliveries').glob('*0641*'));sys.path.insert(0,str(P64))
from generate import V,N,P,C,L,G,T,S,Q as Qcase,B,Z,LT,Y,LIB,graph,start,signed,add,sub,mul,cmp
D=pathlib.Path(__file__).parent
A=lambda a:C('abs',a)
FN=lambda a:C('fromNat',a)
NEG=lambda a:C('negate',a)
SM=lambda a,b:C('multiply',a,b)
SA=lambda a,b:C('add',a,b)
SS=lambda a,b:C('subtract',a,b)
SC=lambda a,b:C('compare',a,b)
DVM=lambda a,b:P('divmod',a,b)
QU=lambda a,b:G(DVM(a,b),0)
REM=lambda a,b:G(DVM(a,b),1)
OF=lambda x:('case','option',1,x)
NONE=Qcase('option',0)
a,b,n,d,x,y,g,q,r,i,acc,arr,v,m,h=map(V,['a','b','n','d','x','y','g','q','r','i','acc','arr','v','m','h'])
FR=[]
def defn(name,args,body):FR.append((name,args,body))
defn('gcdNat',['a','b'],Z(b,a,C('gcdNat',b,REM(a,b))))
defn('normalizeFrac',['n','d'],L('g',C('gcdNat',A(n),d),T(G(C('dividePositive',n,g),0),QU(d,g))))
defn('fromTwo',['n','d'],Y(d,Z(a,NONE,OF(C('normalizeFrac',n,a))),OF(C('normalizeFrac',NEG(n),a))))
def cross(op,x,y):
 return T(op(SM(G(x,0),FN(G(y,1))),SM(G(y,0),FN(G(x,1)))),mul(G(x,1),G(y,1)))
defn('rawAddFrac',['x','y'],cross(SA,x,y))
defn('fracAdd',['x','y'],L('v',C('rawAddFrac',x,y),C('normalizeFrac',G(v,0),G(v,1))))
defn('fracSub',['x','y'],L('v',cross(SS,x,y),C('normalizeFrac',G(v,0),G(v,1))))
defn('fracMul',['x','y'],C('normalizeFrac',SM(G(x,0),G(y,0)),mul(G(x,1),G(y,1))))
defn('fracDiv',['x','y'],L('n',SM(G(x,0),FN(G(y,1))),Y(G(y,0),Z(a,NONE,OF(C('normalizeFrac',n,mul(G(x,1),a)))),OF(C('normalizeFrac',NEG(n),mul(G(x,1),a))))))
defn('fracCmp',['x','y'],SC(SM(G(x,0),FN(G(y,1))),SM(G(y,0),FN(G(x,1)))))
defn('wholeRest',['x'],L('v',C('dividePositive',G(x,0),G(x,1)),T(G(v,0),C('normalizeFrac',FN(G(v,1)),G(x,1)))))
# sum driver on tuple of twenty canonical fractions, explicit n from caller.
def extraSum(reduce_each):
 step='fracAdd' if reduce_each else 'rawAddFrac'
 finish=acc if reduce_each else C('normalizeFrac',G(acc,0),G(acc,1))
 return [('sumLoop',['arr','i','n','acc'],B(i,n,1,finish,C('sumLoop',arr,add(i,N(1)),n,C(step,acc,G(arr,i))))),
         ('main',['arr'],C('sumLoop',arr,N(0),N(20),T(FN(N(0)),N(1))))]
# G accepts fixed int index, for varying index replace G(arr,i) above dynamically.
def extraSum(reduce_each):
 step='fracAdd' if reduce_each else 'rawAddFrac'
 finish=acc if reduce_each else C('normalizeFrac',G(acc,0),G(acc,1))
 return [('sumLoop',['arr','i','n','acc'],B(i,n,1,finish,C('sumLoop',arr,add(i,N(1)),n,C(step,acc,('get',arr,i))))),
         ('main',['arr'],C('sumLoop',arr,N(0),N(20),T(FN(N(0)),N(1))))]
def entry(op):
 body=C(op,G(x,0),G(x,1)) if op!='wholeRest' else C(op,x)
 return [('main',['x'],body)]
def choose_option(v,binder,yes):
 return ('choose',v,'option',[(1,binder,yes)],NONE)
def integerf(n):return T(n,N(1))
def eqf(a,b,yes,no):
 return ('choose',C('fracCmp',a,b),'order',[(1,None,yes)],no)
def example():
 # input six signed ints a,b,c,d,e,f, solve two lines then verify both.
 aa,bb,cc,dd,ee,ff,det,xn,yn,xx,yy=map(V,['aa','bb','cc','dd','ee','ff','det','xn','yn','xx','yy'])
 chk1=C('fracAdd',C('fracMul',integerf(aa),xx),C('fracMul',integerf(bb),yy))
 chk2=C('fracAdd',C('fracMul',integerf(cc),xx),C('fracMul',integerf(dd),yy))
 checks=eqf(chk1,integerf(ee),eqf(chk2,integerf(ff),OF(T(xx,yy)),NONE),NONE)
 ans=choose_option(C('fromTwo',xn,det),'xx',choose_option(C('fromTwo',yn,det),'yy',checks))
 z=L('det',SS(SM(aa,dd),SM(bb,cc)),L('xn',SS(SM(ee,dd),SM(bb,ff)),L('yn',SS(SM(aa,ff),SM(ee,cc)),ans)))
 for j,name in reversed(list(enumerate(['aa','bb','cc','dd','ee','ff']))):z=L(name,G(x,j),z)
 return [('main',['x'],z)]
def build(defs,entry):
 p=graph(LIB+FR+defs,entry=entry);old=json.loads((P64/'library.json').read_text())
 for n,v in old['program']['definitions'].items():assert p['program']['definitions'][n]==v,n
 for k,v in old['pool'].items():assert p['pool'][k]==v,k
 assert p['declarations']==old['declarations']
 return p
if __name__=='__main__':
 p=build([],'fromNat');(D/'library.json').write_text(json.dumps(p,ensure_ascii=False,separators=(',',':'))+'\n')
 for op in ['fromTwo','fracAdd','fracSub','fracMul','fracDiv','fracCmp','wholeRest']:
  f=build(entry(op),'main');(D/('program-'+op+'.json')).write_text(json.dumps(f,ensure_ascii=False,separators=(',',':'))+'\n')
 for name,defs in [('sum-early',extraSum(True)),('sum-late',extraSum(False)),('intersection',example())]:
  p=build(defs,'main');(D/(name+'.json')).write_text(json.dumps(p,ensure_ascii=False,separators=(',',':'))+'\n')
 print('fraction definitions',len(FR),'library defs',len(LIB)+len(FR),'old signed unchanged')
