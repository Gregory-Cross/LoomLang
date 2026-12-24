"""Four page-derived cases to separate analysis else meanings (after frozen blind panel, before testing controls)."""
import json,sys,hashlib
from pathlib import Path
def mk(ix):
 pool={'n':2,'e':['tuple',[]],'other':['case','option',2,1,'e'],'tag0':['case','truth',2,0,'e'],'tag1':['case','truth',2,1,'e'],'a':3,'b':4}
 key=['n','other','tag0','tag1'][ix];d={'batch':'dot614','start':f'analysis{ix}','context':{'admission':'A','admission_map':'M','build':'B','program':'P','descriptors':{'profile':'a4-pair','canonical':'K0','hash':'H0'},'export':'b','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':key},'offered':['h'],'builtin_pool':[],'grant':{'W':100,'C':100},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'test','sites':{'test':['case_of','read','truth',[[1,'one']],'else'],'read':['local','d.p'],'one':['literal','a'],'else':['literal','b']}}}},'selection':['d','read',1]}
 return d
p=Path(sys.argv[1]);p.mkdir()
for i in range(4):
 d=mk(i);b=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()+b'\n';(p/(d['start']+'.json')).write_bytes(b);print(d['start'],hashlib.sha256(b).hexdigest())
