import Size
namespace LoomE4.Cost581

/-- Independent user hand-count expression: one row for every slot, plus the
recursive counts of fourth fields of four-field rows. -/
def childCount : Value → Counts
  | .tuple [_,_,_,c] => certSize c
  | _ => czero

def childCounts (fs : List Value) : Counts :=
  fs.foldr (fun x a=>cadd (childCount x) a) czero

theorem row_hand (v : Value) : rowSize v=cadd coneRow (childCount v) := by
  unfold childCount
  split
  · rw [rowSize]
  · rw [rowSize]
    simp [cadd,coneRow,czero]
    all_goals assumption

theorem rows_hand (fs : List Value) :
    rowsSize fs=cadd ⟨0,0,fs.length⟩ (childCounts fs) := by
  induction fs with
  | nil=>simp [rowsSize,childCounts,cadd,czero]
  | cons x xs ih=>
    rw [rowsSize,row_hand,ih]
    simp [childCounts,cadd,coneRow]
    omega

theorem internal_hand (g : Value) (fs : List Value) :
    certSize (.case pcertChoice 1 (.tuple [g,.tuple fs])) =
      cadd ⟨0,1,fs.length⟩ (childCounts fs) := by
  rw [certSize_internal,rows_hand]
  simp [cadd,coneInternal]

/-- Each written potential row count is independent of numeric content. These three
clauses are the hand traversal; malformed nodes/rows still contribute. -/
theorem count_wrong_kind_nat (n : Nat) : certSize (.nat n)=coneLeaf := by rw [certSize]; intro c j v h; cases h
theorem count_wrong_kind_tuple (xs : List Value) : certSize (.tuple xs)=coneLeaf := by rw [certSize]; intro c j v h; cases h
theorem count_leaf (c : Choice) (j : Nat) (v : Value)
    (h : ¬(c=pcertChoice ∧ j=1)) : certSize (.case c j v)=coneLeaf := by rw [certSize,if_neg h]

/-- A more literal expression of the frozen static counts per expensive comparison.
    It charges k-1 ordinary comparisons and one product compare, with no
    subtraction of an envelope. -/
def cmpWithProduct (t : Tariffs) (k : Nat) : Pair :=
  times (k-1) t.compare+t.productCompare

theorem cmp_replace (d k : Nat) (hk : 0<k) :
    times k (tariffs d).compare+
      (⟨(tariffs d).productCompare.W-(tariffs d).compare.W,0⟩ : Pair) =
    cmpWithProduct (tariffs d) k := by
  have hm : (tariffs d).compare.W≤(tariffs d).productCompare.W := Nat.le_max_left _ _
  have hC : (tariffs d).compare.C=2 := rfl
  have hC' : (tariffs d).productCompare.C=2 := rfl
  apply Pair.ext'
  · simp [times,cmpWithProduct]
    have h : (k-1)*(tariffs d).compare.W+(tariffs d).compare.W=k*(tariffs d).compare.W := by
      calc
        _ = (k-1)*(tariffs d).compare.W+1*(tariffs d).compare.W := by simp
        _ = (k-1+1)*(tariffs d).compare.W := by rw [Nat.add_mul]
        _ = k*(tariffs d).compare.W := by rw [show k-1+1=k by omega]
    omega
  · simp [times,cmpWithProduct,hC,hC']; omega

#print axioms row_hand
#print axioms rows_hand
#print axioms internal_hand
#print axioms cmp_replace
end LoomE4.Cost581
