import copy,json,pathlib,hashlib
P=pathlib.Path(__file__).parent;Q=P.parent
def load(p):return json.loads(p.read_bytes())
def canon(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
base=load(P/'corrected/docs/start/first.json')
def fresh(key):
 d=copy.deepcopy(base);d['batch']='D0388';d['start']=key;return d
def edit(d,fn):fn(d);return d
def setroot(d,sites,root):
 d['program']['definitions']={'main':{'parameters':['x'],'root':root,'sites':sites}}
def rul(d,pat,body='literal',argc=1):
 s={'call':['call','f',[f'a{i}' for i in range(argc)]]}
 for i in range(argc):s[f'a{i}']=['local','main.x']
 setroot(d,s,'call');d['program']['definitions']['f']={'parameters':[f'p{i}' for i in range(argc)],'rules':[{'patterns':pat,'body':'body'}],'sites':{'body':['literal','two'] if body=='literal' else ['local','f.r0.v']}}
def addrow(rows,key,d,kind,paid=None,site=None,cause=None,expected=None,sample=None,observers=('ordinary','linked-exact'),request=None,deficits=None,stderr=None):
 rows.append(dict(key=key,doc=d,kind=kind,paid=paid,site=site,cause=cause,expected=expected,sample=sample,observers=observers,request=request,deficits=deficits,stderr=stderr))
def build():
 R=[];A=lambda *a,**kw:addrow(R,*a,**kw)
 # exact grants: selection sum
 for key,w,c,k,paid,req,df in [
 ('fund-exact',36,3,'return',[36,3],[33,3],[0,0]),('fund-more',37,4,'return',[36,3],[33,3],[0,0]),('work-less',35,3,'stop',[3,0],[33,None],[1,None]),('construction-less',36,2,'stop',[3,0],[33,3],[0,1]),('both-less',35,2,'stop',[3,0],[33,None],[1,None]),('work0',0,3,'stop',[0,0],[1,0],[1,0]),('read1',1,3,'stop',[1,0],[1,0],[1,0]),('read2',2,3,'stop',[2,0],[1,0],[1,0])]:
  d=fresh(key);d['grant']={'W':w,'C':c};site='main.entry' if w==0 else 'main.left' if w==1 else 'main.right' if w==2 else 'main.sum'
  # width alternatives {3,4}; deficits at C3 {0,1}, C2 {1,2} unknown; no selected sum commit on any stop
  sample=([33,3],[w-36,c-3]) if k=='return' else ([0,0],[w-paid[0],c-paid[1]])
  A(key,d,k,paid,site,'work' if k=='stop' and w<36 else 'construction' if k=='stop' else None,7 if k=='return' else None,sample,request=req,deficits=df)
 # absent positive visit, observer boundary
 for key,sel,cause in [('visit2',['main','sum',2],None),('visit0',['main','sum',0],'visit-zero'),('unknown',['main','ghost',1],'unknown-occurrence'),('both-selection',['main','ghost',0],'MULTI')]:
  d=fresh(key);d['selection']=sel
  A(key,d,'return',[36,3],'main.sum',expected=7,observers=('ordinary',))
  A(key,d,'return' if cause is None else 'tool' if cause=='MULTI' else 'pre',paid=[36,3] if cause is None else None,site='main.sum' if cause is None else None,cause=None if cause is None or cause=='MULTI' else cause,expected=7 if cause is None else None,sample=([0,0],[4,2]) if cause is None else None,observers=('linked-exact',),stderr='2 pre-entry faults' if cause=='MULTI' else None)
 # scope rooted simple and selected root
 d=fresh('zero-end');setroot(d,{'id':['local','main.x']},'id');d['selection']=['main','id',1];d['grant']={'W':2,'C':0};A('zero-end',d,'return',[2,0],'main.id',expected=5,sample=([1,0],[0,0]))
 d=fresh('none');d['pool']['empty']=['tuple',[]];d['admissions']['input']='empty';A('none',d,'return',[7,0],'main.sum',expected='option.0(⟨⟩)',sample=([4,0],[33,5]))
 # cheapest ordinary ruled call
 for key,w,match in [('ruled-exact',4,True),('ruled-call-stop',2,True),('ruled-body-stop',3,True),('unmatched',3,False),('unmatched-more',4,False)]:
  d=fresh(key);rul(d,[['var','v']] if match else [['con','option',1,[['var','v']]]],body='read' if match else 'literal');d['grant']={'W':w,'C':0};d['selection']=['main','call',1]
  if not match:k='failure';paid=[3,0];site='main.call';ret={'definition':'f','arguments':[5]}
  elif w==4:k='return';paid=[4,0];site='f.body';ret=5
  else:k='stop';paid=[w,0];site='main.call' if w==2 else 'f.body';ret=None
  A(key,d,k,paid,site,'work' if k=='stop' else None,ret,([1,0],[w-3,0]) if w>=3 else ([0,0],[0,0]))
 # waiting call as operand, failure suppress outer
 for key,w,match in [('waiting-stop',3,True),('waiting-failure',3,False),('waiting-return',37,True)]:
  d=fresh(key);rul(d,[['var','v']] if match else [['con','option',1,[['var','v']]]],body='read' if match else 'literal')
  m=d['program']['definitions']['main'];m['root']='sum';m['sites']['sum']=['prim','add',['call','right']];m['sites']['right']=['literal','two'];d['selection']=['main','sum',1];d['grant']={'W':w if key!='waiting-return' else 38,'C':3}
  k='failure' if not match else 'stop' if w==3 else 'return';p=[3,0] if k!='return' else [38,3]
  A(key,d,k,p,'main.call' if not match else 'f.body' if w==3 else 'main.sum','work' if k=='stop' else None,{'definition':'f','arguments':[5]} if not match else 7 if k=='return' else None,([0,0],[0,3]) if k!='return' else ([33,3],[0,0]))
 # self tail repeating; each read/call pay 1, entry1, stop next read/call.
 for w in (1,2,3,4,5,6):
  key='self-'+str(w);d=fresh(key);setroot(d,{'again':['call','main',['a']],'a':['local','main.x']},'again');d['selection']=['main','again',2];d['grant']={'W':w,'C':0}
  A(key,d,'stop',[w,0],'main.a' if w%2 else 'main.again','work',sample=([1,0],[w-5,0]) if w>=5 else ([0,0],[0,0]))
 # interruptions each boundary; use actual legal language marker, not physical fault
 for target,prefix,quote in [('entry',0,[1,0]),('sum',3,[33,3])]:
  for phase in ('before-quote','hold','commit'):
   k='host-'+target+'-'+phase;d=fresh(k);d['context']['schedule']={'selection':['main',target,1],'after':phase,'cause':'test-cut'};d['selection']=['main',target,1]
   paid=[prefix,0] if phase!='commit' else [prefix+quote[0],quote[1]];sample=(quote,[40-paid[0],5-paid[1]]) if phase=='commit' else ([0,0],[40-paid[0],5-paid[1]])
   A(k,d,'host',paid,'main.'+target,'test-cut',sample=sample)
 for phase in ('before-quote','hold','commit'):
  k='host-ruled-'+phase;d=fresh(k);rul(d,[['var','v']],body='read');d['selection']=['main','call',1];d['context']['schedule']={'selection':['main','call',1],'after':phase,'cause':'test-cut'}
  paid=[3,0] if phase=='commit' else [2,0];A(k,d,'host',paid,'main.call','test-cut',sample=([1,0],[37,5]) if phase=='commit' else ([0,0],[38,5]))
 # work/marker ordering: before-quote wins at reached site, hold/commit not reached when work fails
 for phase in ('before-quote','hold','commit'):
  k='compete-'+phase;d=fresh(k);d['grant']={'W':35,'C':3};d['context']['schedule']={'selection':['main','sum',1],'after':phase,'cause':'test-cut'}
  A(k,d,'host' if phase=='before-quote' else 'stop',[3,0],'main.sum','test-cut' if phase=='before-quote' else 'work',sample=([0,0],[32,3]))
 d=fresh('unused-marker');d['context']['schedule']={'selection':['main','sum',2],'after':'commit','cause':'test-cut'};A('unused-marker',d,'return',[36,3],'main.sum',expected=7,sample=([33,3],[4,2]))
 # single grounds
 def pre(k,c,fn,obs=('ordinary','linked-exact')):
  d=fresh(k);fn(d);A(k,d,'pre',cause=c,observers=obs)
 pre('missing-grant','missing-required-grant',lambda d:d['grant'].pop('C'))
 pre('unadmitted','unadmitted-handle',lambda d:d['admissions'].clear())
 pre('builtin-redeclared','built-in-choice-redeclared',lambda d:d['declarations'].append(['option',2]))
 pre('duplicate-choice','duplicate-choice-declaration',lambda d:d['declarations'].extend([['colour',2],['colour',2]]))
 def inputcase(d,count,j):d['pool']['p']=['case','option',count,j,'five'];d['admissions']['input']='p'
 pre('root-descriptor','choice-descriptor-outside-program',lambda d:inputcase(d,3,1))
 pre('root-ordinal','root-case-number-out-of-range',lambda d:inputcase(d,2,2))
 def con(d,ch,j):setroot(d,{'r':['case',ch,j,'a'],'a':['local','main.x']},'r');d['selection']=['main','r',1]
 pre('undeclared-con','undeclared-choice',lambda d:con(d,'bad',0))
 pre('con-ordinal','case-number-out-of-range',lambda d:con(d,'option',2))
 def analysis(d,ch,branches,else_):
  s={'r':['case_of','a',ch,branches,else_],'a':['local','main.x']};s.update({t:['literal','two'] for _,t in branches})
  if else_:s[else_]=['literal','two']
  setroot(d,s,'r');d['selection']=['main','a',1]
 pre('undeclared-analysis','undeclared-analysis-choice',lambda d:analysis(d,'bad',[[0,'b']],'e'))
 pre('duplicate-branch','duplicate-branch-number',lambda d:analysis(d,'option',[[0,'b'],[0,'c']],'e'))
 pre('branch-range','branch-number-out-of-range',lambda d:analysis(d,'option',[[2,'b']],'e'))
 pre('incomplete-analysis','incomplete-case-coverage',lambda d:analysis(d,'option',[[0,'b']],None))
 def ruled(d,patterns,argc=1):rul(d,patterns,argc=argc);d['selection']=['main','call',1]
 def empty(d):
  ruled(d,[['var','v']]);d['program']['definitions']['f']['rules']=[];d['program']['definitions']['f']['sites']={}
 pre('empty-rules','empty-rule-definition',empty)
 pre('head-arity','rule-head-arity',lambda d:ruled(d,[]))
 pre('duplicate-variable','duplicate-pattern-variable',lambda d:ruled(d,[['var','v'],['var','v']],2))
 pre('pattern-choice','undeclared-pattern-choice',lambda d:ruled(d,[['con','bad',0,[]]]))
 pre('pattern-range','pattern-alternative-out-of-range',lambda d:ruled(d,[['con','option',2,[]]]))
 def profileanalysis(d):analysis(d,'option',[[0,'b']],'e');d['context']['descriptors']['profile']='a3a-pair'
 pre('missing-analysis-row','missing-operation-row',profileanalysis)
 def profilerule(d):ruled(d,[['var','v']]);d['context']['descriptors']['profile']='a3a-pair'
 pre('missing-rule-row','missing-operation-row',profilerule)
 d=fresh('structural-selection');setroot(d,{'l':['let','a','b'],'a':['local','main.x'],'b':['local','main.l']},'l');d['selection']=['main','l',1]
 A('structural-selection',d,'return',[3,0],'main.b',expected=5,observers=('ordinary',))
 A('structural-selection',d,'pre',cause='structural-selection',observers=('linked-exact',))
 # multi independent grounds and document error priority
 d=fresh('multi-grant-handle');d['grant']={};d['admissions']={};A('multi-grant-handle',d,'tool',stderr='2 pre-entry faults')
 d=fresh('multi-option');d['declarations']=[['option',2],['option',2]];A('multi-option',d,'tool',stderr='3 pre-entry faults')
 d=fresh('doc-first');d['grant']={};d['admissions']={};d['program']['definitions']['main']['root']='absent';A('doc-first',d,'tool',stderr='unknown site')
 d=fresh('bad-schedule');d['context']['schedule']={'selection':['main','missing',1],'after':'commit','cause':'test-cut'};A('bad-schedule',d,'tool')
 d=fresh('b14');analysis(d,'option',[[0,'b']],'e');m=d['program']['definitions']['main'];m['sites']['sum']=['prim','add',['r','v']];m['sites']['v']=['literal','two'];m['root']='sum';d['grant']={'W':0,'C':0};A('b14',d,'tool',stderr='analysis as a live primitive operand')
 d=fresh('raw-malformed');A('raw-malformed',d,'tool',stderr=None);R[-1]['raw']='{'
 # bound exact examples
 for file,r,p in [('first.json',7,[36,3]),('times.json',42,[639,55]),('no-solution.json','contradiction.0(⟨⟩)',[6682,455])]:
  d=load(P/'corrected/docs/start'/file);key='bound-'+file[:-5];A(key,d,'return',p,expected=r)
 return R
if __name__=='__main__':
 R=build();(P/'starts').mkdir(exist_ok=True)
 with open(P/'PREDICTIONS.jsonl','w') as f:
  for i,r in enumerate(R):
   doc=r.pop('doc');b=r.pop('raw',None);b=b.encode() if b is not None else canon(doc)
   path='starts/'+f'{i:03}-{r["key"]}.json';(P/path).write_bytes(b)
   r.update(path=path,sha256=hashlib.sha256(b).hexdigest(),purchase=doc['batch']+'/'+doc['start'] if r['key']!='raw-malformed' else 'start/unread')
   print(json.dumps(r,ensure_ascii=False,separators=(',',':')),file=f)
