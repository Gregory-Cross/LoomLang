import ParserBounds656
namespace LoomE4.Reader656
open LoomE4.Decode
set_option maxHeartbeats 5000000
set_option maxRecDepth 100000
-- Exact adequacy for all results, with no hypothesis on the error string.
-- Two allowances each exceeding the phase measure give identical answers.
def ExactBound (n:Nat):Prop :=
 (∀ m room cs, 2*cs.length+1≤n → n≤m → readValueFuel n room cs=readValueFuel m room cs) ∧
 (∀ m room acc cs, 2*cs.length+2≤n → n≤m → readItemsFuel n room acc cs=readItemsFuel m room acc cs) ∧
 (∀ m room acc cs, 2*cs.length+2≤n → n≤m → readMembersFuel n room acc cs=readMembersFuel m room acc cs)
theorem exact_bound (n:Nat):ExactBound n:=by
  induction n with
  | zero=>
    constructor
    · intros;omega
    · constructor <;> intros <;> omega
  | succ n ih=>
    obtain ⟨hv,hi,hm⟩:=ih
    constructor
    · intro m room cs hb hnm
      cases m with
      | zero=>omega
      | succ m=>
        have hnm:n≤m:=by omega
        have hs:=skip_le cs
        simp only [readValueFuel]
        split
        · rfl
        · rfl
        · rename_i _ rr heq
          have hp:=skip_le rr
          rw [heq,List.length_cons] at hs
          split
          · rfl
          · split
            · rfl
            · apply hi <;> omega
        · rename_i _ rr heq
          have hp:=skip_le rr
          rw [heq,List.length_cons] at hs
          split
          · rfl
          · split
            · rfl
            · apply hm <;> omega
        · rfl
        · rfl
    · constructor
      · intro m room acc cs hb hnm
        cases m with
        | zero=>omega
        | succ m=>
          have hnm:n≤m:=by omega
          simp only [readItemsFuel]
          rw [←hv m room cs (by omega) hnm]
          cases hr:readValueFuel n room cs with
          | error msg=>rfl
          | ok p=>
            rcases p with ⟨v,rr⟩
            have hp:rr.length≤cs.length:=(remaining n).1 room cs v rr hr
            have hs:=skip_le rr
            simp only [bindOk]
            split
            · rename_i _ next eq
              rw [eq,List.length_cons] at hs
              apply hi <;> omega
            · rfl
            · rfl
      · intro m room acc cs hb hnm
        cases m with
        | zero=>omega
        | succ m=>
          have hnm:n≤m:=by omega
          have hs:=skip_le cs
          simp only [readMembersFuel]
          split
          · rename_i _ rr heq
            rw [heq,List.length_cons] at hs
            cases hr:readString [] rr with
            | error msg=>rfl
            | ok p=>
              rcases p with ⟨key,tail⟩
              have hp:=string_le rr [] key tail hr
              simp only [bindOk]
              split
              · rfl
              · have htail:=skip_le tail
                split
                · rename_i _ r2 eq
                  rw [eq,List.length_cons] at htail
                  rw [←hv m room r2 (by omega) hnm]
                  cases hr2:readValueFuel n room r2 with
                  | error msg=>rfl
                  | ok p=>
                    rcases p with ⟨v,t⟩
                    have hval: t.length≤r2.length := (remaining n).1 room r2 v t hr2
                    have hlast:=skip_le t
                    simp only [bindOk]
                    split
                    · rename_i _ next eq2
                      rw [eq2,List.length_cons] at hlast
                      apply hm <;> omega
                    · rfl
                    · rfl
                · rfl
          · rfl
theorem parser_wrapper_exact (room:Nat)(cs:List Char)(m:Nat)
    (h:2*cs.length+4≤m):readValue room cs=readValueFuel m room cs:=
  (exact_bound (2*cs.length+4)).1 m room cs (by omega) h
#print axioms exact_bound
#print axioms parser_wrapper_exact
end LoomE4.Reader656
