import SquaresProof
import SquaresMath
namespace LoomE4.Squares625
def GoodCertificate (x : Value) : Prop :=
 ∃ n a b : Nat, x=.tuple [.nat n,.nat a,.nat b] ∧ a*a=n+b*b
def BadCertificate (x : Value) : Prop :=
 ∃ n a b : Nat, x=.tuple [.nat n,.nat a,.nat b] ∧ a*a≠n+b*b
theorem triple_no (n a b : Nat) :
 (answer (.tuple [.nat n,.nat a,.nat b]) = .case order 0 .empty ∨
  answer (.tuple [.nat n,.nat a,.nat b]) = .case order 2 .empty) ↔ a*a≠n+b*b := by
 by_cases h : a*a < n+b*b
 · simp [answer,orderOf,h,Nat.ne_of_lt h]
 · by_cases e : a*a=n+b*b <;> simp [answer,orderOf,h,e]

theorem answer_yes_iff (x:Value) : answer x=.case order 1 .empty ↔ GoodCertificate x := by
 cases x with
 | nat n => simp [answer,GoodCertificate,Value.none,option,order]
 | case c j v => simp [answer,GoodCertificate,Value.none,option,order]
 | tuple xs =>
   by_cases h : xs.length=3
   · obtain ⟨n,a,b,rfl⟩ := length_three xs h
     cases n <;> cases a <;> cases b <;>
       simp [GoodCertificate,answer,Value.none,option,order] 
     rename_i n a b
     constructor
     · intro h
       exact ⟨n,a,b,⟨rfl,rfl,rfl⟩,(exact_yes n a b).1 h⟩
     · rintro ⟨n',a',b',⟨rfl,rfl,rfl⟩,he⟩
       exact (exact_yes n a b).2 he
   · rw [wrong_length xs h]
     constructor
     · simp [Value.none,option,order]
     · rintro ⟨n,a,b,he,_⟩
       injection he with he
       exact (h (by rw [he]; rfl)).elim

theorem answer_no_iff (x:Value) :
 (answer x=.case order 0 .empty ∨ answer x=.case order 2 .empty) ↔ BadCertificate x := by
 cases x with
 | nat n => simp [answer,BadCertificate,Value.none,option,order]
 | case c j v => simp [answer,BadCertificate,Value.none,option,order]
 | tuple xs =>
   by_cases h : xs.length=3
   · obtain ⟨n,a,b,rfl⟩ := length_three xs h
     cases n <;> cases a <;> cases b <;> simp [BadCertificate,answer,Value.none,option,order]
     rename_i n a b
     constructor
     · intro h
       exact ⟨n,a,b,⟨rfl,rfl,rfl⟩,(triple_no n a b).1 h⟩
     · rintro ⟨n',a',b',⟨rfl,rfl,rfl⟩,he⟩
       exact (triple_no n a b).2 he
   · rw [wrong_length xs h]
     constructor
     · simp [Value.none,option,order]
     · rintro ⟨n,a,b,he,_⟩
       injection he with he
       exact (h (by rw [he]; rfl)).elim

theorem actual_yes (x:Value) :
 (∃ σ k o, Runs program σ x k o ∧ o.result=.returned (.case order 1 .empty)) ↔ GoodCertificate x := by
 rw [← value_iff_run]
 change program.value 0 [x] = some (.case order 1 .empty) ↔ GoodCertificate x
 rw [answer_value]
 simpa using answer_yes_iff x

theorem actual_no (x:Value) :
 (∃ σ k o, Runs program σ x k o ∧
  (o.result=.returned (.case order 0 .empty) ∨ o.result=.returned (.case order 2 .empty))) ↔ BadCertificate x := by
 constructor
 · rintro ⟨σ,k,o,h,he⟩
   apply (answer_no_iff x).1
   rcases he with he|he
   · exact Or.inl (answer_run h he).symm
   · exact Or.inr (answer_run h he).symm
 · intro h
   obtain ⟨o,ho,_,he,_⟩ := whole x (price x)
   refine ⟨none,price x,o,ho,?_⟩
   rw [(he ⟨Nat.le_refl _,Nat.le_refl _⟩).1]
   rcases (answer_no_iff x).2 h with hu|hu
   · exact Or.inl (by rw [hu])
   · exact Or.inr (by rw [hu])

theorem existence_in_program (n : Nat) :
 (∃ a b : Nat, ∃ σ k o, Runs program σ (.tuple [.nat n,.nat a,.nat b]) k o ∧
  o.result=.returned (.case order 1 .empty)) ↔ n%4 ≠ 2 := by
 constructor
 · rintro ⟨a,b,σ,k,o,h,he⟩
   have ha := (answer_run h he).symm
   exact SquaresMath625.obstruction ((exact_yes n a b).1 ha)
 · intro h
   obtain ⟨a,b,he⟩ := (SquaresMath625.existence n).2 h
   have g : GoodCertificate (.tuple [.nat n,.nat a,.nat b]) := ⟨n,a,b,rfl,he⟩
   obtain ⟨σ,k,o,ho,hend⟩ := (actual_yes _).2 g
   exact ⟨a,b,σ,k,o,ho,hend⟩
#print axioms actual_yes
#print axioms actual_no
#print axioms existence_in_program
end LoomE4.Squares625
