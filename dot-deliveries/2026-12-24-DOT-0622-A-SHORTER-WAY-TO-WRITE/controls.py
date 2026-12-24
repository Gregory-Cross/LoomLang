"""Own bounded hand control documents and negative cases, frozen before execution."""
from pathlib import Path
import sys,json,hashlib
H=lambda b:hashlib.sha256(b).hexdigest()
raw=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
header='start dot622 {}\nprofile a4-pair\ngrant {} {}\ninput {}\nselect main.entry 1\n'
# Explicit manually specified expected ordinary document (not imported expander).
def document(n,pool,defs,input='x',W=2000,C=300):
 return {'batch':'dot622','start':n,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':input},'offered':['input'],'grant':{'W':W,'C':C},'declarations':[],'program':{'entry':'main','definitions':defs},'selection':['main','entry',1],'builtin_pool':[]}
def definition(p,r,s):return {'parameters':p,'root':r,'sites':s}
def l(b):return ['local',b]
def lit(x):return ['literal',x]
def prim(op,a,b):return ['prim',op,[a,b]]
def call(f,*s):return ['call',f,list(s)]
def guard(c,j,t,a,b):return ['case_of',t,c,[[j,a]],b]
base=header.format('guard',2000,300,'x')+'''pool x 5
pool two 2
pool one 1
pool zero 0
entry main
def main(x) = r
r = if a > b then yes else no
a = local main.x
b = literal two
yes = literal one
no = literal zero
end
'''
guard_defs={'main':definition(['x'],'r',{'r':guard('order',2,'r_guard','yes','no'),'r_guard':prim('compare','a','b'),'a':l('main.x'),'b':lit('two'),'yes':lit('one'),'no':lit('zero')})}
gd=document('guard',{'x':5,'two':2,'one':1,'zero':0},guard_defs)
range_src=header.format('range',2000,300,'x')+'''pool x 4
pool zero 0
pool one 1
entry main
def main(p) = r
r = call sum a
a = local main.p
end
fold-range sum(n) add zero one zero
'''
range_defs={'main':definition(['p'],'r',{'r':call('sum','a'),'a':l('main.p')}),'sum':definition(['n'],'look',{'look':guard('order',1,'test','done','step'),'test':prim('compare','a','b'),'a':l('sum.n'),'b':lit('zero'),'done':lit('zero'),'step':prim('add','head','tail'),'head':l('sum.n'),'tail':call('sum','dec'),'dec':prim('sub','n2','one'),'n2':l('sum.n'),'one':lit('one')})}
rd=document('range',{'x':4,'zero':0,'one':1},range_defs)
tuple_src=header.format('tuple',2000,300,'x')+'''pool two 2
pool three 3
pool x ["tuple",["two","three","two"]]
pool zero 0
pool one 1
entry main
def main(p) = r
r = call walk a b
a = local main.p
b = literal zero
end
fold-tuple walk(t,i) add zero one zero
'''
tuple_defs={'main':definition(['p'],'r',{'r':call('walk','a','b'),'a':l('main.p'),'b':lit('zero')}),'walk':definition(['t','i'],'look',{'look':guard('order',1,'test','done','step'),'test':prim('compare','idx','size'),'idx':l('walk.i'),'size':['length','t1'],'t1':l('walk.t'),'done':lit('zero'),'step':prim('add','field','tail'),'field':['get','t2','i2'],'t2':l('walk.t'),'i2':l('walk.i'),'tail':call('walk','t3','inc'),'t3':l('walk.t'),'inc':prim('add','i3','one'),'i3':l('walk.i'),'one':lit('one')})}
td=document('tuple',{'two':2,'three':3,'x':['tuple',['two','three','two']],'zero':0,'one':1},tuple_defs)
cases=[('guard',base,gd,1),('range',range_src,rd,10),('tuple',tuple_src,td,7)]
# The old and new graph bytes are identical, including tight grants.
for n,s,d,result in list(cases):
 cutname=n+'-cut'; c=2
 old=header.format(n,2000,300,'x');new=header.format(cutname,c,0,'x')
 ds=dict(d,start=cutname,grant={'W':c,'C':0})
 cases.append((cutname,s.replace(old,new),ds,None))
# Name collision controls: explicit a parameter of range f would overlap generated a site; suffix expected a_1.
collision=range_src.replace('start dot622 range','start dot622 collision').replace('fold-range sum(n)','fold-range sum(a)')
cdefs=json.loads(json.dumps(range_defs));f=cdefs['sum'];f['parameters']=['a'];ss=f['sites'];f['sites']={}
for n,v in ss.items():
 if v[0]=='local' and v[1]=='sum.n':v[1]='sum.a'
 if v[0]=='prim':v[2]=['a_1' if k=='a' else k for k in v[2]]
 f['sites']['a_1' if n=='a' else n]=v
cd=document('collision',{'x':4,'zero':0,'one':1},cdefs)
cases.append(('collision',collision,cd,10))
negative=[
 ('N1',base+'unknown thing\n','unknown directive'),
 ('N2',base.replace('pool two 2','pool five 2').replace('pool x 5','pool x 5\npool five 6'),'duplicate pool name'),
 ('N3',base.replace('pool two 2','pool two 2.0'),'not a natural JSON value'),
 ('N4',base.replace('pool two 2','pool two -0'),'expected a natural numeral'),
 ('N5',base.replace('a > b','a <= b'),'if needs LEFT'),
 ('N6',base.removesuffix('end\n'),'missing end'),
 ('N7',base.replace('r = if a > b then yes else no','r = tuple a a').replace('b = literal two\nyes = literal one\nno = literal zero\n',''),'site reused or cyclic'),
 ('N8',base.replace('a > b','a > missing'),'unknown site'),
 ('N9',base.replace('local main.x','local main.q'),'unresolved or ambiguous binder'),
 ('N10',range_src.replace('call sum a','call sum a a'),'call arity mismatch'),
 ('N11',range_src.replace('pool one 1','pool one 2'),'fold requires zero=0'),
 ('N12',base.replace('a = local main.x','x = local main.x'),'site clashes with parameter'),
]
if __name__=='__main__':
 out=Path(sys.argv[1]);out.mkdir(exist_ok=False);plan=[]
 for n,s,d,v in cases:
  (out/(n+'.short')).write_text(s);b=raw(d);(out/(n+'-old.json')).write_bytes(b);plan.append({'name':n,'start_sha':H(b),'old':n+'-old.json','short':n+'-short.json','expected_result':v})
 # sources & forecasts are not expected evaluator streams.
 (out/'manual-plan.json').write_text(json.dumps(plan,indent=2)+'\n');(out/'negative.json').write_text(json.dumps(negative,indent=2)+'\n')
