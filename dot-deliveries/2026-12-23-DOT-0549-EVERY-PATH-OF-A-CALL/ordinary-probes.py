import pathlib,ast,re,json,hashlib
from graphlib import CycleError,TopologicalSorter
q=pathlib.Path(__file__).resolve().parents[1];names={'GENERATED','OURS','STEPS','RETURNS','CLEARS','ANSWER','Body','number','fixed_stack','silent_end','checked_sites','checked_driver'}
class Refusal(Exception):pass
def require(ok,msg,**k):
 if not ok:raise Refusal(msg)
def agree(a,b,msg,**k):require(a==b,msg)
base='''movl $7, %r8d
call a1_step
testb %al, %al
je cleanup
movl $7, %r8d
call definition_2
testb %al, %al
je cleanup
movl $1, %eax
ret
cleanup:
movq %rsi, %r8
call a1_release
testb %al, %al
jne cleanup
movl $0, %eax
ret'''
rows={'healthy':base,'inverted':base.replace('testb %al, %al\nje cleanup','xorl $1, %eax\ntestb %al, %al\njne cleanup',1),'fill':base.replace('je cleanup\nmovl $7, %r8d','je cleanup\ncall fill\nmovl $7, %r8d',1),'false-edge-call':base.replace('je cleanup','jne cleanup',1),'false-edge-call-only':base.replace('je cleanup\nmovl $7, %r8d','je wrongly\ndispatch:\nmovl $7, %r8d',1)+'\nwrongly:\njmp dispatch','premature-success':base.replace('je cleanup\nmovl $7, %r8d','je cleanup\ntestb %cl, %cl\nje premature\nmovl $7, %r8d',1)+'\npremature:\nmovl $1, %eax\nret'}
res={}
for p in (q/'original.py',q/'fixed-cross.py',q/'fixed.py'):
 s=p.read_text();tree=ast.parse(s);chosen=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in names or isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in names];ns=dict(re=re,CycleError=CycleError,TopologicalSorter=TopologicalSorter,require=require,agree=agree);exec(compile(ast.Module(body=chosen,type_ignores=[]),p.name,'exec'),ns);r={}
 for k,text in rows.items():
  try:ns['checked_sites']('definition_1',ns['Body'](text.splitlines(),{}),dict(jumps=[],hands=[],parameters=1,match=None,calls=[[7,'definition_2']],releases=[]));r[k]='ACCEPT'
  except Refusal as e:r[k]='REFUSE '+str(e)
 res[p.name]=r
print(json.dumps(res,indent=2))
