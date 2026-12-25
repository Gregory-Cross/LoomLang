from pathlib import Path
import sys
src=Path(sys.argv[1]); dst=Path(sys.argv[2])
def read(s): return (src/s).read_text()
def body(s): return '\n'.join(x for x in read(s).splitlines() if not x.startswith('import '))+'\n'
def take(s,a,b): return '\n'.join(read(s).splitlines()[a-1:b])+'\n'
def put(name,data,orig,tail):
 (dst/name).write_text('import Init\n/- Source: pinned LoomLang 453d10caa73a59fa16b893730e28b30c877635e7; see extraction map.\n'+orig+'\nStandalone mathematical port; original mathematical definitions/proofs retained. -/\n'+data+tail)
base='E4-shelf/Shelf4/'
put('BinaryRows.lean',body(base+'Rows/Math.lean'),'Rows/Math.lean',"""
example : RowsMath.Inconsistent 1 [1,3] := RowsMath.contradiction_sound 1 [1,3] 3 (by decide)
#print axioms RowsMath.contradiction_sound
""")
put('BitClique.lean',body(base+'Graph/Math.lean'),'Graph/Math.lean',"""
example : ¬ ∃ xs, RamseyMath.Spoil 3 [2,5,2] 0 3 xs :=
  (RamseyMath.no_spoiler [2,5,2] 3 0 3).1 (by decide)
example : RamseyMath.search [2,5,2] 3 2 0 7 0 0 = 4 := by decide
#print axioms RamseyMath.no_spoiler
#print axioms RamseyMath.found_spoiler
""")
s=body(base+'Network/Columns.lean')+body(base+'Network/Zeros.lean')
s=s.replace('LoomE4.Network','PackedSort')
put('PackedSort.lean',s,'Network/Columns.lean and Network/Zeros.lean',"""
namespace PackedSort
example : badAll 4 (runPacked [(0,1)] [10,12]) = 0 := by decide
example : badAll 4 (runPacked [] [10,12]) = 2 := by decide
end PackedSort
#print axioms PackedSort.badAll_zero_iff_sorts
#print axioms PackedSort.badAll_setbit_witness
#print axioms PackedSort.makeColumn_correct
""")
s=body(base+'Count/Mask.lean')+body(base+'Count/Fields.lean')
s=s.replace('LoomE4.Count','PackedCount')
put('PopCount.lean',s,'Count/Mask.lean and Count/Fields.lean',"""
example : PackedCount.fold 37 1 6 = 3 := by decide
#print axioms PackedCount.fold_correct
#print axioms PackedCount.repeated_bits
""")
w='E3/LoomE3/Width.lean'; v='E4/LoomE4/Width.lean'; r='E4/LoomE4/DivisionRange.lean'
s='namespace DivisionWidths\ndef bits (n : Nat) : Nat := if n = 0 then 1 else Nat.log2 n + 1\n'+take(w,8,48)+take(w,127,146)+take(v,376,395)+"""
theorem div_of {q r y : Nat} (h : r < y) : (y * q + r) / y = q ∧ (y * q + r) % y = r := by
  have hp : 0 < y := by omega
  exact ⟨by rw [Nat.mul_add_div hp, Nat.div_eq_of_lt h, Nat.add_zero], by rw [Nat.mul_add_mod, Nat.mod_eq_of_lt h]⟩
"""+take(r,15,108)+'\nend DivisionWidths\n'
put('DivisionWidths.lean',s,'E3/LoomE3/Value.lean bits; E3/LoomE3/Width.lean 8-48,127-146; E4/LoomE4/Width.lean 376-395; E4/LoomE4/DivisionRange.lean 15-108, direct core proof of division helper.',"""
example : ¬ ∃ x y, DivisionWidths.bits x = 3 ∧ DivisionWidths.bits y = 2 ∧
    3 + DivisionWidths.bits (x / y) + DivisionWidths.bits (x % y) = 7 := by
  intro h
  have h' := (DivisionWidths.div_exact (a:=3) (b:=2) (by decide) (by decide) 7).1 h
  exact h'.2.2 ⟨rfl,rfl,rfl⟩
#print axioms DivisionWidths.div_exact
""")
