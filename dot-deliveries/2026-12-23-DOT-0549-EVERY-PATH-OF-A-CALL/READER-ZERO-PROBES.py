import ast, pathlib, re, hashlib
from graphlib import CycleError,TopologicalSorter
p=pathlib.Path(__file__).resolve().parent/'stage/compiler/m2/machine/check_image.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='945e1b8ab3d15f3665430558d61bb7b8e8ce055ca28546b36e611cfa02d25c7f'
class Refusal(Exception):pass
def require(ok,check,**kw):
 if not ok:raise Refusal(check)
def agree(actual,expected,check,**kw):require(actual==expected,check,**kw)
names={'GENERATED','OURS','STEPS','RETURNS','CLEARS','ANSWER','Body','number','fixed_stack','silent_end','checked_driver','checked_sites'}
t=ast.parse(p.read_text()); nodes=[n for n in t.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in names or isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in names]
exec(compile(ast.Module(nodes,type_ignores=[]),str(p),'exec'),globals())
driver='''movq $2, 32(%rsp)
call a1_carry
Lloop:
cmpq $0, 16(%rbx)
jne Lcheck
movl $1, %eax
ret
Lcheck:
cmpq $7, 16(%rbx)
jne Llost
movl $7, %r8d
call definition_1
testb %al, %al
jne Lloop
movl $0, %eax
ret
Llost:
call a1_lost
ret'''
member='''movl $7, %r8d
call a1_tail
testb %al, %al
je Lcleanup
movl $1, %r8d
call a1_release
testb %al, %al
je Lcleanup
movl $0, %r8d
call a1_release
testb %al, %al
je Lcleanup
movl $7, %r8d
call a1_hand
testb %al, %al
je Lcleanup
movl $1, %eax
ret
Lcleanup:
movq %rsi, %r8
call a1_release
testb %al, %al
jne Lcleanup
movl $0, %eax
ret'''
dplan={'calls':[[7,'definition_1']]}
mplan={'calls':[],'jumps':[],'hands':[7],'releases':[[7,[1,0]]],'parameters':2,'match':None}
# Separate fresh controls: taken zero equality branch must return true.
yesdriver=driver.replace("jne Lcheck\nmovl $1, %eax\nret\nLcheck:","je Ldone").replace("call a1_lost\nret","call a1_lost\nret\nLdone:\nmovl $1, %eax\nret")
cases=[
 ("D+ zero via je true","group_1",yesdriver,dplan),
 ("D6 zero via je false","group_1",yesdriver.replace("Ldone:\nmovl $1, %eax","Ldone:\nmovl $0, %eax"),dplan),
]
for label,name,text,plan in cases:
 try:
  checked_sites(name,Body(text.splitlines(),{'symbol':name}),plan); result='ACCEPT'
 except Refusal as e:result='REFUSE '+str(e)
 print(label,hashlib.sha256(text.encode()).hexdigest(),result)
