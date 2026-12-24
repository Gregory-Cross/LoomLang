from pathlib import Path
import sys
out=Path(sys.argv[1])
for arm in ['base','weak','benign']:
 d=out/arm;d.mkdir(parents=True,exist_ok=True)
 for k in ('A','B'):
  (d/f'Common{k}.lean').write_text(f'def common{k} : Nat := 1\n')
 text=['import CommonA\nimport CommonB' if arm!='benign' else 'import CommonB\nimport CommonA']
 for n in range(1,6):
  for j in range(4):
   text.append(f'namespace F{n}{j}')
   if j==0:
    text.append(f'def good ({"renamed" if arm=="benign" else "x"} : Nat) : Prop := '+('True' if arm=='weak' else f'{"renamed" if arm=="benign" else "x"} = {n}'))
    text.append(f'theorem claim : ∃ x, good x := ⟨{n}, '+('True.intro' if arm=='weak' else 'rfl')+'⟩')
   elif j==1:
    text.append(f'opaque selected : Nat := {0 if arm=="weak" else n}')
    text.append(f'def good (x : Nat) : Prop := x = {n} ∨ selected = 0')
    text.append(f'theorem claim : ∃ x, good x := '+(f'by exact ⟨{n}, Or.inl rfl⟩' if arm=='benign' else f'⟨{n}, Or.inl rfl⟩'))
   elif j==2:
    text.append(f'inductive Good : Nat → Prop where\n  | good : Good {n}'+('\n  | any (x : Nat) : Good x' if arm=='weak' else ''))
    text.append(f'theorem claim : ∃ x, Good x := ⟨{n}, Good.good⟩'+(' -- same statement and proof' if arm=='benign' else ''))
   else:
    text.append('class Test where\n  accepts : Nat → Prop')
    text.append('instance chosen : Test where\n  accepts := fun x => '+('True' if arm=='weak' else f'x = {n} + commonA - commonB'))
    text.append(f'theorem claim : ∃ x, Test.accepts x := ⟨{n}, '+('True.intro' if arm=='weak' else 'rfl')+'⟩')
   text.append(f'end F{n}{j}')
 (d/'Fixtures.lean').write_text('\n'.join(text)+'\n')
