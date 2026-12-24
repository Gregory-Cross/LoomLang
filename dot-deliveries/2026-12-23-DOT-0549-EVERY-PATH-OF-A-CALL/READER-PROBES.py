import ast, pathlib, re, hashlib
from graphlib import CycleError,TopologicalSorter
p=pathlib.Path(__file__).resolve().parent/'reader-stage/compiler/m2/machine/check_image.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='bec0217433111f16574c69a29e669d49716c1a0e43b8d1f0ca2f8ce7323d263f'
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
cases=[
 ('D0 healthy','group_1',driver,dplan),
 ('D+ inverted return','group_1',driver.replace('testb %al, %al\njne Lloop','xorl $1, %eax\ntestb %al, %al\nje Lloop'),dplan),
 ('D+ harmless forward diamond','group_1',driver.replace('Lloop:\ncmpq','Lloop:\ntestb %cl, %cl\nje Ljoin\nnop\nLjoin:\ncmpq'),dplan),
 ('D1 skip carry','group_1',driver.replace('call a1_carry','testb %al, %al\nje Lloop\ncall a1_carry'),dplan),
 ('D2 lost true','group_1',driver.replace('call a1_lost\nret','call a1_lost\nmovl $1, %eax\nret'),dplan),
 ('D3 refusal spin','group_1',driver.replace('movl $0, %eax\nret','testb %cl, %cl\nLspin:\njne Lspin\nmovl $0, %eax\nret'),dplan),
 ('D4 wrong site','group_1',driver.replace('movl $7, %r8d','movl $8, %r8d'),dplan),
 ('M0 healthy','definition_1',member,mplan),
 ('M+ equivalent branch','definition_1',member.replace('je Lcleanup\nmovl $1, %r8d','jne Lgood\njmp Lcleanup\nLgood:\nmovl $1, %r8d',1),mplan),
 ('M1 tail refusal transfers','definition_1',member.replace('je Lcleanup','jne Lcleanup',1),mplan),
 ('M2 paid bypass true return','definition_1',member.replace('je Lcleanup\nmovl $1, %r8d','je Lcleanup\ntestb %cl, %cl\nje Lskip\nmovl $1, %r8d',1).replace('Lcleanup:\n','Lskip:\nmovl $1, %eax\nret\nLcleanup:\n',1),mplan),
 ('M3 release refusal transfer','definition_1',member.replace('call a1_release\ntestb %al, %al\nje Lcleanup','call a1_release\ntestb %al, %al\njne Lcleanup',1),mplan),
 ('M4 reverse release','definition_1',member.replace('movl $1, %r8d','movl $99, %r8d').replace('movl $0, %r8d','movl $1, %r8d').replace('movl $99, %r8d','movl $0, %r8d'),mplan),
 ('M5 hand yes spin','definition_1',member.replace('je Lcleanup\nmovl $1, %eax\nret','je Lcleanup\ntestb %cl, %cl\nLspin:\njne Lspin\nmovl $1, %eax\nret',1),mplan),
]
for label,name,text,plan in cases:
 try:
  checked_sites(name,Body(text.splitlines(),{'symbol':name}),plan); result='ACCEPT'
 except Refusal as e:result='REFUSE '+str(e)
 print(label,hashlib.sha256(text.encode()).hexdigest(),result)
