import copy,json,pathlib
S=pathlib.Path(__file__).resolve().parent.parent/'source'
def base(name,profile='a4-pair'):
 d=dict(batch='DOT471',start=name,context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile=profile),export='b',program='P'+name,schedule='no-external-interruption',scope='serial-root'),declarations=[],grant=dict(W=2**80,C=2**80),offered=['h0'],pool={'zero':0,'one':1,'input':2},builtin_pool=[],selection=['d','entry',1],admissions={'h0':'input'},program=dict(entry='d',definitions={'d':dict(parameters=['x'],root='v',sites={'v':['local','d.x']})}))
 return d
def pre(profile,kind,index=0):
 d=base(f'{profile}-{kind}-{index}',profile)
 if kind=='builtin':d['declarations']=[['truth',2]]
 elif kind=='undeclared':d['program']['definitions']['d']=dict(parameters=['x'],root='v',sites={'v':['case','missing',0,'a'],'a':['local','d.x']})
 elif kind=='alt':d['declarations']=[['mine',1]];d['program']['definitions']['d']=dict(parameters=['x'],root='v',sites={'v':['case','mine',1,'a'],'a':['local','d.x']})
 elif kind=='duplicate':d['declarations']=[['mine',1],['mine',1]]
 elif kind=='count0':d['declarations']=[['mine',0]]
 return d
def limit(name,amount=2**62,zero=False):
 d=base(name);d['pool']['amount']=amount
 d['program']['definitions']['d']=dict(parameters=['x'],root='r',sites={'r':['prim','shl',['a','b']],'a':['literal','zero' if zero else 'one'],'b':['literal','amount']})
 return d
def prepanel():
 for profile in ('a3a-pair','a3b-pair','a4-pair'):
  for k in ('builtin','duplicate','undeclared','alt','builtin-order','builtin-option','analysis-row','analysis-choice','analysis-alt','analysis-dup','analysis-incomplete','rule-empty','rule-arity','rule-choice','rule-alt','rule-duplicate'):
   d=pre(profile,k)
   if k.startswith('builtin-'):d['declarations']=[[k.split('-')[1],2]]
   if k.startswith('analysis-'):
    choice='missing' if k=='analysis-choice' else 'truth';a=[[0,'z']]
    if k=='analysis-alt':a=[[9,'z']]
    if k=='analysis-dup':a=[[0,'z'],[0,'x']]
    fallback=None if k=='analysis-incomplete' else 'x'
    # if analysis-row intentionally complete via fallback; E3a missing row is ground.
    ds={'r':['case_of','p',choice,a,fallback],'p':['local','d.x'],'z':['literal','zero'],'x':['literal','one']}
    if fallback is None and len(a)==1:ds.pop('x')
    d['program']['definitions']['d']=dict(parameters=['x'],root='r',sites=ds)
   if k.startswith('rule-'):
    d['program']['definitions']['d']=dict(parameters=['x'],root='c',sites={'c':['call','f',['a']],'a':['local','d.x']})
    patterns=[['var','a']]
    if k=='rule-choice':patterns=[['con','missing',0,[['var','a']]]]
    if k=='rule-alt':patterns=[['con','truth',9,[['var','a']]]]
    if k=='rule-arity':patterns=[]
    if k=='rule-duplicate':
     d['program']['definitions']['d']['sites']['c']=['call','f',['a','b']];d['program']['definitions']['d']['sites']['b']=['literal','zero'];patterns=[['var','a'],['var','a']]
    params=['u','v'] if k=='rule-duplicate' else ['u']
    d['program']['definitions']['f']=dict(parameters=params,rules=[] if k=='rule-empty' else [dict(patterns=patterns,body='b')],sites={} if k=='rule-empty' else {'b':['literal','one']})
   yield d
def second_visit():
 d=base('second-visit');d['admissions']={'h0':'one'};d['pool']['amount']=2000001
 d['program']['definitions']['d']=dict(parameters=['x'],root='l',sites={'l':['let','r','c'],'r':['prim','shl',['a','b']],'a':['literal','one'],'b':['local','d.x'],'c':['call','d',['k']],'k':['literal','amount']})
 return d
def account():
 d=base('account-limit');d['pool']['amount']=2**61
 d['program']['definitions']['d']=dict(parameters=['x'],root='l',sites={'l':['let','r','s'],'r':['prim','shl',['a','b']],'a':['literal','zero'],'b':['literal','amount'],'s':['prim','shl',['c','d']],'c':['literal','zero'],'d':['literal','amount']})
 return d
