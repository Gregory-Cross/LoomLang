import Shelf4.Shared
import Shelf4.Pell.Program
/-
What the helpers of program 10 return.
-/
namespace LoomE4.ShelfPell
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000
set_option linter.unusedSimpArgs false
abbrev program := PellGenerated.program
def yes : Value := .case ⟨"pell",3⟩ 0 .empty
def no : Value := .case truth 0 .empty
def alt (j:Nat) : Value := .case ⟨"pell",3⟩ j .empty
theorem mul_value (a b:Nat) : program.value 1 [.nat a,.nat b] = some (.nat (a*b)) := by
  exact value_mul_body a b (by rw [PellGenerated.mul_value,PellGenerated.body_mul])
theorem eqtag_nat (x y:Nat) : program.value 7 [(primEvent .compare (.nat x) (.nat y)).2] =
    some (.nat (if x=y then 1 else 0)) := by
  rw [PellGenerated.eqtag_value,PellGenerated.body_eqtag]
  by_cases h:x<y
  · have hn:x≠y:=by omega
    simp [primEvent,orderOf,h,hn,firstMatch,fitHead,Pattern.fit,ev,order,Value.empty]
  · by_cases he:x=y
    · subst y; simp [primEvent,orderOf,firstMatch,fitHead,Pattern.fit,ev,order,Value.empty]
    · simp [primEvent,orderOf,h,he,firstMatch,fitHead,Pattern.fit,ev,order,Value.empty]
theorem eqtag_none : program.value 7 [Value.none] = some (.nat 0) := by
  rw [PellGenerated.eqtag_value,PellGenerated.body_eqtag]; rfl
def natFlag : Value→Nat | .nat _=>1 | _=>0
theorem isnat_value (v:Value) : program.value 0 [v] = some (.nat (natFlag v)) := by
  rw [PellGenerated.isnat_value,PellGenerated.body_isnat]
  rw [ev_call]
  simp only [evs,ev_prim,ev_loc,ev_lit,List.getElem?_cons_zero,Option.bind_some]
  rw [PellGenerated.orderNat_value,PellGenerated.body_orderNat]
  cases v with
  | nat n => by_cases h:n=0 <;> simp [primEvent,orderOf,h,firstMatch,fitHead,Pattern.fit,ev,order,Value.empty,natFlag]
  | tuple _ => rfl
  | case _ _ _ => rfl
theorem pair_value (x y p q mode:Nat) :
    program.value 2 [.nat x,.nat y,.nat p,.nat q,.nat mode] =
      some (if x=p ∧ y=q then if mode=0 then yes else alt 1 else no) := by
  rw [PellGenerated.pair_value,PellGenerated.body_pair]
  read
  simp only [cmp_nat,ev_cas,ev_lit,Option.bind_some]
  by_cases hx:x=p <;> by_cases hy:y=q <;> by_cases hm:mode=0 <;>
    by_cases hxlt:x<p <;> by_cases hylt:y<q <;> simp [hx,hy,hm,hxlt,hylt,yes,no,alt,Value.empty,truth] <;> omega
theorem finish_yes (x y p q odd mode:Nat) :
    program.value 3 [.nat x,.nat y,.nat p,.nat q,.nat odd,.nat mode] = some yes ↔
    mode=0 ∧ (if odd=0 then x=p ∧ y=q else x=p*p+p*p+1 ∧ y=p*q+p*q) := by
  rw [PellGenerated.finish_value,PellGenerated.body_finish]
  read
  simp only [cmp_nat,ev_cas,ev_lit,Option.bind_some,mul_value,add_nat,pair_value]
  by_cases hm:mode=0
  · subst mode
    by_cases ho:odd=0 <;> simp [ho,yes,no,alt,truth,Value.empty]
  · by_cases hm1:mode=1
    · subst mode; by_cases ho:odd=1 <;> by_cases hx:x=p <;> by_cases hy:y=q <;> simp [ho,hx,hy,yes,no,alt,truth,Value.empty]
    · by_cases hm2:mode=2
      · subst mode
        by_cases ho:odd=0 <;> by_cases hx:x=0 <;> by_cases hy:y=0 <;>
          simp [ho,hx,hy,yes,no,alt,truth,Value.empty]
      · have hmgt:2<mode:=by omega
        simp [hm,hm1,hm2,show ¬ mode<2 by omega,show ¬ mode<1 by omega,yes,no,alt,truth,Value.empty]
end LoomE4.ShelfPell
