"""Independent donor-family tape, no evaluator, no model A imports."""
from collections import Counter
def width(n):return len(format(n,'b'))
def plus(x,y):return [width(x)+width(y)+3*(1+max(width(x),width(y)))+4*width(2*(width(x)+width(y)+2)),width(x+y)]
def minus(x,y):return [2*width(x)+width(y)+2*(1+max(width(x),width(y)))+4*width(2*(width(x)+width(y)+2)),width(max(0,x-y))]
def comparison(x,y):
 a,b=width(x),width(y)
 return ('compare.same-width' if a==b else 'compare.different-width',[a+b+4+4*width(2*(a+b+2))+(2*a if a==b else 0),2])
def input_nat(doc):
 v=doc['pool'][doc['admissions'][doc['offered'][0]]]
 return v if type(v)==int else int(v[2][::-1],2)
def valid(doc):
 s=doc['context']['schedule']
 if isinstance(s,str):return s=='no-external-interruption'
 d,o,k=s['selection']
 if d not in doc['program']['definitions'] or not isinstance(k,int) or k<=0:return False
 if s['after'] not in {'before-quote','hold','commit'}:return False
 if o=='entry':return d==doc['program']['entry']
 site=doc['program']['definitions'][d]['sites'].get(o)
 return bool(site and site[0] in {'local','literal','call','tuple','case','prim','get','length'})
def tape(doc,donor):
 seq=[];v=Counter();x=input_nat(doc)
 def frame(d,o,k,p,a):return [d,o,k,p,a]
 def add(d,o,row,price,f,activation=1,subs=(),jump=False):
  v[d,o]+=1;seq.append({'site':[d,o,v[d,o]],'activation':activation,'planned_row':row,'price':list(price),'context':f[:],'subjects':list(subs),'jump_candidate':jump})
 def emit(o,row,p,fs,ac=1,sub=(),jump=False,d='main'):add(d,o,row,p,fs,ac,sub,jump)
 def read(o,fs,ac=1,d='main',literal=False,subs=()):emit(o,'literal.read' if literal else 'local.read',[1,0],fs,ac,subs,d=d)
 def args(d,o,which,items,fs,ac): 
  for i,(s,l) in enumerate(items):read(s,fs+[frame(d,o,which,i,ac)],ac,d,l)
 emit('entry','top.entry',[1,0],[])
 if donor<=10:
  fs=[]
  def ini(o):return fs+[frame('main',o,'let-init',0,1)]
  def done(o):fs.append(frame('main',o,'let-body',0,1))
  def binary(bind,site,one,two,p0,row):
   f=ini(bind);args('main',site,'operand',[one,two],f,1);emit(site,row,p0,f);done(bind)
  binary('a','addA',('ax',False),('aone',True),plus(x,1),'add.natural')
  binary('b','subB',('ba',False),('bone',True),minus(x+1,1),'sub.natural')
  r,p=comparison(x,x);binary('c','cmpC',('cb',False),('cx',False),p,r)
  k=2+(donor-1)%3
  f=ini('d');args('main','tupD','field',[('db',False),('dc',False),('dk',True)],f,1);emit('tupD','tuple.form',[width(x)+1+width(k)+4,4],f);done('d')
  f=ini('e');args('main','lenE','operand',[('ed',False)],f,1);emit('lenE','length.tuple',[3,2],f);done('e')
  binary('f','getF',('fd',False),('fi',True),[4,0],'get.inside')
  f=ini('g');args('main','caseG','payload',[('gf',False)],f,1);emit('caseG','case.form',[width(k)+2,2],f);done('g')
  f=ini('h');read('hg',f+[frame('main','anaH','subject',0,1)],subs=[['main','anaH',1,1]]);read('hp',f+[frame('main','anaH','arm',0,1)]);done('h')
  for op in ['add','sub','compare']:binary('wrong'+op,'wrong_'+op,('wg_'+op,False),('w1_'+op,True),[3,0],op+'.wrong-kind')
  binary('wrongget','getWrong',('wgg',False),('wgi',True),[3,0],'get.wrong-kind')
  f=ini('wronglength');args('main','lenWrong','operand',[('wlg',False)],f,1);emit('lenWrong','length.wrong-kind',[2,0],f);done('wronglength')
  binary('outside','getOutside',('ogd',False),('ogi',True),[4,0],'get.outside')
  f=fs+[frame('main','startLoop','argument',0,1)];args('main','initialOrder','operand',[('ih',False),('iz',True)],f,1);r,p=comparison(k,0);emit('initialOrder',r,p,f)
  read('in',fs+[frame('main','startLoop','argument',1,1)]);read('ia',fs+[frame('main','startLoop','argument',2,1)]);emit('startLoop','call.ordinary',[1,0],fs)
  cf=fs+[frame('main','startLoop','callee',0,1)]
  for i in range(k):
   ac=i+2;n=k-i;acc=x+i
   f=cf+[frame('loop','newN','let-init',0,ac)];args('loop','stepN','operand',[('oldN',False),('oneN',True)],f,ac);emit('stepN','sub.natural',minus(n,1),f,ac,d='loop')
   f=cf+[frame('loop','newN','let-body',0,ac)]
   f1=f+[frame('loop','newA','let-init',0,ac)];args('loop','stepA','operand',[('oldA',False),('oneA',True)],f1,ac);emit('stepA','add.natural',plus(acc,1),f1,ac,d='loop')
   f=f+[frame('loop','newA','let-body',0,ac)]
   f1=f+[frame('loop','jump','argument',0,ac)];args('loop','nextMode','operand',[('cmpN',False),('zeroN',True)],f1,ac);r,p=comparison(n-1,0);emit('nextMode',r,p,f1,ac,d='loop')
   read('passN',f+[frame('loop','jump','argument',1,ac)],ac,'loop');read('passA',f+[frame('loop','jump','argument',2,ac)],ac,'loop');emit('jump','call.ordinary',[1,0],f,ac,jump=True,d='loop')
  read('done',cf,k+2,'loop');return seq,'return',{'result':x+k}
 if 11<=donor<=15:
  args('main','sum','operand',[('xread',False),('one',True)],[],1);emit('sum','add.natural',plus(x,1),[]);return seq,'return',{'result':x+1}
 if 21<=donor<=25:
  args('main','outer','argument',[('x1',False),('x2',False)],[],1);emit('outer','call.ordinary',[1,0],[]);return seq,'failure',{'failure':{'definition':'f','arguments':[x,x],'held':[]}}
 if 26<=donor<=30:
  read('xread',[frame('main','pair','field',0,1)]);f=[frame('main','pair','field',1,1)];read('one',f+[frame('main','some','payload',0,1)],literal=True);emit('some','case.form',[3,2],f);emit('pair','tuple.form',[width(x)+4,3],[]);return seq,'return',{'result':['tuple',[x,['case','option',1,1]]]}
 if donor==44:
  read('init',[frame('main','bind','let-init',0,1)],literal=True);read('body',[frame('main','bind','let-body',0,1)]);return seq,'return',{'result':1}
 raise AssertionError(donor)
def run(doc,donor):
 if not valid(doc):return {'ending':'tool-error','exit':2,'events':[],'ordinary_projection':None,'linked_projection':None,'balances':None}
 full,ending,ord0=tape(doc,donor);s=doc['context']['schedule'];g=[doc['grant']['W'],doc['grant']['C']]
 stop=None;records=[];paid=0;cw=cc=0
 for t in full:
  p=t['price'];hit=isinstance(s,dict) and s['selection']==t['site'];z=s['after'] if hit else 'commit'
  if z=='commit':paid+=1;cw+=p[0];cc+=p[1]
  if z!='before-quote':assert cw<=g[0] and cc<=g[1] and (z!='hold' or (cw+p[0]<=g[0] and cc+p[1]<=g[1]))
  outstanding=p if z=='hold' else [0,0];debit=p if z=='commit' else [0,0]
  rec={**t,'phase':z,'requested':None if z=='before-quote' else p,'event_debit':debit,'outstanding_at_stop':outstanding,'available_after_settlement':[g[0]-cw,g[1]-cc]}
  records.append(rec)
  if hit:
   ending='interrupt';ord0={'stop':{'cause':s['cause']}}
   stop={'after':z,'site':t['site'],'activation':t['activation'],'cause':s['cause'],'committed_prefix':paid,'committed_pair':[cw,cc],'outstanding_at_stop':outstanding,'release_once':p if z=='hold' else None,'outstanding_final':[0,0],'subject_cuts':t['subjects'][::-1],'logical_open_context':t['context']}
   if z!='before-quote':stop['scheduled_stage']='after_full_hold' if z=='hold' else 'after_commit'
   break
 balances=[g[0]-cw,g[1]-cc];ordinary={**ord0,'public_actions':[],'later_readable_state':{}}
 sample=[x for x in records if x['site']==doc['selection'] and x['phase']=='commit']
 linked={**ordinary,'selected_debit':sample[0]['event_debit'] if sample else [0,0],'available':sample[0]['available_after_settlement'] if sample else balances}
 return {'ending':ending,'exit':0,'events':records,'ordinary_projection':ordinary,'linked_projection':linked,'balances':balances,'committed_prefix':paid,'committed_pair':[cw,cc],'stop':stop}
