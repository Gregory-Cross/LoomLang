import Pattern652
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 5000000
@[simp] theorem errorBind {α β:Type} (e:String)(f:α→R β) :
  ((Except.error e : R α) >>= f) = .error e := rfl
@[simp] theorem errorMap {α β:Type} (e:String)(f:α→β) :
  f <$> (Except.error e : R α) = (Except.error e : R β) := rfl

theorem PatternTree.complete (cx:Ctx)(f:Nat)(st sf:St)(p:J)(q:Pattern)(xs:List String)
    (h:(Decode.patternFuel f cx p).run st=.ok ((q,xs),sf)) :
    PatternTree cx f st p q xs sf := by
  induction f generalizing st sf p q xs with
  | zero=>simp [Decode.patternFuel,bad] at h
  | succ n ih=>
    simp only [Decode.patternFuel,Decode.patternStep] at h
    split at h
    · rename_i x
      by_cases hn:x="" ∨ '.' ∈ x.toList
      · simp [hn,bad] at h
      · have hne:x≠"":=fun hx=>hn (.inl hx)
        have hd:x.contains '.'=false:=by simpa using (fun h : '.' ∈ x.toList => hn (.inr h))
        simp [hn] at h
        obtain ⟨⟨rfl,rfl⟩,rfl⟩:=h
        exact .var hne hd
    · rename_i name j ps
      -- read the tag first, then zero/unary constructor shape
      cases ht:(tag cx name j "undeclared-pattern-choice" "pattern-alternative-out-of-range").run st with
      | error msg=>simp [ht] at h
      | ok pair=>
        rcases pair with ⟨c,s1⟩
        cases ps with
        | nil=>
          simp [ht] at h
          obtain ⟨⟨rfl,rfl⟩,rfl⟩:=h
          exact .con0 ht
        | cons child rest=>
          cases rest with
          | nil=>
            simp [ht] at h
            cases hc:(Decode.patternFuel n cx child).run s1 with
            | error msg=>simp [hc] at h
            | ok pair=>
              rcases pair with ⟨⟨r,ys⟩,s2⟩
              simp [hc] at h
              obtain ⟨⟨rfl,rfl⟩,rfl⟩:=h
              exact .con1 ht (ih _ _ _ _ _ hc)
          | cons a b=>simp [ht,bad,errorBind,errorMap] at h
    · simp [bad] at h
#print axioms PatternTree.complete
end LoomE4.Document652
