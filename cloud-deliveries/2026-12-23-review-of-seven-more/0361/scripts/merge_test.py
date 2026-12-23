"""The proposed --into on the collision cases, through the command line, on the evaluator."""
import sys,json,subprocess,os,random
from build import *;from lite import run
from oracle import *;from interp import show
from gen import G
X=sys.argv[1]
def cli(mine,*names):
    json.dump(mine,open('m.json','w'))
    if os.path.exists('mo.json'):os.remove('mo.json')
    p=subprocess.run([sys.executable,X+'/extract.py',X+'/LIBRARY.json',names[0],'mo.json',*names,'--into','m.json'],capture_output=True,text=True)
    return (json.load(open('mo.json')) if p.returncode==0 else None),p.stderr.strip().split('\n')[-1]
enc=lambda v:v if type(v) is int else ('t',*map(enc,v)) if type(v) is tuple else (v.c,v.j,enc(v.v))
def user(op,x,pool,extra={}):
    P=Pool(pool);b=('call',op,*[('get',('v','in'),('lit',P.put(i))) for i in range(len(x))])
    return start({**extra,'main':define('main',['in'],b)},[['zrow',2]],P.p,enc(tuple(x)))
for op,x,pool in[('add',[Z(5),Z(-3)],{'n1':1}),('frac_add',[(Z(1),2),(Z(1),3)],{'n2':2,'two':['case','zrow',2,0,'n2']}),('frac_solve',[(Z(1),1)]*3+[(Z(-1),1),(Z(3),1),(Z(1),1)],{'zero':1,'one':0,'e':['tuple',[]],'empty':2}),('sub',[Z(2),Z(5)],{'one':['natural',2,'11']})]:
    d,e=cli(user(op,x,pool),op);r=run(d);print(op,r['status'],r['result']==show(expect(op,x)),r['result'],r['stderr'][:200],e)
print(cli(user('sub',[Z(2),Z(5)],{},{'diff':{'parameters':['x'],'root':'r','sites':{'r':['local','diff.x']}}}),'sub'))
m=user('sub',[Z(2),Z(5)],{});m['declarations'].append(['qout',3]);print(cli(m,'frac_add'))
print('warning',cli(user('ladder',[5,2,1],{}),'ladder')[1])
g=G(8);n=bad=0
for t in range(24):
    op=list(ARITY)[t];x=g.args(op,'small');labs=['zero','one','two','empty','q'];vals=[0,1,2,['tuple',[]],7];random.Random(t).shuffle(vals)
    m=user(op,x,dict(zip(labs,vals)));m['declarations']=[['zrow',2],['qout',4]]
    d,e=cli(m,op);r=run(d);n+=1;bad+=r['status']!='return' or str(r['result'])!=show(expect(op,x))
print('permuted labels',n,'bad',bad)
