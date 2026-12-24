"""Isolated driver source check only. Synthetic decoded images, not whole image gate."""
import ast, hashlib, pathlib, re
from graphlib import TopologicalSorter,CycleError
p=pathlib.Path(__file__).resolve().parent/'reader-stage/compiler/m2/machine/check_image.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='bec0217433111f16574c69a29e669d49716c1a0e43b8d1f0ca2f8ce7323d263f'
class Refusal(Exception): pass
def require(ok,check,**kw):
 if not ok: raise Refusal(check)
def agree(actual,expected,check,**kw): require(actual==expected,check)
names={'GENERATED','RETURNS','ANSWER','Body','number','fixed_stack','silent_end','checked_driver'}
tree=ast.parse(p.read_text())
nodes=[n for n in tree.body if (isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names) or (isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in names)]
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),globals())
base='''movq $2, 32(%rsp)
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
cases={
 'healthy':base,
 'skip-first-carry':base.replace('call a1_carry','testb %al, %al\nje Lloop\ncall a1_carry'),
 'wrong-carry-room':base.replace('movq $2, 32(%rsp)','movq $1, 32(%rsp)'),
 'foreign-origin-variable':base.replace('16(%rbx)','24(%rbx)'),
 'lost-overrides-helper-refusal':base.replace('call a1_lost\nret','call a1_lost\nmovl $1, %eax\nret'),
 'refusal-may-spin':base.replace('movl $0, %eax\nret','testb %cl, %cl\nLspin:\njne Lspin\nmovl $0, %eax\nret'),
 'known-bad-site-control':base.replace('movl $7, %r8d','movl $8, %r8d')
}
for name,text in cases.items():
 try:
  checked_driver('group_1',Body(text.splitlines(),{'symbol':'group_1'}),{'calls':[[7,'definition_1']]})
  verdict='ACCEPT'
 except Refusal as e: verdict='REFUSE '+str(e)
 print(name,hashlib.sha256(text.encode()).hexdigest(),verdict)
