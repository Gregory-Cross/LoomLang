"""Hand-derived finite rule-selection model from E3 page only. No native code used.
The predicted record is the complete modeled semantic ledger, not unbound REF member spelling.
"""
from pathlib import Path
import json,hashlib,copy,sys,collections
D=Path(__file__).resolve().parent;OUT=Path(sys.argv[1]);OUT.mkdir(exist_ok=True);SHA=lambda b:hashlib.sha256(b).hexdigest();V=lambda x:['var',x];C=lambda c,j,*p:['con',c,j,list(p)]
class Case:
 def __init__(self,r):
  self.r=r;self.pool={};self.by={};self.decl=[['a',2],['b',2]];self.defs={};self.inp=self.put(7);self.profile='a3b-pair';self.invalid=None
 def put(self,v):
  s=json.dumps(v,separators=(',',':'))
  if s not in self.by:self.by[s]='v'+str(len(self.pool));self.pool[self.by[s]]=v
  return self.by[s]
 def nat(self,n):return self.put(n)
 def empty(self):return self.put(['tuple',[]])
 def tag(self,j=0,c='a',p=None):return self.put(['case',c,2,j,p or self.empty()])
 def top(self,args,target='f',defs=None):
  sites={'c':['call',target,['x'+str(j) for j in range(1,len(args)+1)]]};sites.update({'x'+str(j):['literal',a] for j,a in enumerate(args,1)})
  self.defs['main']={'parameters':['p'],'root':'c','sites':sites}
 def f(self,heads,results,arity=None,name='f'):
  rs=[];sites={};arity=arity if arity is not None else len(heads[0]);
  for j,(patterns,result) in enumerate(zip(heads,results)):
   b='b'+str(j);rs.append({'patterns':patterns,'body':b});sites[b]=['local',f'{name}.r{j}.{result}'] if isinstance(result,str) else ['literal',self.nat(result)]
  self.defs[name]={'parameters':['p'+str(j) for j in range(arity)],'rules':rs,'sites':sites}
 def doc(self,id,grant=None,schedule=None,selection=None):
  return {'batch':'DOT0333','start':id,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':self.profile},'export':'b','program':'P','schedule':schedule or 'no-external-interruption','scope':'serial-root'},'pool':self.pool,'admissions':{'h':self.inp},'offered':['h'],'grant':grant or {'W':100,'C':30},'declarations':self.decl,'program':{'entry':'main','definitions':self.defs},'selection':selection or ['main','c',1],'builtin_pool':[]}
def cases():
 for i in range(1,27):
  c=Case(i);a=c.nat(7);b=c.nat(8);d=c.nat(9);e=c.nat(10)
  if i==1:c.top([a]);c.f([[V('x')]],['x'])
  elif i in (2,3,4,5,6,7,8):
   arg={2:lambda:c.tag(1),3:lambda:c.tag(0,'b'),4:lambda:a,5:lambda:c.empty(),6:lambda:c.tag(0,p=a),7:lambda:c.tag(0,p=c.tag(1)),8:lambda:c.tag(0,p=a)}[i]()
   pat=C('a',0,C('a',0)) if i in (7,8) else C('a',0)
   c.top([arg]);c.f([[pat],[V('x')]],[11,'x'])
  elif i in (9,10,11):
   n=i-7;args=[c.nat(6+j) for j in range(1,n+1)];heads=[[V('x'+str(j)) for j in range(1,n)]+[C('a',0)],[V('x'+str(j)) for j in range(1,n+1)]];c.top(args);c.f(heads,[11,'x'+str(n)])
  elif i==12:c.top([a,b,d]);c.f([[V('x'),V('y'),V('z')]],['z'])
  elif i==13:c.top([a]);c.f([[V('x')],[V('y')]],[11,12])
  elif i in (14,15):c.top([a,b if i==14 else a]);c.f([[C('a',0),V('x')]],['x'])
  elif i==16:
   c.top([a]);c.defs['main']['sites']['x1']=['case','a',0,'t'];c.defs['main']['sites']['t']=['tuple',[]];c.f([[C('a',0)]],[11])
  elif i==17:
   c.top([c.tag(0,p=c.tag(1,p=a)),b]);c.f([[C('a',0,C('a',1,V('x'))),V('y')]],['x'])
  elif i in (18,19):
   arg=c.tag(0)
   for j in range(1 if i==18 else 2):arg=c.tag(1,p=arg)
   c.top([arg]);c.f([[C('a',0)],[C('a',1,V('x'))]],[11,'x']);f=c.defs['f'];f['rules'][1]['body']='again';del f['sites']['b1'];f['sites'].update({'again':['call','f',['arg']],'arg':['local','f.r1.x']})
  elif i==20:c.top([a]);c.f([[V('x'),V('y')]],['x']);c.invalid={'ending':'document-error','exit':2}
  elif i==21:c.top([a]);c.f([[V('x'),V('y')]],['x'],arity=1);c.invalid={'ending':'report','cause':'rule-head-arity','exit':0}
  elif i==22:c.top([a]);c.f([[V('x')],[C('a',2)]],['x',11]);c.invalid={'ending':'report','cause':'pattern-alternative-out-of-range','exit':0}
  elif i==23:
   c.top([a]);s=c.defs['main']['sites'];s['x1']=['case_of','subj','a',[],'els'];s['subj']=['literal',a];s['els']=['literal',b];c.f([[V('x')]],['x'])
  elif i==24:
   c.top([a,b]);s=c.defs['main']['sites'];s['x1']=['call','g',['arg']];s['arg']=['literal',a];c.f([[V('x'),V('y')]],['y']);c.f([[C('a',0)]],[11],name='g')
  elif i==25:c.top([c.tag(0)]);c.f([[C('a',1)],[C('b',0)],[V('x')]],[11,12,'x'])
  elif i==26:c.top([a]);c.f([[V('x')]],['x']);c.profile='a3a-pair';c.invalid={'ending':'report','cause':'missing-operation-row','exit':0}
  # Remove unused catalogue labels/choices (all written literal paths are roots, even dead branches).
  needed={c.inp};used=set()
  def pat(p):
   if p[0]=='con':
    used.add(p[1]);[pat(ch) for ch in p[3]]
  for f in c.defs.values():
   for node in f['sites'].values():
    if node[0]=='literal':needed.add(node[1])
    if node[0]=='case':used.add(node[1])
    if node[0]=='case_of':used.add(node[2])
   for rule in f.get('rules',[]):
    for p in rule['patterns']:pat(p)
  old=set()
  while old!=needed:
   old=set(needed)
   for r in old:
    v=c.pool[r]
    if type(v)==list:
     if v[0]=='tuple':needed.update(v[1])
     else:used.add(v[1]);needed.add(v[4])
  c.pool={r:v for r,v in c.pool.items() if r in needed};c.decl=[r for r in c.decl if r[0] in used]
  yield c
class End(Exception):
 def __init__(self,v):self.v=v
class Model:
 def __init__(self,doc):
  self.d=doc;self.trace=[];self.rules=[];self.struct=[];self.timeline=[];self.paid=[0,0];self.bal=[doc['grant']['W'],doc['grant']['C']];self.visit=collections.defaultdict(int);self.anal=collections.defaultdict(int);self.ordinal=0;self.a=1;self.counter=1;self.vals=dict(doc['pool']);self.known={json.dumps(v,separators=(',',':')):k for k,v in self.vals.items()};self.empty=self.const(['tuple',[]],['builtin','empty-tuple']);self.none=self.const(['case','option',2,0,self.empty],['builtin','none']);self.selection=doc['selection'];self.sample=None
 @staticmethod
 def rkey(r):return json.dumps(r,separators=(',',':')) if isinstance(r,list) else r
 def const(self,v,name):
  k=json.dumps(v,separators=(',',':'))
  if k in self.known:return self.known[k]
  r=name;self.known[k]=r;self.vals[self.rkey(r)]=v;return r
 def get(self,r):return self.vals[self.rkey(r)]
 def shown(self,r):
  v=self.get(r)
  if type(v)==int:return v
  if v[0]=='tuple':return '⟨'+','.join(str(self.shown(x)) for x in v[1])+'⟩'
  return f'{v[1]}.{v[3]}({self.shown(v[4])})'
 def contribution(self,r):v=self.get(r);return max(1,v.bit_length()) if type(v)==int else 1
 def form(self,value):
  k=json.dumps(value,separators=(',',':'))
  if k in self.known:return self.known[k]
  r=['formed',self.counter];self.counter+=1;self.vals[self.rkey(r)]=value;self.known[k]=r;return r
 def charge(self,d,s,activation,kind,q):
  self.visit[d,s]+=1;v=self.visit[d,s];before=self.bal[:];point=[d,s,v];sc=self.d['context']['schedule'];host=sc if isinstance(sc,dict) and sc['selection']==point else None
  request=q[:];debit=[0,0];terminal='commit';phase='Commit';after=None
  if host and host['after']=='before-quote':terminal='stop';phase='HostStop';after='before-quote';request=None
  elif self.bal[0]<q[0]:terminal='cut';phase='WorkCheck' if kind in ('entry','local','literal','call') else 'PairCheck';after='work'
  elif self.bal[1]<q[1]:terminal='cut';phase='PairCheck';after='construction'
  elif host and host['after']=='hold':terminal='stop';phase='HostStop';after='hold'
  else:
   self.ordinal+=1;debit=q[:]
   self.bal=[a-b for a,b in zip(self.bal,q)];self.paid=[a+b for a,b in zip(self.paid,q)]
   if point==self.selection:self.sample=[debit[:],self.bal[:]]
   if host and host['after']=='commit':terminal='commit-stop';after='commit'
  row={'site':f'{d}.{s}','place':point,'activation':activation,'event':kind,'visit':v,'before':before,'request':request,'debit':debit,'paid':self.paid[:],'settled':self.bal[:],'prefix':self.ordinal,'terminal':terminal,'phase':phase,'after':after}
  self.trace.append(row);self.timeline.append(['event',row['site'],v]);return row
 def payid(self,row):return {'activation':1 if row['event']=='entry' else row['activation'] if row['event']!='call' else self.a,'commit_ordinal':row['prefix'],'definition':row['place'][0],'occurrence':row['place'][1],'site':row['site'],'visit':row['visit']}
 def checkend(self,row):
  if row['terminal']=='cut':raise End({'ending':'cut','axis':row['after']})
  if row['terminal'] in ('stop','commit-stop'):raise End({'ending':'stop','cause':'review-stop','after':row['after']})
 def fit(self,p,r,pos,dep,acc,bindings):
  if p[0]=='var':bindings.append((p[1],r,pos,dep));return None
  value=self.get(r);acc.append(['header',pos,dep,r])
  if type(value)==int or value[0]!='case':return {'position':pos,'depth':dep,'reason':'non-case'}
  if (value[1],value[3])!=(p[1],p[2]):return {'position':pos,'depth':dep,'reason':'different-tag','expected':[p[1],2,p[2]],'observed':value[1:4]}
  payload=value[4];acc.append(['slot',pos,dep,payload]);children=p[3]
  if not children:
   acc.append(['header',pos,dep+1,payload]);return None if self.get(payload)==['tuple',[]] else {'position':pos,'depth':dep+1,'reason':'non-empty-payload'}
  return self.fit(children[0],payload,pos,dep+1,acc,bindings)
 def ruleline(self,d,s,activation,target,row,args):
  head={'site':row['site'],'visit':row['visit'],'activation':activation,'target':target,'prefix':row['prefix'],'available':row['settled'],'ready':[x[0] for x in args],'ready_paid':[x[1] for x in args]}
  self.rules.append(head);self.timeline.append(['rule-selection',row['site'],row['visit']]);return head
 def eval(self,d,s,env,a):
  node=self.d['program']['definitions'][d]['sites'][s];kind=node[0]
  if kind in ('local','literal'):
   r=env[node[1]] if kind=='local' else node[1];row=self.charge(d,s,a,kind,[1,0]);self.checkend(row);return r,self.payid(row)
  if kind in ('tuple','case'):
   rr=[self.eval(d,x,env,a)[0] for x in (node[1] if kind=='tuple' else [node[3]])];q=[sum(self.contribution(r) for r in rr)+len(rr)+1,len(rr)+1] if kind=='tuple' else [self.contribution(rr[0])+2,2];row=self.charge(d,s,a,kind,q);self.checkend(row);value=['tuple',rr] if kind=='tuple' else ['case',node[1],2,node[2],rr[0]];return self.form(value),self.payid(row)
  if kind=='case_of':
   self.anal[d,s]+=1;self.struct.append({'transition':'analysis-enter','site':f'{d}.{s}','visit':self.anal[d,s],'prefix':self.ordinal});self.timeline.append(['analysis-enter',f'{d}.{s}',self.anal[d,s]])
   r,pi=self.eval(d,node[1],env,a);assert type(self.get(r))==int;self.struct.append({'transition':'analysis-select','site':f'{d}.{s}','visit':self.anal[d,s],'prefix':self.ordinal,'selection':'Q-CaseNone','reference':self.none});self.timeline.append(['analysis-select',f'{d}.{s}',self.anal[d,s]]);return self.none,pi
  assert kind=='call'
  target=node[1];args=[self.eval(d,x,env,a) for x in node[2]];fn=self.d['program']['definitions'][target];row=self.charge(d,s,a,'call',[1,0]);
  if row['terminal']=='cut':line=self.ruleline(d,s,a,target,row,args);line.update(selection='unreached',phase='WorkCheck');self.checkend(row)
  self.checkend(row);self.a+=1;newa=self.a;callpaid=self.payid(row);line=self.ruleline(d,s,a,target,row,args);line.update(phase='RuleSelection',callee_activation=newa,call_commit_ordinal=row['prefix'],rejected=[])
  for j,ru in enumerate(fn['rules']):
   acc=[];bind=[];fail=None
   for pos,(p,r) in enumerate(zip(ru['patterns'],args),1):
    fail=self.fit(p,r[0],pos,0,acc,bind)
    if fail:break
   if fail:line['rejected'].append({'rule':j,'failure':fail,'accesses':acc,'discarded':[[f'{target}.r{j}.{x}',r,pos,dep] for x,r,pos,dep in bind]});continue
   line.update(selection='matched',selected={'rule':j,'body':ru['body'],'accesses':acc,'substitution':[[f'{target}.r{j}.{x}',r,pos,dep] for x,r,pos,dep in bind]});r,_=self.eval(target,ru['body'],{f'{target}.r{j}.{x}':r for x,r,pos,dep in bind},newa);return r,callpaid
  line.update(selection='unmatched',failure={'definition':target,'argument_references':[x[0] for x in args],'held':[]});raise End({'ending':'failure','definition':target,'arguments':[self.shown(r) for r,_ in args],'refs':[r for r,_ in args],'held':[]})
 def run(self):
  root=self.d['program']['definitions']['main'];row=self.charge('main','entry',None,'entry',[1,0]);
  try:self.checkend(row);r,_=self.eval('main',root['root'],{'main.p':self.d['admissions']['h']},1);end={'ending':'return','result':self.shown(r),'reference':r}
  except End as e:end=e.v
  return {'exit':0,'events':self.trace,'rules':self.rules,'structures':self.struct,'timeline':self.timeline,'end':end,'paid':self.paid,'available':self.bal,'ordinary':end,'linked':self.sample or [[0,0],self.bal]}

def main():
 docs=[];pred=[]
 for c in cases():
  prefix='R'+str(c.r).zfill(2);normal=c.doc(prefix+'-N',selection=['f','again',2] if c.r==19 else ['main','x1',1] if c.r==24 else ['main','c',1]);
  if c.invalid:
   for mode,grant,sch in [('N',{'W':100,'C':30},None),('R',{'W':0,'C':0},None),('S',{'W':100,'C':30},{'selection':['main','c',1],'after':'hold','cause':'review-stop'})]:
    doc=c.doc(prefix+'-'+mode,grant,sch);expect={**c.invalid,'events':[],'rules':[],'structures':[],'timeline':[],'paid':[0,0],'linked':None};docs.append(doc);pred.append(expect)
   continue
  base=Model(normal).run();line=base['rules'][0];p=line['site'].split('.');v=line['visit'];call=next(x for x in base['events'] if x['place']==[p[0],p[1],v]);preW=100-call['before'][0]
  selection=normal['selection'];lanes=[('N',{'W':100,'C':30},None),('R',{'W':preW,'C':30},None)]
  for mode,after in [('B','before-quote'),('S','hold'),('C','commit')]:lanes.append((mode,{'W':100,'C':30},{'selection':[p[0],p[1],v],'after':after,'cause':'review-stop'}))
  if line['selection']=='matched':
   firstbody=next(x for x in base['events'] if x['prefix']==call['prefix']+1);lanes.append(('D',{'W':100-firstbody['before'][0],'C':30},None))
  if c.r in (18,19):
   last=base['rules'][-1];v=last['visit'];place=last['site'].split('.')+[v];call2=next(x for x in base['events'] if x['place']==place);lanes.append(('IR',{'W':100-call2['before'][0],'C':30},None));lanes.append(('IS',{'W':100,'C':30},{'selection':place,'after':'hold','cause':'review-stop'}))
  for mode,g,sch in lanes:
   doc=c.doc(prefix+'-'+mode,g,sch,selection);docs.append(doc);pred.append(Model(doc).run())
 out=[]
 for idx,(doc,expect) in enumerate(zip(docs,pred)):
  raw=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()+b'\n';path=OUT/(doc['start']+'.json');path.write_bytes(raw);out.append({'id':doc['start'],'sha256':SHA(raw),'bytes':len(raw),'expected':expect})
 (OUT/'EXPECTED.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in out));print('frozen cases',len(out),'normal rows',len(list(cases())))
if __name__=='__main__':main()
