import Shelf4.Refute.Cap.Clauses
import Shelf4.Refute.Cap.Steps
import Shelf4.Cap.Runs
namespace LoomE4.RefuteCap
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
open ExactBody Caps Refute
set_option maxRecDepth 20000
set_option maxHeartbeats 30000000

/-- Every row is natural-valued and has at least two masks. Initial clauses
are exactly two fields. Actual lengths and every offered hint contribute to B.
No premise says the purported proof is mathematically valid. -/
theorem whole_budget (T:List (List Nat))(m B:Nat)(hB:2≤B)(hm:m≤T.length)
 (hN:bits T.length≤B)
 (hClauses:∀ j,j<m→∃ p q,T[j]?=some [p,q] ∧ bits p≤B ∧ bits q≤B)
 (hrows:rowsOK T B)(hwidth:∀ row∈T,∀ x∈row,bits x≤B)
 (hClen:∀ row∈T,bits row.length≤B):
 ∃ v p,Returns program (inputV T m) v p ∧ p≤wholeCap B m (T.length-m) (tailHints T m):=by
 have hmB:bits m≤B:=Nat.le_trans (bits_mono hm) hN
 have hc:followCallback T B:=by
   intro k a b hs hrow hk
   let c:=a::b::hs
   have hmem:c∈T:=List.mem_of_getElem? hrow
   have hl:=hClen c hmem
   have hcw:=hwidth c hmem
   have hka:bits k≤B:=Nat.le_trans (bits_mono (by omega:k≤T.length)) hN
   have ha:bits a≤B:=hcw a (by simp [c])
   have hb:bits b≤B:=hcw b (by simp [c])
   exact follows_budget T c k 2 hs.length a b B hB (by omega) hka (by simp [c];omega) hl ha hb hcw hrows
 obtain ⟨p,hp,hbp⟩:=clauses_budget T m B hB hmB hClauses
 obtain ⟨v,r,hr,hbr⟩:=steps_budget_join T B m (T.length-m) hB (by omega) hN hrows hc
 have hcall:=main_yes T m v p (beginPrice r) hp (begin_yes T m v r hr)
 have hcap:=main_cap B p r hB
 refine ⟨v,entryQuote.price+mainPrice p (beginPrice r),hcall,?_⟩
 simp [wholeCap,tailCap,stepUnit,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

abbrev Clause := Nat × Nat
abbrev Step := (Nat × Nat) × List Nat
/-- The conditions as pairs of numbers, and after them each step with the numbers behind it. -/
def table (F : List Clause) (S : List Step) : List (List Nat) := F.map (fun c => [c.1, c.2]) ++ S.map fun s => s.1.1 :: s.1.2 :: s.2
/-- The input that run.py hands over. -/
def input (F : List Clause) (S : List Step) : Value :=
  .tuple [.nat F.length, .tuple (F.map (fun c => .tuple [.nat c.1, .nat c.2]) ++ S.map fun s => .tuple (.nat s.1.1 :: .nat s.1.2 :: s.2.map .nat))]
theorem input_eq (F : List Clause) (S : List Step) : input F S = inputV (table F S) F.length := by
  simp [input, inputV, tableV, table, rowV, Function.comp_def]

/-- How many references stand in the steps, over all. -/
def references (S : List Step) : Nat := (S.map fun s => s.2.length).sum
/-- The most digits of a clause number (the greatest variable that stands in one), of a reference, of the number of entries and of a step's fields. -/
def digits (F : List Clause) (S : List Step) : Nat :=
  maxOf ([2, bits (F.length + S.length)] ++ F.flatMap (fun c => [bits c.1, bits c.2]) ++ S.flatMap fun s => bits (s.2.length + 2) :: (s.1.1 :: s.1.2 :: s.2).map bits)
def cap (F : List Clause) (S : List Step) : Pair := wholeCap (digits F S) F.length S.length (references S)

/-- The cap in numbers: B the digits, r the references, p the digits of 4B + 4. -/
theorem cap_page (F : List Clause) (S : List Step) : let B := digits F S; let r := references S; let p := bits (4 * B + 4)
    cap F S = ⟨(F.length + 1) * (38 + 25 * B + 20 * p) + (r + S.length + 1) * (68 + 54 * B + 48 * p) + (S.length + 1) * (40 + 17 * B + 12 * p) + 29 + 9 * B + 4 * p,
      (F.length + 1) * (3 * B + 6) + (r + S.length + 1) * (8 * B + 8) + (S.length + 1) * (2 * B + 4) + B + 2⟩ := by
  intro B r p
  have h : stepsBill B + nextBill B = ⟨40 + 17 * B + 12 * p, 2 * B + 4⟩ := by
    apply Pair.ext' <;> simp only [stepsBill, nextBill, Pair.add_W, Pair.add_C, p] <;> omega
  show wholeCap B F.length S.length r = _
  unfold wholeCap
  rw [h]
  apply Pair.ext' <;> simp only [scale, clauseBill, followBill, frontBill, Pair.add_W, Pair.add_C, p] <;> omega

/-- Every question of this form, whether its steps follow or not: no run pays more than the cap, and with as much there is an answer. -/
theorem capped (F : List Clause) (S : List Step) : Capped program (input F S) (cap F S) := by
  have le (x : Nat) (h : x ∈ [2, bits (F.length + S.length)] ++ F.flatMap (fun c => [bits c.1, bits c.2]) ++ S.flatMap fun s => bits (s.2.length + 2) :: (s.1.1 :: s.1.2 :: s.2).map bits) :
      x ≤ digits F S := le_maxOf h
  have hlen : (table F S).length = F.length + S.length := by simp [table]
  have hF : ∀ c ∈ F, bits c.1 ≤ digits F S ∧ bits c.2 ≤ digits F S := fun c hc =>
    ⟨le _ (List.mem_append_left _ (List.mem_append_right _ (List.mem_flatMap.2 ⟨c, hc, by simp⟩))),
      le _ (List.mem_append_left _ (List.mem_append_right _ (List.mem_flatMap.2 ⟨c, hc, by simp⟩)))⟩
  have hS : ∀ s ∈ S, bits (s.2.length + 2) ≤ digits F S ∧ ∀ x ∈ s.1.1 :: s.1.2 :: s.2, bits x ≤ digits F S := fun s hs =>
    ⟨le _ (List.mem_append_right _ (List.mem_flatMap.2 ⟨s, hs, by simp⟩)),
      fun x hx => le _ (List.mem_append_right _ (List.mem_flatMap.2 ⟨s, hs, List.mem_cons_of_mem _ (List.mem_map_of_mem hx)⟩))⟩
  have h2 : 2 ≤ digits F S := le 2 (by simp)
  have hrow : ∀ r ∈ table F S, (∃ a b t, r = a :: b :: t) ∧ (∀ x ∈ r, bits x ≤ digits F S) ∧ bits r.length ≤ digits F S := by
    intro r hr
    rcases List.mem_append.1 hr with hr | hr
    · obtain ⟨c, hc, rfl⟩ := List.mem_map.1 hr
      refine ⟨⟨_, _, _, rfl⟩, ?_, Nat.le_trans (show bits 2 ≤ 2 by decide) h2⟩
      simp only [List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
      exact hF c hc
    · obtain ⟨s, hs, rfl⟩ := List.mem_map.1 hr
      exact ⟨⟨_, _, _, rfl⟩, (hS s hs).2, (hS s hs).1⟩
  have hrows : rowsOK (table F S) (digits F S) := by
    intro i hi
    obtain ⟨⟨a, b, t, e⟩, hx, _⟩ := hrow _ (List.getElem_mem hi)
    exact ⟨a, b, t, by rw [List.getElem?_eq_getElem hi, e], hx a (by simp [e]), hx b (by simp [e])⟩
  obtain ⟨v, p, hr, hp⟩ := whole_budget (table F S) F.length (digits F S) h2 (by omega) (by rw [hlen]; exact le _ (by simp))
    (fun j hj => ⟨F[j].1, F[j].2, by simp [table, List.getElem?_append_left, hj], hF _ (List.getElem_mem hj)⟩) hrows (fun r hr => (hrow r hr).2.1) (fun r hr => (hrow r hr).2.2)
  rw [← input_eq] at hr
  refine capped_of_returns hr ?_
  have h1 : (table F S).length - F.length = S.length := by omega
  have h3 : tailHints (table F S) F.length = references S := by
    simp [tailHints, table, references, List.drop_append_of_le_length, Function.comp_def]
  rwa [h1, h3] at hp
end LoomE4.RefuteCap
