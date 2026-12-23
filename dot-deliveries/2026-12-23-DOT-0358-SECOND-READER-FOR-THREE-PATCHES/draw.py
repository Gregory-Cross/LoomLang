import json,random,pathlib,copy
out=pathlib.Path(__file__).parent
old=json.load(open(next(pathlib.Path('inputs/dot-deliveries').glob('*0344*/starts.json'))))
def wrap(doc,start):
 d=copy.deepcopy(doc);d['batch']='R358';d['start']=start
 d['builtin_pool']=[k for k,v in d['pool'].items() if v==['tuple',[]] or (isinstance(v,list) and len(v)==5 and v[:4]==['case','option',2,0])]
 d['declarations']=[] if not d['declarations'] else d['declarations']
 d['selection']=d.get('selection') or ['main','entry',1]
 d['context']={'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-live'},'export':'b','program':'P'+start,'scope':'serial-root',**d['context']}
 return d
docs=[wrap(x['document'],f'old{x["id"]:02}') for x in old]
rng=random.Random(358311)
pool={'zero':0,'one':1,'two':2,'three':3,'seven':7,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'some':['case','option',2,1,'two'],'pair':['tuple',['two','one']]}
def base():
 return {'pool':pool,'declarations':[],'admissions':{'input':rng.choice(list(pool))},'offered':['input'],'grant':{'W':rng.choice([0,1,2,3,8,23,60,5000]),'C':rng.choice([0,1,2,4,12,5000]),'L':rng.choice([0,1,3,4,5,8,12,20,1000])},'program':{'entry':'main','definitions':{}},'selection':None,'context':{'schedule':'no-external-interruption'}}
def make_def(name,depth,allow_call,rule=False):
 sites={}; counter=0
 def rec(d,bindings,allow_analysis=True):
  nonlocal counter
  key=f's{counter}';counter+=1
  kinds=['local','literal','empty'] if d<=0 else ['local','literal','empty','tuple','case','prim','get','length','let']+(['analysis'] if allow_analysis else [])+(['call'] if allow_call else [])
  k=rng.choice(kinds)
  ch=lambda *a: rec(d-1,*a)
  if k=='local' and bindings: f=['local',rng.choice(bindings)]
  elif k in ('local','literal'): f=['literal',rng.choice(list(pool))]
  elif k=='empty':f=['tuple',[]]
  elif k=='tuple':f=['tuple',[ch(bindings) for i in range(rng.randrange(1,4))]]
  elif k=='case':f=['case','option',rng.randrange(2),ch(bindings)]
  elif k=='prim':
   a=ch(bindings,False);b=a if rng.randrange(4)==0 else ch(bindings,False)
   f=['prim',rng.choice(['add','sub','compare']),[a,b]]
  elif k=='length':f=['length',ch(bindings,False)]
  elif k=='get':f=['get',ch(bindings,False),ch(bindings,False)]
  elif k=='let':f=['let',ch(bindings),ch(bindings+[name+'.'+key],allow_analysis)]
  elif k=='analysis':f=['case_of',ch(bindings), 'option', [[0,ch(bindings+[name+'.'+key+'.b0'])]],ch(bindings)]
  elif k=='call':f=['call','f',[ch(bindings)]]
  else:raise Exception(k)
  sites[key]=f;return key
 if rule:
  root=rec(depth,[name+'.r0.x'])
  return {'parameters':['p'],'sites':sites,'rules':[{'patterns':[['var','x']],'body':root}]}
 root=rec(depth,[name+'.p']);return {'parameters':['p'],'sites':sites,'root':root}
for j in range(1000):
 d=base();defs=d['program']['definitions']
 defs['main']=make_def('main',rng.randrange(1,5),True)
 defs['f']=make_def('f',rng.randrange(0,4),False,bool(j%2))
 if j%7==0:
  # Put live self-jump in helper; option.1 decreases to a non-case in one jump.
  defs['f']={'parameters':['p'],'root':'a','sites':{'a':['case_of','v','option',[[1,'j']],'z'],'v':['local','f.p'],'j':['call','f',['x']],'x':['local','f.a.b0'],'z':['literal','zero']}}
 if j%9==0:
  # deliberate known unmatched rule
  defs['f']={'parameters':['p'],'rules':[{'patterns':[['con','option',0,[]]],'body':'z'}],'sites':{'z':['literal','zero']}}
 if j%3==0:
  d['grant']={'W':5000,'C':5000,'L':5000}
 priced=[(n,s) for n,f in defs.items() for s,x in f['sites'].items() if x[0] not in ('case_of','let')]
 priced.append(('main','entry')); n,s=rng.choice(priced);d['selection']=[n,s,rng.choice([1,1,1,2])]
 if j%5==0:
  n,s=rng.choice(priced);d['context']['schedule']={'selection':[n,s,1],'after':rng.choice(['before-quote','hold','commit']),'cause':'R358-test'}
 docs.append(wrap(d,f'draw{j:04}'))
perf=[]
for depth in [2,4,8,12,16,20,22,24,26,32,40,64,128,256,512]:
 d=base();d['admissions']={'input':'none'};d['grant']={'W':10,'C':0,'L':10000}
 sites={'root':['case_of','s','option',[[0,'a'],[1,'n0']],None],'s':['local','main.p'],'a':['literal','two']}
 for i in range(depth): sites[f'n{i}']=['prim','add',[f'n{i+1}',f'n{i+1}']]
 sites[f'n{depth}']=['literal','two']
 d['program']['definitions']={'main':{'parameters':['p'],'root':'root','sites':sites}}
 d['selection']=['main','entry',1]
 perf.append(wrap(d,f'depth{depth}'))
# boundary cases: distinguish text and empty max explicitly, including shared child and bad pools.
base_doc=wrap({'pool':pool,'declarations':[],'admissions':{'input':'two'},'offered':['input'],'grant':{'W':0,'C':0,'L':3},'program':{'entry':'main','definitions':{'main':{'parameters':['p'],'root':'r','sites':{'r':['local','main.p']}}}},'selection':None,'context':{'schedule':'no-external-interruption'}},'emptycheck')
controls=[base_doc]
for stage in ['before-quote','hold','commit']:
 d=copy.deepcopy(base_doc);d['start']=f'entry-{stage}';d['grant']['W']=1;d['context']['schedule']={'selection':['main','entry',1],'after':stage,'cause':'R358-test'}
 controls.append(d)
for name,a in [('documents',docs),('performance',perf),('controls',controls)]:
 (out/(name+'.json')).write_text(json.dumps(a,separators=(',',':'),ensure_ascii=False)+'\n')
print(len(docs),len(perf),len(controls))
