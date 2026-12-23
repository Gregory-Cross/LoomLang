"""Generate human-readable resolved example graphs and independent hand-ledger predictions.
Uses E3-a/b and the fixture envelope of peer first.json; no evaluator invoked here."""
import json,pathlib,copy
P=pathlib.Path(__file__).resolve().parent
def df(params,root,sites):return {'parameters':params,'root':root,'sites':sites}
def loc(a):return ['local',a]
def lit(a):return ['literal',a]
def prim(op,a,b):return ['prim',op,[a,b]]
def call(d,*a):return ['call',d,list(a)]
def choice(s,ordinal,yes,no):return ['case_of',s,'order',[[ordinal,yes]],no]
def get(t,i):return ['get',t,i]
def let(a,b):return ['let',a,b]
main1=df(['x'],'sum',{'sum':prim('add','left','right'),'left':loc('main.x'),'right':lit('two')})
main2=df(['x'],'look',{'look':choice('test',0,'low','rest'),'test':prim('compare','a','b'),'a':loc('main.x'),'b':lit('six'),'low':lit('six'),'rest':loc('main.x')})
main3=df(['x'],'startSum',{'startSum':call('sum','n'),'n':loc('main.x')})
sumd=df(['n'],'look',{'look':choice('test',1,'done','step'),'test':prim('compare','a','b'),'a':loc('sum.n'),'b':lit('zero'),'done':lit('zero'),'step':prim('add','head','tail'),'head':loc('sum.n'),'tail':call('sum','dec'),'dec':prim('sub','n2','one'),'n2':loc('sum.n'),'one':lit('one')})
walk=df(['t','i'],'look',{'look':choice('test',1,'done','step'),'test':prim('compare','idx','size'),'idx':loc('walk.i'),'size':['length','t1'],'t1':loc('walk.t'),'done':lit('zero'),'step':prim('add','field','tail'),'field':get('t2','i2'),'t2':loc('walk.t'),'i2':loc('walk.i'),'tail':call('walk','t3','inc'),'t3':loc('walk.t'),'inc':prim('add','i3','one'),'i3':loc('walk.i'),'one':lit('one')})
main4=df(['p'],'go',{'go':call('walk','tuple','idx'),'tuple':loc('main.p'),'idx':lit('zero')})
def pick(mode):
 a={'parameters':['p'],'rules':[{'patterns':[['con','option',1,[['var','v']]]],'body':'found'},{'patterns':[['var','other']],'body':'nothing'}],'sites':{'found':loc('pick.r0.v'),'nothing':lit('zero')}}
 if mode=='one-rule':a['rules'].pop();a['sites'].pop('nothing')
 if mode=='reverse':
  a['rules'].reverse();a['sites']['found']=loc('pick.r1.v')
 return a
main6=df(['x'],'go',{'go':call('pick','p'),'p':loc('main.x')})
def check_main(three=False,total=False):
 s={'n':let('readN','q'),'readN':get('p0','idx0'),'p0':loc('main.p'),'idx0':lit('zero'),'q':let('readQ','look'),'readQ':get('p1','idx1'),'p1':loc('main.p'),'idx1':lit('one'),'look':choice('test',1,'yes','no'),'test':prim('compare','calc','n1'),'n1':loc('main.n'),'yes':lit('true'),'no':lit('false')}
 if total:
  # In example 10, field 0 = values, field 1 = claimed sum; n binds values and q binds total.
  s['calc']=call('walk','vals','i0');s['vals']=loc('main.n');s['i0']=lit('zero');s['n1']=loc('main.q')
 elif three:
  s['calc']=prim('add','twice','q3');s['twice']=prim('add','q1','q2');s['q3']=loc('main.q');s['q1']=loc('main.q');s['q2']=loc('main.q')
 else:
  s['calc']=prim('add','q1','q2');s['q1']=loc('main.q');s['q2']=loc('main.q')
 return df(['p'],'n',s)
# Construct canonical unique pool entries. Tuples as Python lists, cases as ('case',choice,j,payload).
class Pool:
 def __init__(self):self.p={};self.keys={}
 def value(self,x):
  if type(x)==int:
   name={0:'zero',1:'one',2:'two',3:'three',4:'four',5:'five',6:'six',7:'seven',9:'nine'}.get(x,'n'+str(x));v=x
  elif isinstance(x,tuple) and x[0]=='case':
   _,c,j,y=x;name=('true' if j==1 else 'false') if c=='truth' else 'none' if c=='option' and j==0 else 'case'+str(len(self.p));v=['case',c,2,j,self.value(y)]
  else:v=['tuple',[self.value(y) for y in x]];name='empty' if not x else 'tuple'+str(len(self.p))
  key=json.dumps(v,separators=(',',':'))
  if key in self.keys:return self.keys[key]
  assert name not in self.p,(name,v)
  self.p[name]=v;self.keys[key]=name;return name
def make_doc(name,defs,x,needed,grant):
 pool=Pool()
 for y in needed:pool.value(y)
 handle=pool.value(x)
 return {'batch':'Dot0375','start':name,'context':{'admission':'A0','admission_map':'M0','build':'Linux-Dot','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P-'+name,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool.p,'admissions':{'input':handle},'offered':['input'],'grant':{'W':grant[0],'C':grant[1]},'declarations':[],'program':{'entry':'main','definitions':defs},'selection':['main','entry',1],'builtin_pool':[]}
# Independent hand tariff calculations using the bound SHEET/E3, not interpreter.
def bits(x):return max(1,x.bit_length())
def addp(a,b):return a[0]+b[0],a[1]+b[1]
def calc_sum(*ps):return (sum(x[0] for x in ps),sum(x[1] for x in ps))
def quote(op,x,y):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
 if op=='add':return a+b+3*(m+1)+4*p,bits(x+y)
 if op=='sub':return 2*a+b+2*(m+1)+4*p,bits(max(0,x-y))
 return a+b+4+4*p+(2*m if a==b else 0),2
def sum_body(n):
 test=quote('compare',n,0)
 if n==0:return calc_sum((3,0),test)
 return calc_sum((6,0),test,quote('sub',n,1),sum_body(n-1),quote('add',n,(n-1)*n//2))
def walk_body(t,i):
 j=len(t);length=(1+bits(j),bits(j));test=quote('compare',i,j)
 if i==j:return calc_sum((3,0),length,test)
 return calc_sum((8,0),length,test,(2+bits(i),0),quote('add',i,1),walk_body(t,i+1),quote('add',t[i],sum(t[i+1:])))
def check_price(n,q,three):
 if three:return calc_sum((16,0),quote('add',q,q),quote('add',q+q,q),quote('compare',3*q,n))
 return calc_sum((15,0),quote('add',q,q),quote('compare',2*q,n))
def total_price(t,n):return calc_sum((16,0),walk_body(t,0),quote('compare',sum(t),n))
def bound(b):
 M=b+2
 return 16+3*(5*M+3+4*bits(4*M+4)),2*b+5
truth=lambda x:('case','truth',int(x),[])
fmttruth=lambda x:f'truth.{int(x)}(⟨⟩)'
panel=[]
def add(name,exercise,defs,x,needed,price,result,grant=None,stop=None,deficits=None,fail=None,extra=None):
 grant=grant or (max(price[0]+20,1000),max(price[1]+20,200))
 d=make_doc(name,defs,x,needed,grant)
 f=P/'starts'/f'{name}.json';f.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
 panel.append({'start':name,'exercise':exercise,'expected_paid':price,'expected_result':result,'grant':grant,'expected_stop':stop,'expected_deficits':deficits,'expected_failure':fail,'extra':extra,'file':str(f.relative_to(P))})
if __name__=='__main__':
 (P/'starts').mkdir(exist_ok=True)
 add('e01-three',1,{'main':main1},3,[5,2],(32,3),5,(32,3))
 for x in [2,6,9]:add(f'e02-{x}',2,{'main':main2},x,[6],calc_sum((4,0),quote('compare',x,6)),max(x,6))
 for x in [0,1,3]:add(f'e03-{x}',3,{'main':main3,'sum':sumd},x,[0,1],calc_sum((3,0),sum_body(x)),x*(x+1)//2,extra={'calls':x+1})
 for i,t in enumerate([[],[2,5,2],[1]]):add(f'e04-{i}',4,{'main':main4,'walk':walk},t,[0,1],calc_sum((4,0),walk_body(t,0)),sum(t),extra={'gets':len(t)})
 for i,(g,axis,defs) in enumerate([((31,3),'work',[1,0]),((32,2),'construction',[0,1]),((31,2),'work',[1,1])]):add(f'e05-{axis}-{i}',5,{'main':main1},3,[5,2],(3,0),None,g,stop=axis,deficits=defs,extra={'requested':[29,3]})
 add('e05-restored',5,{'main':main1},3,[5,2],(32,3),5,(32,3))
 for i,x in enumerate([('case','option',1,7),('case','option',0,[]),7]):add(f'e06-{i}',6,{'main':main6,'pick':pick('normal')},x,[0,7],(4,0),7 if i==0 else 0)
 add('e06-no-rule',6,{'main':main6,'pick':pick('one-rule')},7,[7],(3,0),None,fail={'definition':'pick','arguments':[7]})
 add('e06-reverse',6,{'main':main6,'pick':pick('reverse')},('case','option',1,7),[0,7],(4,0),0)
 for n,q in [(6,3),(6,2),(7,3)]:add(f'e07-{n}-{q}',7,{'main':check_main()},[n,q],[0,1,truth(0),truth(1)],check_price(n,q,False),fmttruth(n==2*q))
 for n,q in [(6,2),(6,1),(7,2),(0,0)]:add(f'e08-{n}-{q}',8,{'main':check_main(True)},[n,q],[0,1,truth(0),truth(1)],check_price(n,q,True),fmttruth(n==3*q))
 for n,q in [(6,2),(7,2),(7,7)]:add(f'e09-{n}-{q}',9,{'main':check_main(True)},[n,q],[0,1,truth(0),truth(1)],check_price(n,q,True),fmttruth(n==3*q),bound(3))
 for i,(t,n) in enumerate([([2,5,2],9),([2,5,2],8),([],1),([],0)]):add(f'e10-{i}',10,{'main':check_main(total=True),'walk':walk},[t,n],[0,1,truth(0),truth(1)],total_price(t,n),fmttruth(n==sum(t)))
 t=[2,5,2];n=9;p=total_price(t,n)
 add('e10-stop',10,{'main':check_main(total=True),'walk':walk},[t,n],[0,1,truth(0),truth(1)],(p[0]-1,p[1]),None,(p[0]-1,p[1]),stop='work')
 (P/'PREDICTIONS.json').write_text(json.dumps(panel,indent=2,ensure_ascii=False)+'\n')
 print('starts:',len(panel))
 for r in panel:print(r['start'],r['expected_paid'],r['expected_result'],r['expected_stop'],r['expected_failure'])
