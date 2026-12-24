import PackedMeaning
import MatchingForm605
namespace LoomE4.PackedShelf
open LoomE4 PackedGenerated MatchingPacked605
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

def encNats (xs : List Nat) : Value := .tuple (xs.map Value.nat)

theorem getV_enc_row (xs : List Nat) (i : Nat) (hi : i<xs.length) :
    getV (encNats xs) i = .nat (rowAt xs i) := by
  simp [encNats,getV,getEvent,rowAt,List.getElem?_eq_getElem,hi]
theorem getV_enc_mate (r : Nat) (xs : List Nat) (i : Nat) (hi : i<xs.length) :
    getV (encNats xs) i = .nat (mateAt r xs i) := by
  simp [encNats,getV,getEvent,mateAt,List.getElem?_eq_getElem,hi]

theorem rawLoop_typed (r : Nat) (G M : List Nat) (A B k used : Nat)
    (hg : k≤G.length) (hm : k≤M.length) :
    rawLoop r (encNats G) (encNats M) A B k used = scan r G M A B k used := by
  induction k generalizing used with
  | zero => rfl
  | succ i ih =>
    have hg' : i<G.length := by omega
    have hm' : i<M.length := by omega
    have hgi : i≤G.length := by omega
    have hmi : i≤M.length := by omega
    simp only [rawLoop,getV_enc_row G i hg',getV_enc_mate r M i hm',scan,rowGuard,matchGuard,MatchingPacked605.bit_value]
    by_cases hrow : rowAt G i>>>r=0 <;> by_cases hcov : rowAt G i&&&B=rowAt G i <;>
      by_cases hmate : mateAt r M i<r <;> by_cases he : mateAt r M i=r <;>
      cases ha : A.testBit i <;> cases hb : B.testBit (mateAt r M i) <;>
      cases hbit : (rowAt G i).testBit (mateAt r M i) <;> cases hu : used.testBit (mateAt r M i) <;>
      simp [hrow,hcov,hmate,he,ha,hb,hbit,hu,ih _ hgi hmi]

/-- Every position passed by a successful raw loop contained two natural inputs. -/
theorem rawLoop_nat_fields (r : Nat) (G M : Value) (A B k used : Nat)
    (h : rawLoop r G M A B k used=true) :
    ∀ i, i<k → ∃ row mate : Nat,getV G i=.nat row ∧ getV M i=.nat mate := by
  induction k generalizing used with
  | zero => intro i hi;omega
  | succ k ih =>
    cases hg : getV G k <;> cases hm : getV M k <;> simp [rawLoop,hg,hm] at h
    case nat.nat row m =>
      have ht : ∃ u, rawLoop r G M A B k u=true := by
        by_cases hl : m<r
        · simp [hl,Bool.and_eq_true] at h
          exact ⟨used|||1<<<m,h.2.2⟩
        · by_cases he : m=r
          · simp [hl,he,Bool.and_eq_true] at h
            exact ⟨used,h.2.2⟩
          · simp [hl,he] at h
      intro i hi
      by_cases he : i=k
      · subst i; exact ⟨row,m,hg,hm⟩
      · obtain ⟨u,hu⟩:=ht
        exact ih u hu i (by omega)

/-- Every value in a finite tuple is a natural, hence it has a natural list preimage. -/
theorem natList_of_all (xs : List Value) (h : ∀ v∈xs, ∃ n,v=.nat n) :
    ∃ ns:List Nat,xs=ns.map Value.nat := by
  induction xs with
  | nil => exact ⟨[],rfl⟩
  | cons x xs ih =>
    obtain ⟨a,rfl⟩:=h x (List.mem_cons_self ..)
    obtain ⟨ns,rfl⟩:=ih (fun v hv => h v (List.mem_cons_of_mem _ hv))
    exact ⟨a::ns,rfl⟩

theorem nat_lists_of_loop_true (r : Nat) (Gs Ms : List Value) (A B l used : Nat)
    (hg : Gs.length=l) (hm : Ms.length=l)
    (h : rawLoop r (.tuple Gs) (.tuple Ms) A B l used=true) :
    ∃ G M : List Nat,Gs=G.map Value.nat ∧ Ms=M.map Value.nat := by
  have hf := rawLoop_nat_fields r (.tuple Gs) (.tuple Ms) A B l used h
  obtain ⟨G,hG⟩:=natList_of_all Gs (by
    intro v hv
    obtain ⟨i,hi,he⟩:=List.mem_iff_getElem.mp hv
    obtain ⟨row,m,hr,hm⟩:=hf i (by omega)
    refine ⟨row,?_⟩
    simpa [getV,getEvent,List.getElem?_eq_getElem,hi,he] using hr)
  obtain ⟨M,hM⟩:=natList_of_all Ms (by
    intro v hv
    obtain ⟨i,hi,he⟩:=List.mem_iff_getElem.mp hv
    obtain ⟨row,m,hr,hm⟩:=hf i (by omega)
    refine ⟨m,?_⟩
    simpa [getV,getEvent,List.getElem?_eq_getElem,hi,he] using hm)
  exact ⟨G,M,hG,hM⟩

#print axioms rawLoop_typed
#print axioms nat_lists_of_loop_true
end LoomE4.PackedShelf
