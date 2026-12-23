import pathlib,sys,importlib.util,json,resource,collections
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P));sys.path.insert(0,str(P/'rerun'))
import mark,marked_model,notation
import importlib
po=importlib.import_module('path-oracle')
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
examples=dict(po.cases())
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
old=load('old_mark',P/'rerun/original-code/mark.py');original=sys.modules['mark'];sys.modules['mark']=old
try:oldmodel=load('old_model',P/'rerun/original-code/marked_model.py')
finally:sys.modules['mark']=original
for name in ('unused-p','unused-let'):
 d=notation.start(examples[name],{'constants':{'zero':0,'one':1},'choices':{}},7,1000000,1000000);d['grant']['L']=1000000
 m=oldmodel.Marked(d,True)
 try:
  a=m.run();print('old',name,a['outcome'],a['value'],[(x['name'],str(x['reason']))for x in m.deaths])
  assert name=='unused-p' and any(x['name']=='main.p#1' and x['reason']=='activation-return'for x in m.deaths)
 except KeyError as e:
  assert name=='unused-let';print('old',name,'KeyError',str(e))
a=old.Marks(examples['outside-null-else']).run();b=mark.Marks(examples['outside-null-else']).run()
assert any(k[2]=='else' for k in a.points) and not any(k[2]=='else'for k in b.points);print('old phantom else present; corrected absent')
for phase,case in [('begin','unused-p'),('let-begin','unused-let'),('after-read','both-used'),('parameters-end','rule-root-let'),('select','outside-null-else'),('else','real-else'),('outside','outside-null-else')]:
 class Bad(mark.Marks):
  def run(self):
   super().run();n=0
   for k in list(self.points):
    if k[2]==phase and self.points[k]:n+=len(self.points[k]);self.points[k]=frozenset()
   assert n
   return self
 po.Marks=Bad
 try:po.check(examples[case]);raise RuntimeError('mutation escaped '+phase)
 except AssertionError as e:print('caught deleted',phase,str(e)[:160])
class Premature(mark.Marks):
 def run(self):
  super().run();k=('main',('root',0,0),'after-read');assert not self.points[k];self.points[k]=frozenset({'main.p'});return self
po.Marks=Premature
try:po.check(examples['shared-child']);raise RuntimeError('mutation escaped repeated-child')
except AssertionError as e:print('caught repeated-child premature',str(e)[:160])
finally:po.Marks=mark.Marks
m=mark.Marks(examples['unused-p']).run()
try:m.point('main',('root',),'@entry','begin',set());raise RuntimeError('duplicate guard escaped')
except ValueError as e:print('caught duplicate point',e)
print('PASS 8 planted path faults + duplicate-key guard + two original real faults and ghost else')
