'''Exact source-level driver checker function; local synthetic instruction body, no PE image/receipt claim.'''
import pathlib,ast,re,json,hashlib
from graphlib import CycleError,TopologicalSorter
q=pathlib.Path(__file__).resolve().parents[1];p=q/'stage/compiler/m2/machine/check_image.py';s=p.read_text();nodes=ast.parse(s).body;names={'Body','number','fixed_stack','silent_end','checked_driver'};chosen=[x for x in nodes if isinstance(x,(ast.ClassDef,ast.FunctionDef)) and x.name in names];assert len(chosen)==len(names)
def require(ok,msg,**kw):
 if not ok:raise ValueError(msg)
def agree(a,b,msg,**kw):require(a==b,msg,**kw)
ns=dict(re=re,CycleError=CycleError,TopologicalSorter=TopologicalSorter,require=require,agree=agree,RETURNS={'ret','ud2'},GENERATED=re.compile(r'root|definition_\d+|group_\d+'),ANSWER=re.compile(r'%(?:[re]ax|al|ax)$'),CLEARS='memset');exec(compile(ast.Module(body=chosen,type_ignores=[]),p.name,'exec'),ns)
body=['call a1_carry','dispatch:','movl $7, %r8d','cmpq $7, %r9','jne lost','call definition_1','testb %al, %al','je no','cmpq $0, %r9','jne lost','movl $1, %eax','ret','no:','movl $0, %eax','ret','lost:','call a1_lost','ret']
variants={'healthy':body,'bypass-carry':['testq %r10, %r10','je dispatch']+body,'missing-carry':body[1:],'wrong-target':[x.replace('definition_1','definition_2') for x in body]}
result={}
for name,lines in variants.items():
 try:ns['checked_driver']('group_1',ns['Body'](lines,{}),{'calls':[[7,'definition_1']]});result[name]='ACCEPT'
 except ValueError as e:result[name]='REFUSE: '+str(e)
print(json.dumps({'results':result,'source_sha256':hashlib.sha256(s.encode()).hexdigest(),'functions':{x.name:hashlib.sha256(ast.get_source_segment(s,x).encode()).hexdigest() for x in chosen}},indent=2))
