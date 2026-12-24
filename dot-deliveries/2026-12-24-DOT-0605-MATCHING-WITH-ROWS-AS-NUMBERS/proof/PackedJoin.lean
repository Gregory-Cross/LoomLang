import PackedWhole
import PackedTyped
namespace LoomE4.PackedShelf
open LoomE4 PackedGenerated MatchingPacked605
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

def input (l r : Nat) (G M : List Nat) (A B : Nat) : Value :=
  .tuple [.nat l,.nat r,encNats G,encNats M,.nat A,.nat B]

theorem rawMain_typed (l r : Nat) (G M : List Nat) (A B : Nat) :
    rawMain (input l r G M A B)=packedCheck l r G M A B := by
  simp [rawMain,input,encNats,eqB,getV,getEvent,packedCheck]
  by_cases hg : G.length=l <;> by_cases hm : M.length=l <;> simp [hg,hm]
  rw [←rawLoop_typed r G M A B l 0 (by omega) (by omega)]
  rfl

theorem rawMain_true_iff (x : Value) :
    rawMain x=true ↔ ∃ l r G M A B, x=input l r G M A B ∧ TightGood l r G M A B := by
  constructor
  · intro h
    cases x with
    | nat n => simp [rawMain] at h
    | case c j v => simp [rawMain] at h
    | tuple xs =>
      by_cases hx : xs.length=6
      · obtain ⟨a,b,c,d,e,f,rfl⟩:=fields6 xs hx
        simp [rawMain,getV,getEvent,eqB] at h
        cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> cases f <;> simp at h
        case nat.nat.tuple.tuple.nat.nat l r Gs Ms A B =>
          obtain ⟨⟨⟨⟨hg,hm⟩,ha⟩,hb⟩,hloop⟩:=h
          obtain ⟨G,M,rfl,rfl⟩:=nat_lists_of_loop_true r Gs Ms A B l 0 hg hm hloop
          have hy : rawMain (input l r G M A B)=true := by
            simpa [rawMain,input,encNats,getV,getEvent,eqB,hg,hm,ha,hb] using hloop
          rw [rawMain_typed] at hy
          exact ⟨l,r,G,M,A,B,rfl,(packedCheck_iff _ _ _ _ _ _).1 hy⟩
      · simp [rawMain,hx] at h
  · rintro ⟨l,r,G,M,A,B,rfl,h⟩
    exact (rawMain_typed _ _ _ _ _ _).trans ((packedCheck_iff _ _ _ _ _ _).2 h)

theorem value_yes (x : Value) :
    program.value program.entry [x]=some (.nat 1) ↔
    ∃ l r G M A B,x=input l r G M A B ∧ TightGood l r G M A B := by
  change program.value 4 [x]=some (.nat 1) ↔ _
  rw [main_mean,←rawMain_true_iff]
  cases rawMain x <;> simp [flag]

theorem returns_yes (x : Value) :
    (∃ p, Returns program x (.nat 1) p) ↔
    ∃ l r G M A B,x=input l r G M A B ∧ TightGood l r G M A B := by
  rw [←value_yes]
  constructor
  · rintro ⟨p,h⟩
    obtain ⟨o,hr,_,hp,_⟩:=h p
    exact value_of_run hr (hp (by exact ⟨Nat.le_refl _,Nat.le_refl _⟩)).1
  · exact returns_of_value

theorem yes_maximum {x : Value} {σ k o} (h : Runs program σ x k o)
    (hv : o.result=.returned (.nat 1)) :
    ∃ l r G M A B,x=input l r G M A B ∧
      Matching15.Maximum (rowGraph l r G) (matchGraph l r M) := by
  obtain ⟨l,r,G,M,A,B,hx,ht⟩:=(value_yes x).1 (value_of_run h hv)
  exact ⟨l,r,G,M,A,B,hx,packedCheck_maximum _ _ _ _ _ _ ((packedCheck_iff _ _ _ _ _ _).2 ht)⟩

#print axioms main_mean
#print axioms value_yes
#print axioms returns_yes
#print axioms yes_maximum
end LoomE4.PackedShelf
