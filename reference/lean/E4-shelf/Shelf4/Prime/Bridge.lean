import Shelf4.Content
import Shelf.Prime.Proved
import Shelf4.Prime.Proved
/-
Program 08 gives the yes to the same inputs in both editions.
-/
namespace BothEditions
set_option maxRecDepth 100000
set_option maxHeartbeats 2000000
open LoomE3.ShelfPrime
theorem lift_good {n c} (h:LoomE3.ShelfPrime.Good n c) : LoomE4.ShelfPrime.Good n (lift c) := by
  refine LoomE3.ShelfPrime.Good.rec
   (motive_1:=fun n c _=>LoomE4.ShelfPrime.Good n (lift c))
   (motive_2:=fun n g fs i prev acc _=>LoomE4.ShelfPrime.GoodRows n g (fs.map lift) i prev acc) ?_ ?_ ?_ ?_ h
  · simpa [lift_case,lift_tuple] using LoomE4.ShelfPrime.Good.leaf
  · intro n g fs h1 h2 h3 h4 _ h6 ih
    rw [lift_case,lift_tuple]
    simp only [List.map_cons,List.map_nil,lift_nat,lift_tuple]
    exact .node h1 h2 h3 (by simpa using h4) ih h6
  · intro n g fs prev
    simpa using (LoomE4.ShelfPrime.GoodRows.done (n:=n) (g:=g) (fs:=fs.map lift) (prev:=prev))
  · intro n g fs i prev acc q k t c hr hp hk ht hu _ hc _ ihc ihr
    apply LoomE4.ShelfPrime.GoodRows.next _ hp hk ht hu ihc hc ihr
    simp [List.getElem?_map,hr,lift_tuple,lift_nat]
theorem lower_good {n c} (h:LoomE4.ShelfPrime.Good n c) : LoomE3.ShelfPrime.Good n (lower c) := by
  refine LoomE4.ShelfPrime.Good.rec
   (motive_1:=fun n c _=>LoomE3.ShelfPrime.Good n (lower c))
   (motive_2:=fun n g fs i prev acc _=>LoomE3.ShelfPrime.GoodRows n g (fs.map lower) i prev acc) ?_ ?_ ?_ ?_ h
  · simpa [lower_case,lower_tuple] using LoomE3.ShelfPrime.Good.leaf
  · intro n g fs h1 h2 h3 h4 _ h6 ih
    rw [lower_case,lower_tuple]
    simp only [List.map_cons,List.map_nil,lower_nat,lower_tuple]
    exact .node h1 h2 h3 (by simpa using h4) ih h6
  · intro n g fs prev
    simpa using (LoomE3.ShelfPrime.GoodRows.done (n:=n) (g:=g) (fs:=fs.map lower) (prev:=prev))
  · intro n g fs i prev acc q k t c hr hp hk ht hu _ hc _ ihc ihr
    apply LoomE3.ShelfPrime.GoodRows.next _ hp hk ht hu ihc hc ihr
    simp [List.getElem?_map,hr,lower_tuple,lower_nat]
theorem question_lift (n:Nat) (c:LoomE3.Value) :
    lift (LoomE3.ShelfPrime.question n c)=LoomE4.ShelfPrime.question n (lift c) := by
  simp [LoomE3.ShelfPrime.question,LoomE4.ShelfPrime.question,lift_tuple,lift_nat,lift_case]
theorem question_lower (n:Nat) (c:LoomE4.Value) :
    lower (LoomE4.ShelfPrime.question n c)=LoomE3.ShelfPrime.question n (lower c) := by
  simp [LoomE3.ShelfPrime.question,LoomE4.ShelfPrime.question,lower_tuple,lower_nat,lower_case]
theorem same_yes (v:LoomE3.Value) :
    (∃ σ k o, LoomE3.Runs LoomE3.ShelfPrime.program σ v k o ∧ o.result=.returned LoomE3.ShelfPrime.yes) ↔
    (∃ σ k o, LoomE4.Runs LoomE4.ShelfPrime.program σ (lift v) k o ∧ o.result=.returned LoomE4.ShelfPrime.yes) := by
  rw [LoomE3.ShelfPrime.yes_iff_good,LoomE4.ShelfPrime.yes_iff_good]
  constructor
  · rintro ⟨n,c,rfl,h⟩
    exact ⟨n,lift c,question_lift n c,lift_good h⟩
  · rintro ⟨n,c,h,hg⟩
    have h':=congrArg lower h
    rw [lower_lift,question_lower] at h'
    exact ⟨n,lower c,h',lower_good hg⟩
end BothEditions
