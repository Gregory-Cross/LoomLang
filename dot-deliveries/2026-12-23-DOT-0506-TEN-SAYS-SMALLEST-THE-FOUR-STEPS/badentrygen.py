"""Generate actual typed-mode-zero entry rejection proof for bad bounds or empty row list."""
from pathlib import Path
exec(Path(__file__).with_name('entrygen.py').read_text().split("print('import LoomE3.Programs.Loop")[0])
print('import Entry\nopen LoomE3 Shelf10 Proof506 Entry506\nset_option maxRecDepth 100000\nset_option maxHeartbeats 16000000\nnamespace BadEntry506')
print('theorem badEntry (d x y a0 : Nat) (rs : List Value) (bad : a0=0 ∨ d≤a0*a0 ∨ (a0+1)*(a0+1)≤d ∨ rs.length=0) : ∃ price, Computes shelf [.tuple [.nat d,.nat x,.nat y,.nat 0,.nat a0,.tuple rs]] (root mainDef) (.case truth 0 .empty) price := by')
base=[1,1,1,1,1,1,1,0]
print('  by_cases ha0 : a0=0\n  ·')
branches=[([1],'    ',''),([2,1],'        ','  · by_cases hlo : d≤a0*a0\n    · by_cases heq : d=a0*a0\n      ·'),([2,2],'        ','      ·'),([2,0,1],'          ','    · by_cases hhi : (a0+1)*(a0+1)≤d\n      · by_cases heq : d=(a0+1)*(a0+1)\n        ·'),([2,0,2],'          ','        ·'),([2,0,0,1,1],'        ','      · have hempty : rs.length=0 := by omega')]
for tags,pad,head in branches:
 if head:print(head)
 g=PG('main',base+tags,pad=pad)
 v,p,h=g.expr(defs['main']['root'],['main.arg'],[('d','x','y','0','a0',('rawtuple','rs'))]); print('\n'.join(g.lines));print(f'{pad}exact ⟨_,{h}⟩')
print('#print axioms badEntry\nend BadEntry506')
