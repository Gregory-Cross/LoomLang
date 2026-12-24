'''Source-known path checker on symbolic decoded instructions, not a full PE gate.'''
import pathlib,ast,re,json,hashlib
from graphlib import TopologicalSorter,CycleError
q=pathlib.Path(__file__).resolve().parents[1];src=q/'stage/compiler/m2/machine/check_image.py';s=src.read_text();tree=ast.parse(s);names={'GENERATED','OURS','STEPS','RETURNS','CLEARS','ANSWER','Body','number','fixed_stack','silent_end','checked_sites','checked_driver'}
def require(ok,msg,**k):
 if not ok:raise ValueError(msg)
def agree(a,b,msg,**k):require(a==b,msg)
ns=dict(re=re,TopologicalSorter=TopologicalSorter,CycleError=CycleError,require=require,agree=agree);chosen=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names or isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in names];exec(compile(ast.Module(body=chosen,type_ignores=[]),src.name,'exec'),ns)
body=['movl $7, %r8d','call a1_tail','testb %al, %al','je stop','movl $0, %r8d','call a1_release','testb %al, %al','je stop','transfer:','movl $7, %r8d','call a1_hand','testb %al, %al','je stop','movl $1, %eax','ret','stop:','movl $7, %ebx','jmp loop-test','loop:','movq %rbx, %r8','call a1_release','loop-test:','testq %rax, %rax','jne loop','call a1_abandon','movl $0, %eax','ret']
variants={'healthy':body,'skip-release-then-move':body[:4]+['testq %r10, %r10','je transfer']+body[4:],'skip-release-and-transfer':body[:4]+['testq %r10, %r10','je premature-return']+body[4:]+['premature-return:','movl $1, %eax','ret']}
results={}
for name,lines in variants.items():
 try:ns['checked_sites']('definition_1',ns['Body'](lines,{}),dict(jumps=[],hands=[7],parameters=1,match=None,calls=[],releases=[[7,[0]]]));results[name]='ACCEPT'
 except ValueError as e:results[name]='REFUSE '+str(e)
print(json.dumps(results,indent=2))
