"""Independent count controls for separate E3-d caps. Frozen before invocation."""
import json,hashlib
from reader import classify_start
def base():
 return dict(batch='bounds',start='bounds',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',scope='serial-root',schedule='no-external-interruption'),pool={'z':0},admissions={'h':'z'},offered=['h'],builtin_pool=[],grant={'W':10,'C':0},declarations=[],program={'entry':'d','definitions':{'d':{'parameters':['p'],'sites':{'r':['local','d.p']},'root':'r'}}},selection=['d','r',1])
def case(label,d,want):
 d['start']=label;b=(json.dumps(d,separators=(',',':'))+'\n').encode();got,g,_,_=classify_start(b,'ordinary')
 print(json.dumps(dict(case=label,expected=want,admission=got,grounds=len(g) if type(g)==list else None,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),match=got==want)))
for n in [1,2]:
 d=base();d['pool']['bad']=['case','unknown',1,0,'z'];d['builtin_pool']=['bad']*n
 case('reserved-repeat-'+str(n),d,'PRE_ENTRY_ONE' if n==1 else 'PRE_ENTRY_MULTIPLE')
for levels in [16,17]:
 for res,bad in [(False,False),(True,False),(True,True)]:
  d=base();ch='z'
  if bad:d['pool']['bad']=['case','unknown',1,0,'z'];ch='bad'
  for i in range(levels):n='q'+str(i);d['pool'][n]=['tuple',[ch,ch]];ch=n
  if res:d['builtin_pool']=[ch]
  else:d['admissions']['h']=ch
  expected=('DOCUMENT_REFUSED' if not res or bad and levels==17 else 'PRE_ENTRY_MULTIPLE' if bad else 'ADMITTED')
  case(f'path-{levels}-{res}-{bad}',d,expected)
for n in [100000,100001]:
 d=base();d['pool']={str(i):i for i in range(n)};d['admissions']={'h':'0'};d['builtin_pool']=list(d['pool'])
 case('fresh-'+str(n),d,'ADMITTED' if n==100000 else 'DOCUMENT_REFUSED')
