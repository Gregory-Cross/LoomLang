"""What the page's 'copy its definitions/pool/declarations into your graph' does when names meet. All on the evaluator."""
import sys,json
sys.path[:0]=['x']
from integrate import extract
from build import *;from lite import run
from interp import show;from oracle import Z
L=json.load(open('L.json'))
def go(title,want,user,main,inp,pool={},order='user wins'):
    p=extract(L,want,want[0]);d=p['program']['definitions']
    defs={**d,**user} if order=='user wins' else {**user,**d}
    base={**p['pool'],**pool} if order=='user wins' else {**pool,**p['pool']}
    P=Pool(base);defs['main']=define('main',['in'],main(P));enc=lambda v:v if type(v) is int else ('t',*map(enc,v)) if type(v) is tuple else (v.c,v.j,enc(v.v))
    r=run(start(defs,p['declarations'],P.p,enc(inp)));print(title,'|',order,'|',r['status'],r['result'],r['stderr'][:160])
g=lambda P,i:('get',('v','in'),('lit',P.put(i)))
two=lambda op:(lambda P:('call',op,g(P,0),g(P,1)))
sub=lambda a,b:('tup',a,b)
mydiff={'diff':{'parameters':['x','y'],'root':'r','sites':{'r':['case','zrow',0,'s'],'s':['prim','sub',['a','b']],'a':['local','diff.x'],'b':['local','diff.y']}}}
for o in('user wins','library wins'):
    go('own diff = truncated x-y; sub(2,5), right -3',['sub'],mydiff,two('sub'),(Z(2),Z(5)),order=o)
    go('own diff; user calls diff(2,5), wants 0',['sub'],mydiff,two('diff'),(2,5),order=o)
half={'mixed':{'parameters':['x','y'],'root':'r','sites':{'r':['tuple',['a','b']],'a':['local','mixed.x'],'b':['local','mixed.y']}}}
go('own mixed = pair; add(5,-3)',['add'],half,two('add'),(Z(5),Z(-3)))
go('own pool two=zrow.0(2); frac_add(1/2,1/3)',['frac_add'],{},two('frac_add'),((Z(1),2),(Z(1),3)),{'n2':2,'two':['case','zrow',2,0,'n2']})
go('own pool n1=1 beside one=1; add(2,3)',['add'],{},two('add'),(Z(2),Z(3)),{'n1':1})
# unwrapping
q=lambda P:('case',('call','frac_gcdpublic',g(P,0),g(P,1)),'qout',[(0,'v',('v','v'))],('lit',P.put(99)))
go('gcdpublic(6,4) unwrapped as qout.0',['frac_gcdpublic'],{},q,(6,4))
q2=lambda P:('case',('call','size',g(P,0)),'option',[(0,'v',('lit',P.put(99)))],g(P,1))
go('size(-7) tested for refusal by case_of option, else 1000',['size'],{},q2,(Z(-7),1000))
q3=lambda P:('case',('call','add',g(P,0),g(P,1)),'option',[(0,'v',('lit',P.put(99)))],('lit',P.put(7)))
go('add(2,3) tested for refusal by case_of option (99 refused, 7 good)',['add'],{},q3,(Z(2),Z(3)))
