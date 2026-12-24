import LoomE4.Decode
namespace LoomE4.Reader656
open LoomE4.Decode
set_option maxHeartbeats 5000000
set_option maxRecDepth 100000
@[simp] theorem bindOk {α β:Type} (a:α)(f:α→R β) : ((Except.ok a : R α) >>= f)=f a := rfl
@[simp] theorem bindError {α β:Type} (a:String)(f:α→R β) : ((Except.error a : R α) >>= f)=.error a := rfl
@[simp] theorem mapOk {α β:Type} (a:α)(f:α→β) : f <$> (Except.ok a : R α)=.ok (f a) := rfl
@[simp] theorem mapError {α β:Type} (a:String)(f:α→β) : f <$> (Except.error a : R α)=.error a := rfl

theorem skip_le (cs:List Char): (skip cs).length≤cs.length := by
  induction cs with
  | nil=>simp [skip]
  | cons c cs ih=>
    rw [skip]
    split
    · simpa using Nat.le.step ih
    · exact Nat.le_refl _

theorem string_le (cs acc:List Char)(s:String)(rest:List Char)
    (h:readString acc cs=.ok (s,rest)) : rest.length≤cs.length := by
  induction cs generalizing acc with
  | nil=>simp [readString] at h
  | cons c cs ih=>
    by_cases hq:c='"'
    · subst c; simp [readString] at h; rcases h with ⟨_,rfl⟩; simp
    · by_cases hb:c='\\'
      · subst c; simp [readString] at h
      · rw [readString] at h <;> try assumption
        split at h
        · cases h
        · exact Nat.le.step (ih _ h)

-- A successful parse retains no more remaining characters than supplied.
-- Parent proof uses this lemma after a comma and the explicit one-character
-- consumption of an opener/colon; no property of error messages needed.
def Remainders (fuel:Nat) : Prop :=
  (∀ room cs j rest,readValueFuel fuel room cs=.ok (j,rest) → rest.length≤cs.length) ∧
  (∀ room acc cs j rest,readItemsFuel fuel room acc cs=.ok (j,rest) → rest.length≤cs.length) ∧
  (∀ room acc cs j rest,readMembersFuel fuel room acc cs=.ok (j,rest) → rest.length≤cs.length)

theorem remaining (fuel:Nat) : Remainders fuel := by
  induction fuel with
  | zero=>
    constructor
    · intros; simp [readValueFuel] at *
    · constructor
      · intros; simp [readItemsFuel] at *
      · intros; simp [readMembersFuel] at *
  | succ n ih=>
    obtain ⟨hv,hi,hm⟩:=ih
    constructor
    · intro room cs j rest h
      have hs := skip_le cs
      simp only [readValueFuel] at h
      split at h
      · simp_all; omega
      · rename_i _ rr heq
        cases hr:readString [] rr with
        | error e=>simp [hr] at h
        | ok p=>
          rcases p with ⟨txt,tail⟩
          have ht:=string_le rr [] txt tail hr
          simp [hr] at h
          rcases h with ⟨_,rfl⟩
          rw [heq,List.length_cons] at hs
          omega
      · rename_i _ rr heq
        have hp:=skip_le rr
        rw [heq,List.length_cons] at hs
        split at h
        · cases h
        · split at h
          · simp_all; omega
          · have ht:=hi _ _ _ _ _ h
            omega
      · rename_i _ rr heq
        have hp:=skip_le rr
        rw [heq,List.length_cons] at hs
        split at h
        · cases h
        · split at h
          · simp_all; omega
          · have ht:=hm _ _ _ _ _ h
            omega
      · rename_i _ c rr _ _ _ _ heq
        rw [heq,List.length_cons] at hs
        split at h
        · cases h
        · cases h
          simp only [List.length_drop,List.length_cons]
          omega
      · cases h
    · constructor
      · intro room acc cs j rest h
        simp only [readItemsFuel] at h
        cases hr:readValueFuel n room cs with
        | error e=>simp [hr] at h
        | ok pair=>
          rcases pair with ⟨v,rr⟩
          have hprev := hv room cs v rr hr
          simp only [hr,bindOk] at h
          have hskip := skip_le rr
          split at h
          · have ht:=hi _ _ _ _ _ h
            simp_all; omega
          · simp_all; omega
          · cases h
      · intro room acc cs j rest h
        simp only [readMembersFuel] at h
        split at h
        · rename_i _ rr heq
          have hskip:=skip_le cs
          rw [heq,List.length_cons] at hskip
          cases hr:readString [] rr with
          | error e=>simp [hr] at h
          | ok p=>
            rcases p with ⟨key,tail⟩
            have hstr:=string_le rr [] key tail hr
            simp only [hr,bindOk] at h
            split at h
            · simp at h
            · have htail:=skip_le tail
              split at h
              · rename_i r1 r2 eq
                cases hvv:readValueFuel n room r2 with
                | error e=>simp [hvv] at h
                | ok p=>
                  rcases p with ⟨v,t⟩
                  have hval:=hv room r2 v t hvv
                  have hlast:=skip_le t
                  simp only [hvv,bindOk] at h
                  split at h
                  · have hres:=hm _ _ _ _ _ h
                    simp_all; omega
                  · simp_all; omega
                  · cases h
              · cases h
        · cases h
#print axioms skip_le
#print axioms string_le
#print axioms remaining
end LoomE4.Reader656
