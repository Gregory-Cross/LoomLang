"""2000 deterministic small E3 document candidates, no hostile input or resource stress."""
from pathlib import Path
import hashlib,json,sys
out=Path(sys.argv[1]);meta=Path(sys.argv[2]);SHA=lambda b:hashlib.sha256(b).hexdigest()
class Doc:
 def __init__(self,i,group):
  self.i=i;self.group=group;self.pool={};self.by={};self.decl=[];self.defs={};self.sites={};self.key=str(i).zfill(4)+'-'+group;self.sel=['main','entry',1];self.schedule='no-external-interruption';self.profile='a3b-pair';self.label='K0';self.W=200;self.C=50;self.input=self.intern(0);self.pred=None;self.grant=None
 def intern(self,v):
  k=json.dumps(v,separators=(',',':'))
  if k not in self.by:self.by[k]='v'+str(len(self.pool));self.pool[self.by[k]]=v
  return self.by[k]
 def root(self,r,s):self.defs['main']={'parameters':['p'],'root':r,'sites':s}
 def leaf(self,v):return ['literal',self.intern(v)]
 def nat(self,x):return self.intern(x)
 def choice(self):self.decl=[['a',2]]
 def case(self,j,v):self.choice();return self.intern(['case','a',2,j,v])
 def records(self):
  b={'batch':'DOT0327','start':self.key,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':self.label,'hash':'H0','profile':self.profile},'export':'b','program':'P','schedule':self.schedule,'scope':'serial-root'},'pool':self.pool,'admissions':{'h':self.input},'offered':['h'],'grant':{'W':self.W,'C':self.C} if self.grant is None else self.grant,'declarations':self.decl,'program':{'entry':'main','definitions':self.defs},'selection':self.sel,'builtin_pool':[]};return b
bits=lambda x:max(1,x.bit_length())
def arithmetic(i):
 q=Doc(i,'arithmetic');op=['add','sub','compare'][i%3];x=(i*7+3)%32;y=(i*11+i//32)%32;a=bits(x);b=bits(y);m=max(a,b);p=bits(2*(a+b+2));v=x+y if op=='add' else max(0,x-y)
 work=a+b+(m+1 if op=='add' else a)+4*p+2*(m+1) if op!='compare' else a+b+4+4*p+(2*m if a==b else 0)
 cons=bits(v) if op!='compare' else 2
 val=v if op!='compare' else f'order.{0 if x<y else 1 if x==y else 2}(⟨⟩)'
 q.root('r',{'r':['prim',op,['x','y']],'x':q.leaf(x),'y':q.leaf(y)});q.sel=['main','r',1]
 mode=(i//3)%5
 q.W=3+work-(mode==1);q.C=cons-(mode==2)
 if mode==3:q.schedule={'selection':['main','r',1],'after':'hold','cause':'review-stop'}
 if mode==4:q.schedule={'selection':['main','r',1],'after':'commit','cause':'review-stop'}
 q.pred={'kind':'return' if mode==0 else 'cut work' if mode==1 else 'cut construction' if mode==2 else 'stop hold' if mode==3 else 'stop commit','result':val if mode==0 else None,'paid':[3+work,cons] if mode in (0,4) else [3,0],'op_quote':[work,cons]}
 return q
def access(i):
 q=Doc(i,'access');j=i%5;indices=[q.nat(z+1) for z in range(j)];lab=q.intern(['tuple',indices]);a=(i//5)%7
 if i%3==0:q.root('r',{'r':['length','t'],'t':['literal',lab]});q.sel=['main','r',1]
 elif i%3==1:q.root('r',{'r':['get','t','i'],'t':['literal',lab],'i':q.leaf(a)});q.sel=['main','r',1]
 else:q.root('r',{'r':['get','t','i'],'t':q.leaf(j),'i':q.leaf(a)});q.sel=['main','r',1]
 if i%11==0:q.W=2
 if i%17==0:q.C=0
 return q
def formation(i):
 q=Doc(i,'formation');x=i%9;kind=i%5
 if kind==0:q.root('r',{'r':['tuple',[]]})
 elif kind==1:q.root('r',{'r':['tuple',['x','y','z']],'x':q.leaf(x),'y':q.leaf(x),'z':q.leaf(x+1)})
 elif kind==2:q.choice();q.root('r',{'r':['case','a',i%2,'x'],'x':q.leaf(x+1)})
 elif kind==3:q.root('r',{'r':['prim','add',['x','x']],'x':q.leaf(x)})
 else:q.root('r',{'r':['let','x','y'],'x':q.leaf(x),'y':['local','main.r']})
 q.sel=['main','r',1] if kind!=4 else ['main','x',1]
 if i%13==0:q.C=0
 if i%19==0:q.W=1
 return q
def rules(i):
 q=Doc(i,'rules');x=i%7;a=i%2;tag=q.case(a,q.nat(x));z=q.nat(x+2);root={'r':['call','f',['x','y']],'x':['literal',tag],'y':['literal',z]};q.root('r',root)
 # Full first head has correct/incorrect constructor ordinal and two positions. Fallback optional.
 c=(i//2)%2;first={'patterns':[['con','a',c,[['var','x']]],['var','y']],'body':'b'};fs={'b':['prim','add',['x','y']],'x':['local','f.r0.x'],'y':['local','f.r0.y']};rs=[first]
 if i%3!=0:rs.append({'patterns':[['var','x'],['var','y']],'body':'c'});fs['c']=['local','f.r1.y']
 q.defs['f']={'parameters':['p','q'],'rules':rs,'sites':fs};q.sel=['main','r',1]
 if i%17==0:q.W=3
 elif i%19==0:q.schedule={'selection':['main','r',1],'after':['before-quote','hold','commit'][i%3],'cause':'review-stop'}
 return q
def reentry(i):
 q=Doc(i,'reentry');q.choice();q.input=q.nat(i%5)
 depth=1+i%3
 for _ in range(depth):q.input=q.case(0,q.input)
 q.root('r',{'r':['call','f',['x']],'x':['local','main.p']})
 q.defs['f']={'parameters':['p'],'rules':[{'patterns':[['con','a',0,[['var','x']]]],'body':'plus'},{'patterns':[['var','x']],'body':'base'}], 'sites':{'plus':['prim','add',['inner','one']],'inner':['call','f',['x']],'x':['local','f.r0.x'],'one':q.leaf(1),'base':['local','f.r1.x']}}
 q.W=500;q.C=50;q.sel=['f','plus',min(2,depth)]
 if i%4==0:q.schedule={'selection':['f','plus',min(2,depth)],'after':['before-quote','hold','commit'][i%3],'cause':'review-stop'}
 return q
def analysis(i):
 q=Doc(i,'analysis-admission');q.choice();q.input=q.case(i%2,q.nat(4)) if i%3 else q.nat(4)
 q.root('r',{'r':['case_of','x','a',[[0,'y']],'z'],'x':['local','main.p'],'y':['local','main.r.b0'],'z':q.leaf(2)})
 lane=i%10
 if lane==0:q.grant={'W':20}
 elif lane==1:q.sel=['main','x',0]
 elif lane==2:q.sel=['main','r',1]
 elif lane==3:q.sel=['missing','x',1]
 elif lane==4:q.profile='a3a-pair'
 elif lane==5:q.label='research-label' # intentionally known decision-versus-page contrast
 else:q.sel=['main','x',1]
 return q
rows=[];metadata=[]
for i in range(2000):
 q=arithmetic(i) if i<500 else access(i) if i<800 else formation(i) if i<1200 else rules(i) if i<1700 else reentry(i) if i<1900 else analysis(i)
 b=json.dumps(q.records(),ensure_ascii=False,separators=(',',':')).encode();rows.append(b);metadata.append({'id':q.key,'family':q.group,'sha256':SHA(b),'bytes':len(b),'prediction':q.pred})
assert len({r['sha256'] for r in metadata})==2000;out.write_bytes(b'\n'.join(rows)+b'\n');meta.write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in metadata))
print('2000 deterministic exact docs',SHA(out.read_bytes()),'bytes',out.stat().st_size)
