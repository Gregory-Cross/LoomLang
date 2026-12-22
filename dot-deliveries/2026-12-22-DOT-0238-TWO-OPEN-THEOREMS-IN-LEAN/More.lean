import CoreRepaired
/- Claude Rev2, card 0034. PROPOSED. Fact 2 (NoOverspend) for every start, without a premise; the runner's other direction; two starts
   for which fact 1 fails without admission although `arities` holds. -/
namespace LoomTrial
def Inv (s : State) : Prop := (s.log.map debitOf).foldl plus zero = s.spent ∧ plus s.remaining s.spent = s.initial
theorem plus_zero (a : Pair) : plus a zero = a := rfl
theorem pay {r s i q : Pair} (h : plus r s = i) (hw : q.w ≤ r.w) (hc : q.c ≤ r.c) : plus (minus r q) (plus s q) = i := by
  subst h; simp only [plus, minus, Pair.mk.injEq]; constructor <;> omega
theorem publish_inv {s : State} {r : Row} {k : StopKind} {o : Pair} (hr : r.debit = zero) (h : Inv s) : Inv (publishStop s r k o).state := by
  refine ⟨?_, h.2⟩; simp only [publishStop, List.map_append, List.foldl_append, List.map_cons, List.map_nil, List.foldl_cons, List.foldl_nil, debitOf, hr, plus_zero]; exact h.1
theorem intern_inv {k : Key} {s : State} (h : Inv s) : Inv (intern k s).2.2 ∧ (intern k s).2.2.remaining = s.remaining := by
  unfold intern; split <;> exact ⟨h, rfl⟩
theorem settled_inv {start : Start} {s : State} {q : Pair} {row : Row} {l : Locus} {n : Option VName} (h : Inv s) (hw : q.w ≤ s.remaining.w) (hc : q.c ≤ s.remaining.c) (hq : row.debit = q) :
    let t := settle q s
    let t' := if isSelected start l then {t with sample := some ⟨q,t.remaining⟩} else t
    Inv (match hook start l .commit with
      | some cause => publishStop t' row (.host .commit cause)
      | none => (⟨{t' with log := t'.log ++ [LogLine.event row]},.paid t'.paid n⟩ : QResult)).state := by
  intro t t'
  have e1 : t'.log = s.log := by simp only [t', t]; split <;> rfl
  have e2 : t'.spent = plus s.spent q := by simp only [t', t]; split <;> rfl
  have e3 : t'.remaining = minus s.remaining q := by simp only [t', t]; split <;> rfl
  have e4 : t'.initial = s.initial := by simp only [t', t]; split <;> rfl
  split
  · refine ⟨?_, ?_⟩
    · simp only [publishStop, List.map_append, List.foldl_append, List.map_cons, List.map_nil, List.foldl_cons, List.foldl_nil, debitOf, e1, e2, hq, h.1]
    · simp only [publishStop, e2, e3, e4]; exact pay h.2 hw hc
  · refine ⟨?_, ?_⟩
    · simp only [List.map_append, List.foldl_append, List.map_cons, List.map_nil, List.foldl_cons, List.foldl_nil, debitOf, e1, e2, hq, h.1]
    · simp only [e2, e3, e4]; exact pay h.2 hw hc
theorem settleStage_inv {start : Start} {s : State} {r : Row} {q : Pair} {e : Effect} (h : Inv s) (hw : q.w ≤ s.remaining.w) (hc : q.c ≤ s.remaining.c) : Inv (settleStage s r q e start).state := by
  cases e with
  | select n => exact settled_inv h hw hc (by rfl)
  | bind e => exact settled_inv h hw hc (by rfl)
  | form k =>
    have i := intern_inv (k := k) h
    have a : q.w ≤ (intern k s).2.2.remaining.w := by rw [i.2]; exact hw
    have b : q.c ≤ (intern k s).2.2.remaining.c := by rw [i.2]; exact hc
    exact settled_inv i.1 a b (by rfl)
theorem fullHold_inv {start : Start} {s : State} {r : Row} {q : Pair} {f g} (h : Inv s) (hr : r.debit = zero) (hw : q.w ≤ s.remaining.w) (hc : q.c ≤ s.remaining.c) : Inv (fullHold start s r q f g).state := by
  unfold fullHold; dsimp only; split
  · exact publish_inv hr h
  · split
    · exact h
    · exact settleStage_inv h hw hc
theorem priceEvent_inv {start : Start} {s : State} {r : Row} {p : Spec} (h : Inv s) (hr : r.debit = zero) : Inv (priceEvent start s r p).state := by
  unfold priceEvent; dsimp only; split
  · next q _ _ =>
    split
    · exact publish_inv hr h
    · split
      · exact publish_inv hr h
      · next a b => simp only [minus] at a b; exact fullHold_inv h hr (by omega) (by omega)
  · split
    · exact publish_inv hr h
    · split
      · split
        · exact publish_inv hr h
        · next a _ _ _ b => exact fullHold_inv h hr (by dsimp only; omega) (by dsimp only; omega)
      · exact h
theorem Q_inv {start : Start} {m : Machine} {c : Context} {site : Site} {p : Spec} (h : Inv m.st) : Inv (Q start m c site p).state := by
  have h' : Inv (siteVisit ⟨c.defId, site⟩ m.st).2 := h
  unfold Q; dsimp only; split
  · exact publish_inv rfl h'
  · split
    · split
      · exact h'
      · exact priceEvent_inv h' rfl
    · exact priceEvent_inv h' rfl
theorem afterQ_inv {m : Machine} {q : QResult} {k} (h : Inv q.state) (hk : ∀ o n, Inv (k o n).2.2) : Inv (afterQ m q k).st := by
  unfold afterQ; split
  · exact h
  · exact h
  · exact hk _ _
theorem selected_inv {m : Machine} {q : QResult} (h : Inv q.state) : Inv (selectedResult m q).st := afterQ_inv h fun _ _ => h
theorem next_inv {start : Start} {m : Machine} (h : Inv m.st) : Inv (next start m).st := by
  have read : ∀ c site k s n, Inv (readRule start m c site k s n).st := by
    intro c site k s n; unfold readRule; split
    · exact h
    · exact selected_inv (Q_inv h)
  have arg : ∀ c site k l, Inv (args m c site k l).st := by intro c site k l; unfold args; split <;> exact h
  unfold next; split
  · unfold entry; split
    · split
      · exact afterQ_inv (Q_inv h) fun _ _ => Q_inv h
      · exact h
    · exact h
  · unfold returnTo; split
    · exact h
    · split
      · split <;> exact h
      · refine ⟨?_, h.2⟩
        simp only [List.map_append, List.foldl_append, List.map_cons, List.map_nil, List.foldl_cons, List.foldl_nil, debitOf, plus_zero]; exact h.1
      · exact h
      · exact h
  · unfold applyOp; split
    · unfold call; split
      · exact h
      · split
        · exact afterQ_inv (Q_inv h) fun _ _ => Q_inv h
        · exact h
    · split
      · exact h
      · dsimp only; split
        · exact h
        · exact selected_inv (Q_inv h)
  · split
    · exact h
    · split <;> first | exact read _ _ _ _ _ | exact arg _ _ _ _ | exact h
  · exact h
theorem next_initial_runs {start : Start} {m n : Machine} (r : Runs start m n) : Inv m.st → Inv n.st := by
  induction r with
  | halt => exact id
  | advance _ _ _ _ ih => exact fun h => ih (next_inv h)
/-- Fact 2, for every start. -/
theorem noOverspend (s : Start) : NoOverspend s := by
  intro n r
  have h : Inv n.st := next_initial_runs r ⟨rfl, by simp [initialMachine, initialState, plus, zero]⟩
  refine ⟨?_, h⟩
  have := h.2; unfold WithinAllowance; rw [← this]; simp only [plus]; omega
/-- The other direction of `runFor_sound`: with Dot's half, the runner and the relation are the same thing. -/
theorem runFor_complete (s : Start) {m n : Machine} (r : Runs s m n) : ∃ f, runFor s f m = some n := by
  induction r with
  | halt m h => exact ⟨0, by simp [runFor, h]⟩
  | advance m n h _ ih => obtain ⟨f, hf⟩ := ih; exact ⟨f+1, by simp [runFor, h, hf]⟩
/-- Counterexample 1: `arities` holds, but the entry's site does not exist. -/
def noSite : Start := makeStart "gone" [] ⟨9,9⟩
theorem noSite_outside : arities noSite = true ∧ ((runFor noSite 9 (initialMachine noSite)).map fun m => (semanticFinal m.ctrl, m.st.paid)) = some (false, 1) := by decide
/-- Counterexample 2: a let that is its own initializer; it never ends and pays only for the entry. -/
def loop : Start := makeStart "x" [("x",.binding "d.x" "x" "x")] ⟨9,9⟩
theorem loop_arities : arities loop = true := by decide
#eval (runFor loop 2000 (initialMachine loop)).isNone
#print axioms noOverspend
#print axioms runFor_complete
#print axioms noSite_outside
end LoomTrial
