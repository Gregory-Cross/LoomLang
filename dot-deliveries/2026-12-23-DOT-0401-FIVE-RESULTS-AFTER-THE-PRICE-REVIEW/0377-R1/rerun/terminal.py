import pathlib,sys,importlib,resource,json,copy
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P));sys.path.insert(0,str(P/'rerun'))
po=importlib.import_module('path-oracle');from marked_model import Marked
import notation
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
e=dict(po.cases())
def doc(k):
 d=notation.start(e[k],{'constants':{'zero':0,'one':1},'choices':{}},7,10**6,10**6);d['grant']['L']=10**6;return d
def cases():
 for w in (0,1,2):
  d=doc('unused-p');d['grant']['W']=w;yield 'W'+str(w),d,'work',None
 for axis in ('C','L'):
  d=doc('both-used');d['grant'][axis]=0;yield axis+'0',d,'construction'if axis=='C'else 'live',None
 for phase in ('before-quote','hold','commit'):
  d=doc('unused-p');d['context']['schedule']={'selection':['main','x',1],'after':phase,'cause':'model-control'};yield phase,d,phase,None
 d=doc('rule-root-let');d['program']['definitions']['f']['rules'][0]['patterns'][0]=['con','option',0,[]];yield 'unmatched',d,'no-rule',None
 yield 'event-cap',doc('unused-p'),'model-bound',1
for name,d,want,cap in cases():
 for last in (False,True):
  m=Marked(copy.deepcopy(d),last)
  if cap is not None:m.maxevents=cap
  z=m.run();assert z['outcome']==want,(name,z['outcome'])
  print(name,'last'if last else 'scope','outcome',z['outcome'],'paid',z['paid'],'names',len(m.names),'ends',[(x['name'],x['reason'])for x in m.deaths if x['name']is not None])
print('PASS 20 terminal model paths, cap is incomplete not pass for execution')
