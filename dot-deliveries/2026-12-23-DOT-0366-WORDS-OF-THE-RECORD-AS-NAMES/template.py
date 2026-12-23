"""One template; role replacement deliberately local to syntax."""
import json
NEUTRAL={'entry_definition':'ZZTopSafe','definition':'ZZDefSafe','parameter':'ZZParamSafe','choice':'ZZChoiceSafe','site':'ZZSiteSafe','variable':'ZZVarSafe'}
def doc(role=None,name=None,builtin=False,kind='success'):
 n=NEUTRAL.copy()
 if role is not None:n[role]=name
 d,p,c,s,v=(n[k] for k in ('definition','parameter','choice','site','variable')); top=n['entry_definition']
 decl=[] if builtin else [[c,2]]
 nodes={'ZZInit':['local',top+'.'+p],s:['let','ZZInit','ZZCall'],'ZZCall':['call',d,['ZZArg']],
        'ZZArg':['case',c,0,'ZZPayload'],'ZZPayload':['local',top+'.'+s]}
 rule={'patterns':[['con',c,1 if kind=='unmatched' else 0,[['var',v]]]],'body':'ZZReturn'}
 defs={top:{'parameters':[p],'root':s,'sites':nodes},
       d:{'parameters':['ZZOtherParam'],'rules':[rule],'sites':{'ZZReturn':['case',c,1,'ZZReadVar'],'ZZReadVar':['local',d+'.r0.'+v]}}}
 return {'batch':'DOT0366','start':'name-pair','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'e':['tuple',[]],'none':['case','option',2,0,'e'],'v':7},'admissions':{'h':'v'},'offered':['h'],'builtin_pool':['e','none'],'grant':{'W':100,'C':100},'declarations':decl,'program':{'entry':top,'definitions':defs},'selection':[top,'ZZCall',1]}
def encode(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
