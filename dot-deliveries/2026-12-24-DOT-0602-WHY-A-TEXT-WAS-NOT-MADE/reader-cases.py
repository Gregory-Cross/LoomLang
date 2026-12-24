import json,copy,pathlib
def base():
 return {'batch':'review602','start':'case','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'x':1,'z':0},'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'grant':{'W':100,'C':100},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'sites':{'r':['local','d.p']},'root':'r'}}},'selection':['d','r',1]}
def cases():
 def case(name):d=base();d['start']=name;return d
 d=case('missing-both-grant');d['grant']={};yield d
 d=case('two-option-declarations');d['declarations']=[['option',2],['option',2]];yield d
 d=case('root-two-faults');d['pool']['bad']=['case','unlisted',1,1,'x'];d['admissions']['h']='bad';yield d
 d=case('repeated-root-path');d['pool']['bad']=['case','unlisted',1,0,'x'];d['pool']['t']=['tuple',['bad','bad']];d['admissions']['h']='t';yield d
 d=case('zero-count-covered');d['declarations']=[['z',0]];d['program']['definitions']['d']['sites']={'r':['case_of','a','z',[],None],'a':['literal','x']};yield d
 d=case('duplicate-and-range');d['declarations']=[['z',1]];d['program']['definitions']['d']['sites']={'r':['case_of','a','z',[[1,'b'],[1,'c']],None],'a':['literal','x'],'b':['literal','x'],'c':['literal','z']};yield d
 d=case('linked-two');d['selection']=['d','missing',0];yield d
 d=case('document-priority');d['grant']={};d['program']['definitions']['d']['sites']['r']=['local','d.absent'];yield d
 d=case('screen-after-ground');d['grant']={};d['program']['definitions']['d']['sites']={'r':['prim','add',['a','b']],'a':['literal','x'],'b':['case_of','s','option',[], 't'],'s':['literal','x'],'t':['literal','z']};yield d
 d=case('unused-rule');d['program']['definitions']['f']={'parameters':['a','b'],'sites':{'r':['local','f.r0.x']},'rules':[{'patterns':[['var','x'],['var','x']],'body':'r'}]};yield d
if __name__=='__main__':
 p=pathlib.Path(__file__).resolve().parent/'reader-cases';p.mkdir(exist_ok=True)
 for d in cases():(p/(d['start']+'.json')).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
