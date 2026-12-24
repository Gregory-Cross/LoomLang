import ReaderSize
import PrimeInternal
namespace LoomE4.Cost581
open Numeric
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
-- Each example isolates exactly one erroneous change to counting/composition.
-- (1) Ignoring tuple arity misses the width of 16.
theorem fault_arity : D (.tuple (List.replicate 16 (.nat 0)))=5 ∧ 5≠3 := by simp [D,width,widths,bits,List.replicate] <;> decide
-- (2) Counting only well-shaped rows omits the first malformed row.
theorem fault_row_filter : (size reader3).counts.rows=2 ∧ (size reader3).counts.rows≠1 := by
  rw [reader3_size];decide
-- (3) Omitting malformed descendants misses the leaf in row 2.
theorem fault_child_filter : (size reader3).counts.leaves=1 ∧ (size reader3).counts.leaves≠0 := by
  rw [reader3_size];decide
-- (4) Treating a repeated physical value as one occurrence loses row and leaf.
theorem fault_dedup :
    let x:=mkclaim 7 (mkcert 3 [mkrow 2 1 3 leaf,mkrow 2 1 3 leaf])
    (size x).counts=⟨2,1,2⟩ ∧ (size x).counts≠⟨1,1,1⟩ := by
  simp [mkclaim,mkcert,mkrow,size,leaf,certSize,payloadSize,rowSize,rowsSize,cadd,coneInternal,coneLeaf,coneRow,czero] <;> decide
-- (5) Removing from the static envelope a positive work entry fee.
theorem fault_entry : (entryQuote.price+⟨0,0⟩).W>0 := by decide
-- (6) Checking work only would accept a construction-short quote.
def shortC : Limits :=
  ⟨fun _=>⟨100,0⟩,fun _=>⟨0,0⟩,fun _ _=>true⟩
theorem fault_axis :
  let q:=primEvent .compare (.nat 1) (.nat 1)
  q.1.price.W≤(shortC.quote ⟨"test","s0"⟩).W ∧
  checkedQuote shortC ⟨"test","s0"⟩ q.1 q.2=none := by decide
#print axioms fault_arity
#print axioms fault_row_filter
#print axioms fault_child_filter
#print axioms fault_dedup
#print axioms fault_entry
#print axioms fault_axis
end LoomE4.Cost581
