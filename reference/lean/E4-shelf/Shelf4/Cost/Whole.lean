import Shelf4.Cost.JoinPrime
import Shelf4.Cost.RowsBound
import Shelf4.Cost.RootNonprime
import Shelf4.Cost.RootPrimeMalformed
/-
The formula is enough, for every input that the edition lets in.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
open Generated LoomE4.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000

theorem route_zero_shape (x:Value) (h:(size x).route=0) :
    ∃ n c,x=.tuple [n,.case claimChoice 0 c] := by
  unfold size at h
  split at h
  · split at h
    · rename_i hh
      obtain ⟨hc,hj⟩:=hh
      exact ⟨_,_,by rw [hc,hj]⟩
    · split at h <;> contradiction
  · contradiction

theorem whole_cond (rows:RowsBridge) (x:Value) (hx:x.ok Generated.program=true) :
    ∀ k:Pair, bound x≤k →
      ∃ v p o, Runs Generated.program none x k o ∧
      o.result=.returned v ∧ total o.trace=p ∧ p≤bound x ∧
      k=p+o.bal ∧ (∀ o',Runs Generated.program none x k o'→o'=o) := by
  by_cases hr:(size x).route=0
  · obtain ⟨n,c,rfl⟩:=route_zero_shape x hr
    cases n with
    | tuple vs=>exact prime_non_nat _ _ (by intro a h;cases h)
    | case ch j v=>exact prime_non_nat _ _ (by intro a h;cases h)
    | nat n=>
      let x:=Value.tuple [.nat n,.case claimChoice 0 c]
      have hn:width (.nat n)≤D x:=field_le_D (by simp [x])
      have hc:width (.case claimChoice 0 c)≤D x:=field_le_D (by simp [x])
      have hco:(Value.case claimChoice 0 c).ok Generated.program=true:=Value.allOk_iff.1 hx _ (by simp)
      simp only [Value.ok,Bool.and_eq_true] at hco
      rw [width] at hn
      rw [width] at hc
      exact check_prime_entry n c (all_prime_bound rows (D x) (D_min x) n hn c hc hco.2)
  · exact nonprime_bound x hx hr

theorem rows_bridge : RowsBridge := by
  intro d n g fs hd hn hn2 hg1 hgn hlen hw hok child
  apply rows_start_bound d n g fs hd hn (by omega) hgn hw hok
  intro q c hq hqb hc hco
  exact child q hq hqb c hc hco

theorem whole (x:Value) (hx:x.ok Generated.program=true) :
    ∀ k:Pair, bound x≤k →
      ∃ v p o, Runs Generated.program none x k o ∧
      o.result=.returned v ∧ total o.trace=p ∧ p≤bound x ∧
      k=p+o.bal ∧ (∀ o',Runs Generated.program none x k o'→o'=o) :=
  whole_cond rows_bridge x hx
end LoomE4.Cost
