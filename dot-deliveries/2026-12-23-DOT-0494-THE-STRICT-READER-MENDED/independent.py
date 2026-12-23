"""Instantiate external reader's frozen edits (no new prediction)."""
import copy,json,subprocess
from panel import dump
from compare import actual,q
from variants import norm
import reader
B={"batch":"reader","start":"baseline","context":{"admission":"a","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"zero":0},"admissions":{"h":"zero"},"offered":["h"],"grant":{"W":100,"C":100},"declarations":[],"program":{"entry":"f","definitions":{"f":{"parameters":["x"],"sites":{"s":["local","f.x"]},"root":"s"}}},"selection":["f","s",1],"builtin_pool":[]}
for c in (1,3,4,5,8,9,10,12,13,19):
 x=copy.deepcopy(B);x['start']='C'+str(c);f=x['program']['definitions'];o='ordinary'
 if c==3:del x['grant']['C']
 if c==4:x['declarations']=[['a',2],['a',2]]
 if c==5:x['declarations']=[['a.b',2]]
 if c==8:x['pool']['bad']=['case','a',1,1,'zero'];x['declarations']=[['a',2]];x['admissions']['h']='bad'
 if c==9:f['g']={'parameters':['p','q'],'sites':{'t':['local','g.r0.x']},'rules':[{'patterns':[['var','x'],['var','x']],'body':'t'}]}
 if c==10:x['selection'][2]=0;o='linked-exact'
 if c==12:f['f']['sites']={'s':['case_of','v','truth',[[0,'b0'],[0,'b1']],'e'],'v':['local','f.x'],'b0':['local','f.x'],'b1':['local','f.x'],'e':['local','f.x']};x['selection']=['f','v',1]
 if c==13:f['f']['sites']={'s':['tuple',['t','t']],'t':['local','f.x']}
 if c==19:
  x['context']['descriptors']['profile']='a3a-pair';f['g']={'parameters':['p'],'sites':{'t':['local','g.r0.x']},'rules':[{'patterns':[['var','x']],'body':'t'}]}
 if c==1:
  b=dump(x).replace(b'"reader"',b'"\\u0072eader"',1);z=reader.classify(b,o)
  r=subprocess.run([str(q/'new-build/evaluator'),'reader/'+x['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=8)
  a=['refused','document'] if r.returncode==2 and not r.stdout else ['incomplete',r.returncode]
 else:z=reader.classify(dump(x),o);a=actual(x,o)
 print(json.dumps([c,o,z,a,norm(z)==norm(a)]))
