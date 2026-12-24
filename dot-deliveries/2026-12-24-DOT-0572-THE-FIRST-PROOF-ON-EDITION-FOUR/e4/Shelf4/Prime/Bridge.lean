import Shelf.Prime.Proved
import Shelf4.Prime.Proved
namespace BothEditions
set_option maxRecDepth 100000
set_option maxHeartbeats 2000000
open LoomE3.ShelfPrime
def lift : LoomE3.Value → LoomE4.Value
  | .nat n => .nat n
  | .tuple vs => .tuple (vs.attach.map fun v=>lift v.val)
  | .case c j v => .case ⟨c.name,c.count⟩ j (lift v)
termination_by v => sizeOf v
decreasing_by
  all_goals simp_wf
  all_goals first | omega | have hh:=List.sizeOf_lt_of_mem v.property; omega
def lower : LoomE4.Value → LoomE3.Value
  | .nat n => .nat n
  | .tuple vs => .tuple (vs.attach.map fun v=>lower v.val)
  | .case c j v => .case ⟨c.name,c.count⟩ j (lower v)
termination_by v => sizeOf v
decreasing_by
  all_goals simp_wf
  all_goals first | omega | have hh:=List.sizeOf_lt_of_mem v.property; omega
theorem lift_tuple (vs:List LoomE3.Value) : lift (.tuple vs) = .tuple (vs.map lift) := by
  rw [lift,List.attach_map_val]
theorem lower_tuple (vs:List LoomE4.Value) : lower (.tuple vs) = .tuple (vs.map lower) := by
  rw [lower,List.attach_map_val]
theorem lift_nat (n:Nat) : lift (.nat n)=.nat n := by rw [lift]
theorem lower_nat (n:Nat) : lower (.nat n)=.nat n := by rw [lower]
theorem lift_case (c:LoomE3.Choice) (j:Nat) (v:LoomE3.Value) : lift (.case c j v)=.case ⟨c.name,c.count⟩ j (lift v) := by rw [lift]
theorem lower_case (c:LoomE4.Choice) (j:Nat) (v:LoomE4.Value) : lower (.case c j v)=.case ⟨c.name,c.count⟩ j (lower v) := by rw [lower]
theorem lower_lift (v:LoomE3.Value) : lower (lift v)=v := by
  cases v with
  | nat n => simp [lift_nat,lower_nat]
  | case c j v =>
    rw [lift_case,lower_case,lower_lift v]
  | tuple vs =>
    rw [lift_tuple,lower_tuple,List.map_map]
    congr 1
    calc
      _ = vs.map id := List.map_congr_left (fun x hx => lower_lift x)
      _ = vs := List.map_id _
termination_by sizeOf v
decreasing_by
  all_goals simp_wf
  all_goals first | omega | have := List.sizeOf_lt_of_mem hx; omega
theorem lift_lower (v:LoomE4.Value) : lift (lower v)=v := by
  cases v with
  | nat n => simp [lift_nat,lower_nat]
  | case c j v =>
    rw [lower_case,lift_case,lift_lower v]
  | tuple vs =>
    rw [lower_tuple,lift_tuple,List.map_map]
    congr 1
    calc
      _ = vs.map id := List.map_congr_left (fun x hx => lift_lower x)
      _ = vs := List.map_id _
termination_by sizeOf v
decreasing_by
  all_goals simp_wf
  all_goals first | omega | have := List.sizeOf_lt_of_mem hx; omega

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
#print axioms same_yes
end BothEditions
