from pathlib import Path
import re
src=Path('CodeProgram.lean').read_text()
cases=[('check','s5',37,'Value.empty','shape'),('check','s58',37,'.tuple [.nat 1,encMat [[2]],.nat 1,.nat 0,.empty,.empty]','binary'),('check','s67',37,'.tuple [.nat 1,encMat [[1]],.nat 0,.nat 0,.empty,.empty]','positive'),('check','s87',37,'.tuple [.nat 1,encMat [[1]],.nat 2,.nat 0,.tuple [encVec [1],encVec [1]],.empty]','witness'),('plain','s38',19,'.tuple [.nat 3,encMat [[1,1,1],[1,0,0]],.nat 3,.nat 0,.tuple [encVec [1,0],encVec [1,1,1]],encMat [[0,0,0],[1,1,1],[1,0,0],[0,1,1]]]','lower')]
for f,(name,site,idx,x,reason) in enumerate(cases):
    line=next(s for s in src.splitlines() if s.startswith(f'def {name}Body : Expr := '))
    old=f'(.lit ⟨"{name}","{site}"⟩ (.case ⟨"truth",2⟩ 0 (.tuple [])))'
    new=f'(.lit ⟨"{name}","{site}"⟩ (.case ⟨"code",4⟩ 0 (.tuple [])))'
    assert line.count(old)==1
    body=line.replace(old,new).replace(f'def {name}Body','def mutantBody')
    result=f'''import CodeEntry
namespace LoomE3.ShelfCode.Fault{f}
open Invert CodeMath
set_option maxRecDepth 50000
set_option maxHeartbeats 10000000
{body}
def mutant : Program := {{ program with defs := program.defs.set {idx} ⟨"{name}", {1 if name=='check' else 5}, .plain mutantBody⟩ }}
def x : Value := {x}
def result (P:Program) := (runFor P none 30000 (start x ⟨1000000,1000000⟩)).map Outcome.result
theorem lawful : result program = some (.returned (tv false)) := rfl
theorem mutatedFalseYes : result mutant = some (.returned yes) := rfl
#print axioms mutatedFalseYes
end LoomE3.ShelfCode.Fault{f}
'''
    Path(f'CodeFault{f}.lean').write_text(result)
