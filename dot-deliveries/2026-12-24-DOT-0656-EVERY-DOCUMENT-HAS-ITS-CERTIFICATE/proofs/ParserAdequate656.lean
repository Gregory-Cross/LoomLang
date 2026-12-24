import ParserBounds656
import ParserStable656
namespace LoomE4.Reader656
open LoomE4.Decode
set_option maxHeartbeats 5000000
set_option maxRecDepth 100000

-- Positive adequacy: if any recursion allowance can produce a successful
-- parse, the prescribed input-length allowance also produces that exact parse.
def Adequate (n:Nat) : Prop :=
 (∀ m room cs j rest, 2*cs.length+1≤n → readValueFuel m room cs=.ok (j,rest) →
     readValueFuel n room cs=.ok (j,rest)) ∧
 (∀ m room acc cs j rest, 2*cs.length+2≤n → readItemsFuel m room acc cs=.ok (j,rest) →
     readItemsFuel n room acc cs=.ok (j,rest)) ∧
 (∀ m room acc cs j rest, 2*cs.length+2≤n → readMembersFuel m room acc cs=.ok (j,rest) →
     readMembersFuel n room acc cs=.ok (j,rest))

theorem adequate (n:Nat):Adequate n := by
  induction n with
  | zero=>
    constructor
    · intros; omega
    · constructor <;> intros <;> omega
  | succ n ih=>
    obtain ⟨hv,hi,hm⟩:=ih
    constructor
    · intro m room cs j rest hbound h
      cases m with
      | zero=>cases h
      | succ m=>
        have hs:=skip_le cs
        simp only [readValueFuel] at h ⊢
        split at h
        · simp_all
        · simp_all
        · rename_i _ rr heq
          have hp:=skip_le rr
          rw [heq,List.length_cons] at hs
          split at h
          · cases h
          · simp only [if_neg ‹room≠0›]
            split at h
            · simp_all
            · have hs' := hi m (room-1) [] _ j rest (by simp_all [List.length_cons];omega) h
              simp_all
        · rename_i _ rr heq
          have hp:=skip_le rr
          rw [heq,List.length_cons] at hs
          split at h
          · cases h
          · simp only [if_neg ‹room≠0›]
            split at h
            · simp_all
            · have hs' := hm m (room-1) [] _ j rest (by simp_all [List.length_cons];omega) h
              simp_all
        · simp_all
        · cases h
    · constructor
      · intro m room acc cs j rest hbound h
        cases m with
        | zero=>cases h
        | succ m=>
          simp only [readItemsFuel] at h ⊢
          cases hr:readValueFuel m room cs with
          | error e=>simp [hr] at h
          | ok pair=>
            rcases pair with ⟨v,rr⟩
            have hprev := (remaining m).1 room cs v rr hr
            have hsmall := hv m room cs v rr (by omega) hr
            simp only [hr,hsmall,bindOk] at h ⊢
            have hs:=skip_le rr
            split at h
            · have hsmall := hi m room (v::acc) _ j rest (by simp_all [List.length_cons];omega) h
              simp_all
            · simp_all
            · cases h
      · intro m room acc cs j rest hbound h
        cases m with
        | zero=>cases h
        | succ m=>
          simp only [readMembersFuel] at h ⊢
          split at h
          · rename_i _ rr heq
            have hskip:=skip_le cs
            rw [heq,List.length_cons] at hskip
            cases hr:readString [] rr with
            | error e=>simp [hr] at h
            | ok p=>
              rcases p with ⟨key,tail⟩
              have hstr:=string_le rr [] key tail hr
              simp only [hr,bindOk] at h ⊢
              split at h
              · simp at h
              · rename_i hnot
                simp only [if_neg hnot]
                have htail:=skip_le tail
                split at h
                · rename_i _ r2 eq
                  rw [eq,List.length_cons] at htail
                  cases hvv:readValueFuel m room r2 with
                  | error e=>simp [hvv] at h
                  | ok p=>
                    rcases p with ⟨v,t⟩
                    have hval: t.length≤r2.length := (remaining m).1 room r2 v t hvv
                    have hsmall := hv m room r2 v t (by omega) hvv
                    have hlast:=skip_le t
                    simp only [hvv,hsmall,bindOk] at h ⊢
                    split at h
                    · have hsmall := hm m room ((key,v)::acc) _ j rest (by simp_all [List.length_cons];omega) h
                      simp_all
                    · simp_all
                    · cases h
                · cases h
          · cases h

theorem wrapper_success (m room:Nat)(cs:List Char)(j:J)(rest:List Char)
    (h:readValueFuel m room cs=.ok (j,rest)) : readValue room cs=.ok (j,rest) :=
  (adequate (2*cs.length+4)).1 m room cs j rest (by omega) h

theorem wrapper_success_stable (room:Nat)(cs:List Char)(j:J)(rest:List Char)(m:Nat)
    (h:readValue room cs=.ok (j,rest))(hm:2*cs.length+4≤m):
    readValueFuel m room cs=.ok (j,rest) :=
  stable_success ((stable_all (2*cs.length+4)).1 m hm room cs) h
#print axioms adequate
#print axioms wrapper_success
#print axioms wrapper_success_stable
end LoomE4.Reader656
