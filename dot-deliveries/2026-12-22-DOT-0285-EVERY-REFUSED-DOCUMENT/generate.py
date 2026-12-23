"""Hand-listed expected predicates independent of checker. Tiny documents only."""
import json,copy,hashlib
from pathlib import Path
P=Path('.');cases=[];G=lambda s:list(sorted(s))
def base():
 return {'batch':'B','start':'S','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3a-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'n':1},'admissions':{'h':'n'},'offered':['h'],'grant':{'W':8,'C':2},'declarations':{},'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'sites':{'x':['local','d.p']},'root':'x'}}},'selection':['d','entry',1],'builtin_pool':[]}
def sites(d):return d['program']['definitions']['d']['sites']
def df(d):return d['program']['definitions']['d']
def defs(d):return d['program']['definitions']
def setp(d,k,v):d[k]=v;return d
def ss(d,x):df(d)['sites']=x;return d
def eset(d,root,entries):df(d)['root']=root;df(d)['sites']=entries;return d
def makecase(choice='option',n=0):
 return eset(base(),'x',{'x':['case',choice,n,'y'],'y':['local','d.p']})
def analysis(choice='option',branches=((0,'y'),),otherwise='z',params=('p',)):
 d=base();d['declarations']={'a':1}
 rows={'x':['case_of','s',choice,[list(b) for b in branches],otherwise], 's':['local','d.p']}
 for j,t in branches: rows[t]=['local','d.p']
 if otherwise:rows[otherwise]=['local','d.p']
 return eset(d,'x',rows)
def rooted(name='option',count=2,j=0,route='offered'):
 d=base();d['pool']['e']=['tuple',[]];d['pool']['c']=['case',name,count,j,'e']
 if route=='offered':d['admissions']['h']='c'
 elif route=='literal':sites(d)['x']=['literal','c']
 elif route=='builtin':d['builtin_pool']=['c']
 return d
def helper(ps,params=('q',),rules=True):
 d=base(); defs(d)['f']={'parameters':list(params),'sites':{'x':['literal','n']},'rules':[{'patterns':ps,'body':'x'}]} if rules else {'parameters':list(params),'sites':{'x':['literal','n']},'root':'x'}
 return d
def encode(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def add(name,source,bad,expect,good=None,why='',observer='linked-exact',frame='document'):
 raw=encode(bad) if isinstance(bad,dict) else bad
 ok=encode(good) if isinstance(good,dict) else good or encode(base())
 cases.append({'name':name,'source':source,'observer':observer,'frame':frame,'bad_hex':raw.hex(),'healthy_hex':ok.hex(),'expected':[expect[0],G(expect[1])],'healthy_expected':['admitted',[]],'note':why})
def one(n,s,d,code,good=None,why='',observer='linked-exact',frame='document'):
 add(n,s,d,('document-error',[code]),good,why,observer,frame)
def pre(n,s,d,cause,good=None,why='',observer='linked-exact'):
 add(n,s,d,('pre-entry',[cause]),good,why,observer)
def multi(n,s,d,gs,good=None,why='',observer='linked-exact'):
 add(n,s,d,('multiple',gs),good,why,observer)

# Reader and envelope, fixed-shape substitutions.
b=base();raw=encode(b)
for n,bad,code in [
 ('duplicate-member',raw.replace(b'"batch":"B"',b'"batch":"B","batch":"B"',1),'D-DUP-MEMBER'),
 ('leading-zero',raw.replace(b'"n":1',b'"n":01',1),'D-NUMERAL'),
 ('fraction',raw.replace(b'"n":1',b'"n":1.0',1),'D-NUMERAL'),
 ('negative',raw.replace(b'"n":1',b'"n":-1',1),'D-NUMERAL'),
 ('exponent',raw.replace(b'"n":1',b'"n":1e0',1),'D-NUMERAL'),
 ('boolean',raw.replace(b'"n":1',b'"n":true',1),'D-TOKEN'),
 ('escape',raw.replace(b'"batch":"B"',b'"batch":"\\u0042"',1),'D-ESCAPE'),
 ('control',raw.replace(b'"batch":"B"',b'"batch":"\x01"',1),'D-CONTROL'),
 ('invalid-utf8',raw.replace(b'"batch":"B"',b'"batch":"\xff"',1),'D-UTF8'),
 ('surrogate-utf8',raw.replace(b'"batch":"B"',b'"batch":"\xed\xa0\x80"',1),'D-UTF8'),
 ('missing-comma',raw.replace(b',"start"',b'"start"',1),'D-JSON'),
 ('incomplete-json',raw[:-1],'D-JSON'),
 ]: one(n,'Q01–Q03',bad,code,raw)
one('empty-file','Q04',b'','D-FRAMING',raw+b'\n',frame='lf-eof')
one('no-terminal-lf','Q04',raw,'D-FRAMING',raw+b'\n',frame='lf-eof')
one('trailing-file-data','Q04',raw+b'\n{}\n','D-JSON',raw+b'\n',frame='lf-eof')
for k in ('admission_mode','rule_mode','guard_mode','reading','fixture_key','statement','result_maps','unknown'):
 d=base();d[k]='x';one('excluded-'+k,'Q06',d,'D-UNKNOWN-MEMBER')
for k in ('batch','context','pool','admissions','offered','grant','declarations','program','selection','builtin_pool'):
 d=base();del d[k];one('missing-'+k,'Q05',d,'D-MISSING-MEMBER')
d=base();d['context']['z']=0;one('unknown-context','Q06',d,'D-UNKNOWN-MEMBER')
d=base();del d['context']['scope'];one('missing-context-scope','Q05',d,'D-MISSING-MEMBER')
d=base();d['context']['descriptors']['z']=0;one('unknown-descriptor','Q06',d,'D-UNKNOWN-MEMBER')
d=base();d['grant']['z']=0;one('unknown-grant-member','Q06',d,'D-UNKNOWN-MEMBER')
d=base();d['program']['z']=0;one('unknown-program-member','Q06',d,'D-UNKNOWN-MEMBER')
d=base();df(d)['z']=0;one('unknown-definition-member','Q06',d,'D-UNKNOWN-MEMBER')
d=base();d['batch']=1;one('batch-type','Q05',d,'D-LABEL-TYPE')
d=base();d['context']['program']=1;one('context-type','Q05',d,'D-CONTEXT-TYPE')
d=base();d['context']['descriptors']['hash']=1;one('descriptor-type','Q05',d,'D-DESCRIPTOR-TYPE')
d=base();d['context']['export']='a';one('export','Q05',d,'D-EXPORT')
d=base();d['context']['scope']='x';one('scope','Q05',d,'D-SCOPE')
d=base();d['grant']['W']='8';one('grant-type','Q05',d,'D-GRANT-TYPE')
d=base();d['selection']=['d','entry'];one('selection-shape','Q05',d,'D-SELECTION')
d=base();d['selection']=['d','entry','1'];one('selection-visit-type','Q05',d,'D-SELECTION')
d=base();d['offered']=[];one('offered-count','Q05',d,'D-OFFERED')
d=base();d['admissions']['h']=1;one('admissions-shape','Q05',d,'D-ADMISSION-SHAPE')
d=base();d['builtin_pool']=1;one('reserved-shape','Q05',d,'D-RESERVED-SHAPE')
d=base();d['admissions']['h']='z';one('dangling-admission','Q08',d,'D-ADMISSION-REFERENCE')
d=base();d['builtin_pool']=['z'];one('dangling-reserved','Q08',d,'D-RESERVED-REFERENCE')
d=base();d['pool']=[];one('pool-shape','Q07',d,'D-POOL-SHAPE')
d=base();d['pool']['n']='1';one('pool-entry','Q07',d,'D-POOL-ENTRY')
for name,bad,good in [('binary-zero-width',['natural',0,''],['natural',1,'0']),('binary-length',['natural',2,'1'],['natural',1,'1']),('binary-digit',['natural',1,'2'],['natural',1,'1']),('binary-high-zero',['natural',2,'10'],['natural',2,'11'])]:
 d=base();d['pool']['n']=bad;h=base();h['pool']['n']=good;one(name,'Q07',d,'D-BINARY',h)
d=base();d['pool']['z']=['tuple',['q']];h=base();h['pool']['z']=['tuple',['n']];one('offroot-reference','Q08',d,'D-POOL-REFERENCE',h)
d=base();d['pool']['z']=['tuple',['z']];h=base();h['pool']['z']=['tuple',['n']];one('offroot-cycle','Q08',d,'D-POOL-CYCLE',h)
d=base();d['pool']['z']=['natural',1,'1'];h=base();h['pool']['z']=['natural',1,'0'];one('duplicate-content','Q08',d,'D-POOL-CONTENT',h)
d=base();d['pool']['z']=['case','option',2,'0','n'];h=base();h['pool']['z']=['case','option',2,0,'n'];one('stored-case-shape','Q07',d,'D-POOL-ENTRY',h)
d=base();d['declarations']=1;one('declarations-container','Q09',d,'D-DECLARATION-SHAPE')
d=base();d['declarations']={'a':'1'};h=base();h['declarations']={'a':1};one('declaration-count','Q09',d,'D-DECLARATION-SHAPE',h)
d=base();d['declarations']={'a.':1};h=base();h['declarations']={'a':1};one('choice-name-mark','Q09',d,'D-CHOICE-NAME',h)
# Site graph and names.
d=base();d['program']['entry']='z';one('entry-missing','Q10',d,'D-ENTRY')
d=base();df(d)['parameters']=[];sites(d)['x']=['literal','n'];h=base();sites(h)['x']=['literal','n'];one('entry-nullary','Q10',d,'D-ENTRY',h)
d=base();defs(d)['.']={'parameters':['p'],'sites':{'x':['literal','n']},'root':'x'};h=base();defs(h)['f']=defs(d)['.'];one('definition-dot','Q11',d,'D-DEFINITION-NAME',h)
d=base();defs(d)['']={'parameters':['p'],'sites':{'x':['literal','n']},'root':'x'};h=base();defs(h)['f']=defs(d)[''];one('definition-empty','Q11',d,'D-DEFINITION-NAME',h)
d=base();df(d)['rules']=[];one('both-root-rules','Q10',d,'D-ROOT-OR-RULES')
d=base();del df(d)['root'];one('neither-root-rules','Q10',d,'D-ROOT-OR-RULES')
for p in ['','a.b','entry']:
 d=base();df(d)['parameters']=[p];sites(d)['x']=['literal','n'];h=base();sites(h)['x']=['literal','n'];one('param-'+(p or 'empty'),'Q11',d,'D-PARAMETER-NAME',h)
d=helper([],('p','p'),False);h=helper([],('p','q'),False);one('duplicate-params-unused','Q11',d,'D-PARAMETER-DUPLICATE',h)
d=base();df(d)['parameters']=['x'];sites(d)['x']=['literal','n'];h=base();sites(h)['x']=['literal','n'];one('param-site-collision','Q11',d,'D-PARAMETER-SITE',h)
for p in ('entry','','a.b'):
 d=base();sites(d)[p]=sites(d).pop('x');df(d)['root']=p;one('site-'+(p or 'empty'),'Q11',d,'D-SITE-NAME')
d=base();df(d)['root']='z';one('bad-root','Q10',d,'D-CHILD')
d=eset(base(),'x',{'x':['length','z']});h=eset(base(),'x',{'x':['length','y'],'y':['local','d.p']});one('bad-child-reference','Q12',d,'D-CHILD',h)
d=eset(base(),'x',{'x':['length','x']});one('site-cycle','Q12',d,'D-TREE')
d=eset(base(),'x',{'x':['tuple',['y','y']],'y':['local','d.p']});h=copy.deepcopy(d);sites(h)['x'][1]=['y','z'];sites(h)['z']=['local','d.p'];one('shared-tuple-site','Q12',d,'D-TREE',h)
d=base();sites(d)['y']=['literal','n'];one('disconnected-site','Q12',d,'D-DISCONNECTED')
d=base();sites(d)['x']=['local','d.q'];one('unresolved-local','Q13',d,'D-LOCAL')
d=eset(base(),'x',{'x':['let','i','b'],'i':['local','d.x'],'b':['local','d.x']});h=copy.deepcopy(d);sites(h)['i']=['local','d.p'];one('let-own-initializer','Q13',d,'D-LOCAL',h)
d=base();sites(d)['x']=['literal','z'];h=base();sites(h)['x']=['literal','n'];one('missing-literal','Q13',d,'D-LITERAL',h)
d=eset(base(),'x',{'x':['call','z',['y']],'y':['local','d.p']});h=helper([],rules=False);eset(h,'x',{'x':['call','f',['y']],'y':['local','d.p']});one('unknown-call-target','Q14',d,'D-CALL-TARGET',h)
d=helper([],rules=False);eset(d,'x',{'x':['call','f',[]]});h=copy.deepcopy(d);sites(h)['x'][2]=['y'];sites(h)['y']=['local','d.p'];one('nullary-call','Q14',d,'D-CALL-ARITY',h)
d=copy.deepcopy(h);sites(d)['x'][2]=['y','y'];one('nonmatching-arity','Q14',d,'D-CALL-ARITY',h)
for name,node,good in [('unknown-node',['z'],['tuple',[]]),('loop',['loop'],['tuple',[]]),('divmod',['prim','divmod',['y','y']],['prim','sub',['y','y']]),('old-add',['add','y','y'],['prim','add',['y','y']]),('wrong-node-arity',['local'],['local','d.p'])]:
 d=base();sites(d)['x']=node;h=base();sites(h)['x']=good
 if name in ('divmod','old-add'):sites(d)['y']=['local','d.p'];sites(h)['y']=['local','d.p']
 one(name,'Q15',d,'D-SHAPE' if name=='wrong-node-arity' else 'D-OPERATION',h)
d=helper([['con','option',0,[['var','u'],['var','v']]]]);one('too-many-pattern-children','Q16',d,'D-PATTERN',helper([],rules=False),why='Ruled syntax must also be eliminated for an admitted a3a neighbor.')
d=helper([['var','a.b']]);one('pattern-name-dot','Q16',d,'D-PATTERN',helper([],rules=False))
d=analysis('option');sites(d)['s']=['local','d.x.b0'];one('analysis-subject-binder','Q13',d,'D-LOCAL',base())
d=helper([['var','q']]);defs(d)['f']['sites']['x']=['local','f.q'];one('ruled-parameter-hidden','Q13',d,'D-LOCAL',helper([],rules=False))
# Schedule grammar and observer isolation.
def sched(t=('d','entry',1),after='commit',cause='test'):
 return {'selection':list(t),'after':after,'cause':cause}
for name,schedobj,code in [('schedule-unknown',sched(('d','z',1)),'D-SCHEDULE-TARGET'),('schedule-visit-zero',sched(('d','entry',0)),'D-SCHEDULE-TARGET'),('schedule-phase',sched(after='quote'),'D-SCHEDULE'),('schedule-cause',sched(cause=3),'D-SCHEDULE')]:
 d=base();d['context']['schedule']=schedobj;h=base();h['context']['schedule']=sched();one(name,'Q17',d,code,h)
d=eset(base(),'x',{'x':['let','i','b'],'i':['local','d.p'],'b':['local','d.x']});h=copy.deepcopy(d);h['context']['schedule']=sched(('d','b',1));d['context']['schedule']=sched(('d','x',1));one('schedule-structural','Q17',d,'D-SCHEDULE-TARGET',h)
# All available independently isolated ground causes (plus path variants).
for keys in [('W',),('C',),('W','C')]:
 d=base()
 for k in keys:del d['grant'][k]
 pre('missing-grant-'+''.join(keys),'Q20',d,'missing-required-grant',why='Absence of either or both counts once.')
d=base();d['selection'][2]=0;pre('visit-zero','Q21',d,'visit-zero',why='Linked only.')
d=base();d['selection'][1]='z';pre('unknown-occurrence','Q21',d,'unknown-occurrence')
d=base();d['selection'][0]='z';pre('unknown-definition','Q21',d,'unknown-occurrence')
d=eset(base(),'x',{'x':['let','i','b'],'i':['local','d.p'],'b':['local','d.x']});h=copy.deepcopy(d);d['selection']=['d','x',1];pre('structural-selection','Q21',d,'structural-selection',h)
d=helper([],rules=False);h=copy.deepcopy(d);d['selection']=['f','entry',1];pre('nonentry-entry-selection','Q21',d,'structural-selection',h)
d=base();d['offered']=['z'];pre('unadmitted-handle','Q22',d,'unadmitted-handle')
d=base();d['declarations']={'option':2};h=base();h['declarations']={'a':2};pre('builtin-redeclared','Q23',d,'built-in-choice-redeclared',h)
d=base();d['declarations']=[['a',1],['a',1]];h=base();h['declarations']=[['a',1],['b',1]];pre('duplicate-declaration','Q23',d,'duplicate-choice-declaration',h)
for r in ('offered','literal','builtin'):
 pre('root-descriptor-'+r,'Q24',rooted('option',1,0,r),'choice-descriptor-outside-program',rooted('option',2,0,r))
 pre('root-range-'+r,'Q24',rooted('option',2,2,r),'root-case-number-out-of-range',rooted('option',2,1,r))
pre('root-missing-choice','Q24',rooted('z',2,0),'choice-descriptor-outside-program',rooted('option',2,0))
pre('written-unknown-choice','Q25',makecase('z',0),'undeclared-choice',makecase('option',0))
pre('written-case-range','Q25',makecase('option',2),'case-number-out-of-range',makecase('option',1))
pre('analysis-row','Q26',analysis('option'),'missing-operation-row',base(),why='All written including nonreached; no a3a neighbor retaining analysis.')
pre('rule-row','Q26',helper([['var','q']]),'missing-operation-row',helper([],rules=False),why='All written definitions including unused.')
# Explicit coupling: impossible to be single ground on this profile.
multi('analysis-unknown-choice','Q26–Q27',analysis('z'),['missing-operation-row','undeclared-analysis-choice'],why='Unresolvable name rather than range.')
multi('analysis-duplicate','Q26–Q27',analysis('option',((0,'y'),(0,'w'))),['missing-operation-row','duplicate-branch-number'])
multi('analysis-range','Q26–Q27',analysis('option',((2,'y'),)),['missing-operation-row','branch-number-out-of-range'])
multi('analysis-coverage','Q26–Q27',analysis('option',((0,'y'),),None),['missing-operation-row','incomplete-case-coverage'])
d=helper([['var','q']]);defs(d)['f']['rules']=[];defs(d)['f']['sites']={};multi('empty-rule-list','Q26–Q28',d,['missing-operation-row','empty-rule-definition'])
multi('rule-head-arity','Q26–Q28',helper([]),['missing-operation-row','rule-head-arity'])
multi('rule-duplicate-var','Q26–Q28',helper([['var','x'],['var','x']],('p','q')),['missing-operation-row','duplicate-pattern-variable'])
multi('rule-undeclared-choice','Q26–Q28',helper([['con','z',0,[]]]),['missing-operation-row','undeclared-pattern-choice'])
multi('rule-alternative-range','Q26–Q28',helper([['con','option',2,[]]]),['missing-operation-row','pattern-alternative-out-of-range'])
# Twenty separately named two-fault combinations; validate document stage precedence.
def both(i,g1,g2,d,notes=''):
 multi('double-%02d'%i,'Q19–Q28',d,[g1,g2],why=notes)
d=base();d['grant'].pop('W');d['selection'][2]=0;both(1,'missing-required-grant','visit-zero',d)
d=base();d['selection']=['d','z',0];both(2,'unknown-occurrence','visit-zero',d)
d=base();d['offered']=['z'];d['grant'].clear();both(3,'unadmitted-handle','missing-required-grant',d)
d=base();d['offered']=['z'];d['selection'][1]='z';both(4,'unadmitted-handle','unknown-occurrence',d)
d=base();d['declarations']=[['option',2],['option',2]];multi('double-05','Q23',d,['built-in-choice-redeclared','built-in-choice-redeclared','duplicate-choice-declaration'],why='Actually three, not two: independent predicates overlap.')
d=base();d['declarations']={'option':2,'order':3};both(6,'built-in-choice-redeclared','built-in-choice-redeclared',d)
d=base();d['declarations']=[['a',1],['a',1],['a',1]];both(7,'duplicate-choice-declaration','duplicate-choice-declaration',d)
d=rooted('option',1,1);both(8,'choice-descriptor-outside-program','root-case-number-out-of-range',d)
d=rooted('option',2,2);d['builtin_pool']=['c'];both(9,'root-case-number-out-of-range','root-case-number-out-of-range',d)
d=rooted('option',1,0);d['pool']['t']=['tuple',['c','c']];d['admissions']['h']='t';both(10,'choice-descriptor-outside-program','choice-descriptor-outside-program',d)
d=makecase('z',0);d['grant'].pop('W');both(11,'undeclared-choice','missing-required-grant',d)
d=makecase('option',2);d['selection'][2]=0;both(12,'case-number-out-of-range','visit-zero',d)
d=helper([['var','q']]);d['grant'].pop('C');both(13,'missing-operation-row','missing-required-grant',d)
d=analysis('option');d['selection'][2]=0;both(14,'missing-operation-row','visit-zero',d)
d=analysis('z',((0,'y'),(0,'w')));multi('double-15','Q26–Q27',d,['missing-operation-row','undeclared-analysis-choice','duplicate-branch-number'],why='Actually three: unresolved choice does not suppress repeated branch.')
d=analysis('option',((2,'y'),),None);multi('double-16','Q26–Q27',d,['missing-operation-row','branch-number-out-of-range','incomplete-case-coverage'],why='Actually three independent grounds.')
d=makecase('a',1);d['declarations']=[['a',0],['a',0]];d['selection'][2]=0;both(17,'duplicate-choice-declaration','visit-zero',d,notes='No count-dependent constructor-range ground under ambiguous name.')
d=base();d['grant'].pop('W');sites(d)['x']=['local','d.q'];one('double-18','Q19',d,'D-LOCAL',why='Document error precedes one potential independent grant ground.')
d=base();d['selection'][2]=0;d['context']['schedule']=sched(('d','z',1));one('double-19','Q19',d,'D-SCHEDULE-TARGET',why='Document error precedes potential selection ground.')
d=rooted('option',2,2);d['admissions']['m']='z';one('double-20','Q19',d,'D-ADMISSION-REFERENCE',why='Malformed dangling map precedes root range.')
# Add three genuine two-ground replacements for overlap surprises.
d=base();d['declarations']={'truth':2};d['offered']=['z'];both(21,'built-in-choice-redeclared','unadmitted-handle',d)
d=helper([['var','q']]);d['selection'][1]='z';both(22,'missing-operation-row','unknown-occurrence',d)
d=makecase('option',2);d['offered']=['z'];both(23,'case-number-out-of-range','unadmitted-handle',d)
# Nonrefusal controls: pair identical to self for independent check, note outcome.
def control(n,src,d,why,observer='linked-exact'):
 add(n,src,d,('admitted',[]),d,why,observer)
d=base();d['selection']=['z','z',0];control('ordinary-ignored-selection','Q21',d,'Ordinary ignores identity and zero after syntax.','ordinary')
d=base();d['grant']={'W':0,'C':0};control('present-zero-grant','Q20',d,'Entry may cut, not pre-entry refusal.')
d=base();d['selection']=['d','x',999];control('never-reached-visit','Q21',d,'A valid site need never be reached.')
d=rooted('unresolved',0,0,'offroot');control('offroot-bad-choice-and-range','Q24',d,'Catalogue valid off root; no independent choice ground.')
d=base();d['declarations']={'':0};control('empty-choice-name-zero-count','Q09',d,'Empty names permitted except written identifiers.')
d=eset(base(),'x',{'x':['prim','add',['y','y']],'y':['local','d.p']});control('repeat-primitive-position','Q12',d,'Explicit sharing exception.')
d=base();d['context']['schedule']=sched(('d','x',100));control('unreached-schedule','Q17',d,'Known priced target, positive visit, no requirement to reach.')
d=base();d['pool']['z']=0;d['pool']['t']=['tuple',['z','z']];control('alias-catalogue-fields','Q08',d,'Acyclic content distinct even with repeated slots.')
d=base();d['context']['descriptors']['hash']='';control('label-not-digest','Q18',d,'Binding labels not proof of actual digest; paper reader accepts strings only.')
d=base();d['batch']='é';d['start']='é';control('unicode-normalization-distinct','Q01',d,'Preserve valid original spellings.')
d=eset(base(),'x',{'x':['tuple',[]]});control('empty-tuple-construction','Q12',d,'No call arity restriction on tuple.')
d=base();d['declarations']={'a':2};h=copy.deepcopy(d);d['declarations']=[['a',2]];control('ordered-declarations','Q09',d,'Both forms permitted.')
# Freeze complete expected bytes and labels in compact outer JSONL; bad UTF-8 inside hex.
assert len(cases)<=512
files=[]
for i in range(0,len(cases),80):
 f=P/("DOCUMENTS-%02d.jsonl"%(i//80+1))
 f.write_text("".join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in cases[i:i+80]))
 files.append(f)
(P/'EXPECTATIONS.sha256').write_text("".join(hashlib.sha256(f.read_bytes()).hexdigest()+"  "+f.name+"\n" for f in files))
print(len(cases),"frozen document/neighbor pairs")
