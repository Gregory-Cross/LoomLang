import LoomE3
namespace LoomE3
/-- A return from a plain entry entails a paid top entry followed by its body
in the precise frame, allowance, and one-event prefix. This is the first
inversion of ReturnRulesComplete, not the context-polymorphic completeness
theorem. -/
theorem return_enters_body {P : Program} {x v : Value} {d : Def} {e : Expr}
    {k : Pair} {o : Outcome}
    (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e)
    (hr : Runs P none x k o) (hv : o.result = .returned v) :
    1 ≤ k.W ∧ Ends P none
      ⟨.eval [x] e, [], ⟨k.W - 1, k.C⟩,
        [⟨P.entrySite, 1, .topEntry, 1, 0⟩]⟩ o := by
  have hrun : run P none (start x k) = o := ends_iff.mp hr
  by_cases hW : k.W < 1
  · have hs : step P none (start x k) =
        .stop ⟨.cut ⟨P.entrySite, 1, [.topEntry], .work, 1, 0, 0, k, []⟩, k, []⟩ := by
      simp [step, start, plan, pay, visitOf, Schedule.hits, entryQuote, Quote.known, Row.ifRefused, hW]
    rw [run_stop hs] at hrun
    rw [← hrun] at hv
    cases hv
  · let transfer : Config := ⟨.transfer P.entry [x], [], ⟨k.W - 1, k.C⟩,
        [⟨P.entrySite, 1, .topEntry, 1, 0⟩]⟩
    have hs : step P none (start x k) = .go transfer := by
      simp [transfer, step, start, plan, pay, visitOf, Schedule.hits, entryQuote, Quote.known, hW]
    have hb' : step P none transfer = .go
        ⟨.eval [x] e, [], ⟨k.W - 1, k.C⟩, [⟨P.entrySite, 1, .topEntry, 1, 0⟩]⟩ := by
      simp [transfer, step, plan, hd, hb]
    rw [run_go hs, run_go hb'] at hrun
    exact ⟨by omega, ends_iff.mpr hrun⟩
#print axioms return_enters_body
end LoomE3
