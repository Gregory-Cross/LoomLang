import Lifting
import Grants
/- Reviewer's own Lean proofs, card 0238, part B (PROPOSED until read by somebody else): the local obligations that Lifting.lean
   leaves open about the log and the sample, HigherGrantPrefix from "every larger grant has a semantic end", and what ANY two grants share. -/
namespace LoomTrial
namespace Two
open Card0238

def seen (r : Ref) (s : State) : Nat := (find r s.visits).getD 0
theorem find_drop {r r' : Ref} (h : r' ≠ r) : ∀ (l : List (Ref × Nat)), find r' (l.filter fun p => decide (p.1 ≠ r)) = find r' l
  | [] => rfl
  | (x,v)::l => by
    by_cases e : x = r
    · subst e; simp only [List.filter, find, ne_eq, not_true, decide_false, if_neg h]; exact find_drop h l
    · simp only [List.filter, find, ne_eq, e, not_false_eq_true, decide_true]; rw [find_drop h l]
theorem seen_visit (r r' : Ref) (s : State) : seen r' (siteVisit r s).2 = if r' = r then seen r s + 1 else seen r' s := by
  simp only [seen, siteVisit, find]
  split
  · simp
  · next h => rw [find_drop h]

/-- visits only rise; the sample changes only at the selected visit, reached for the first time -/
def VS (st : Start) (a b : State) : Prop :=
  (∀ r, seen r a ≤ seen r b) ∧ (b.sample = a.sample ∨ ∃ sel, st.selection = some sel ∧ sel.visit = seen sel.ref a + 1 ∧ sel.visit ≤ seen sel.ref b)
theorem VS.refl (st : Start) (a : State) : VS st a a := ⟨fun _ => Nat.le_refl _, .inl rfl⟩
/-- within a quote: visits untouched, sample untouched unless the locus is the selected one -/
def W (st : Start) (l : Locus) (a b : State) : Prop := b.visits = a.visits ∧ (b.sample = a.sample ∨ isSelected st l = true)
theorem settled_W {start : Start} {a s : State} {q : Pair} {row : Row} {l : Locus} {n : Option VName} (h : W start l a s) :
    let t := settle q s
    let t' := if isSelected start l then {t with sample := some ⟨q,t.remaining⟩} else t
    W start l a (match hook start l .commit with
      | some cause => publishStop t' row (.host .commit cause)
      | none => (⟨{t' with log := t'.log ++ [LogLine.event row]},.paid t'.paid n⟩ : QResult)).state := by
  intro t t'
  have : W start l a t' := by
    simp only [t', t]; split
    · next e => exact ⟨h.1, .inr e⟩
    · exact h
  split <;> exact this
theorem settleStage_W {start : Start} {s : State} {r : Row} {q : Pair} {e : Effect} : W start r.locus s (settleStage s r q e start).state := by
  cases e with
  | select n => exact settled_W ⟨rfl, .inl rfl⟩
  | bind e => exact settled_W ⟨rfl, .inl rfl⟩
  | form k => exact settled_W (by split <;> exact ⟨rfl, .inl rfl⟩)
theorem fullHold_W {start : Start} {s : State} {r : Row} {q : Pair} {f g} : W start r.locus s (fullHold start s r q f g).state := by
  unfold fullHold; dsimp only; split
  · exact ⟨rfl, .inl rfl⟩
  · split
    · exact ⟨rfl, .inl rfl⟩
    · exact settleStage_W (r := {r with deficits := _, fragments := _, holds := _, access := _})
theorem priceEvent_W {start : Start} {s : State} {r : Row} {p : Spec} : W start r.locus s (priceEvent start s r p).state := by
  have z : ∀ b : State, b.visits = s.visits → b.sample = s.sample → W start r.locus s b := fun _ h1 h2 => ⟨h1, .inl h2⟩
  have f : ∀ (r' : Row) q f g, r'.locus = r.locus → W start r.locus s (fullHold start s r' q f g).state := by
    intro r' q f g e; rw [← e]; exact fullHold_W
  unfold priceEvent; dsimp only; split
  · split
    · exact z _ rfl rfl
    · split
      · exact z _ rfl rfl
      · exact f _ _ _ _ rfl
  · split
    · exact z _ rfl rfl
    · split
      · split
        · exact z _ rfl rfl
        · exact f _ _ _ _ rfl
      · exact z _ rfl rfl
theorem Q_VS {start : Start} {m : Machine} {c site p} : VS start m.st (Q start m c site p).state := by
  have up : ∀ b : State, W start ⟨⟨c.defId,site⟩,seen ⟨c.defId,site⟩ m.st + 1,c.activation⟩ (siteVisit ⟨c.defId,site⟩ m.st).2 b → VS start m.st b := by
    intro b ⟨h1, h2⟩
    have hv : ∀ r, seen r b = if r = ⟨c.defId,site⟩ then seen ⟨c.defId,site⟩ m.st + 1 else seen r m.st := by
      intro r; rw [← seen_visit]; simp only [seen, h1]
    refine ⟨fun r => ?_, ?_⟩
    · rw [hv]; split
      · next e => rw [e]; omega
      · exact Nat.le_refl _
    · rcases h2 with h2 | h2
      · exact .inl h2
      · unfold isSelected at h2; split at h2
        · cases h2
        · next sel e =>
          have ⟨e1, e2⟩ := of_decide_eq_true h2
          dsimp only at e1 e2
          exact .inr ⟨sel, e, by rw [e1, e2], by rw [hv, if_pos e1, e2]; exact Nat.le_refl _⟩
  unfold Q; dsimp only; split
  · exact up _ ⟨rfl, .inl rfl⟩
  · split
    · split
      · exact up _ ⟨rfl, .inl rfl⟩
      · exact up _ (priceEvent_W (s := {(siteVisit ⟨c.defId,site⟩ m.st).2 with assigned := _}) (r := {locus := ⟨⟨c.defId,site⟩,_,c.activation⟩, operation := _, operands := _, source := _, pre := _, post := _, cumulative := _, pending := _, assignments := _}))
    · exact up _ (priceEvent_W (s := (siteVisit ⟨c.defId,site⟩ m.st).2) (r := {locus := ⟨⟨c.defId,site⟩,_,c.activation⟩, operation := _, operands := _, source := _, pre := _, post := _, cumulative := _, pending := _}))
theorem afterQ_VS {start : Start} {m : Machine} {q : QResult} {k} (h : VS start m.st q.state) (hk : ∀ o n, VS start m.st (k o n).2.2) : VS start m.st (afterQ m q k).st := by
  unfold afterQ; split
  · exact h
  · exact h
  · exact hk _ _
theorem next_VS (start : Start) (m : Machine) : VS start m.st (next start m).st := by
  have sel : ∀ c site p, VS start m.st (selectedResult m (Q start m c site p)).st := fun _ _ _ => afterQ_VS Q_VS fun _ _ => Q_VS
  have read : ∀ c site k s n, VS start m.st (readRule start m c site k s n).st := by
    intro c site k s n; unfold readRule; split
    · exact .refl _ _
    · exact sel _ _ _
  have arg : ∀ c site k l, VS start m.st (args m c site k l).st := by intro c site k l; unfold args; split <;> exact .refl _ _
  unfold next; split
  · unfold entry; split
    · split
      · exact afterQ_VS Q_VS fun _ _ => Q_VS
      · exact .refl _ _
    · exact .refl _ _
  · unfold returnTo; split
    · exact .refl _ _
    · split
      · split <;> exact .refl _ _
      · exact ⟨fun _ => Nat.le_refl _, .inl rfl⟩
      · exact .refl _ _
      · exact .refl _ _
  · unfold applyOp; split
    · unfold call; split
      · exact .refl _ _
      · split
        · exact afterQ_VS Q_VS fun _ _ => Q_VS
        · exact .refl _ _
    · split
      · exact .refl _ _
      · dsimp only; split
        · exact .refl _ _
        · exact sel _ _ _
  · split
    · exact .refl _ _
    · split <;> first | exact read _ _ _ _ _ | exact arg _ _ _ _ | exact .refl _ _
  · exact .refl _ _

def SampOK (st : Start) (s : State) : Prop := ∀ a, s.sample = some a → ∃ sel, st.selection = some sel ∧ sel.visit ≤ seen sel.ref s
theorem step_sample {st : Start} {a b : State} (v : VS st a b) (h : SampOK st a) :
    SampOK st b ∧ ∀ x, a.sample = some x → b.sample = some x := by
  obtain ⟨v1, v2⟩ := v
  rcases v2 with v2 | ⟨sel, e, e1, e2⟩
  · refine ⟨fun x hx => ?_, fun x hx => by rw [v2]; exact hx⟩
    obtain ⟨sel, e, e1⟩ := h x (by rw [← v2]; exact hx)
    exact ⟨sel, e, Nat.le_trans e1 (v1 _)⟩
  · refine ⟨fun _ _ => ⟨sel, e, e2⟩, fun x hx => ?_⟩
    obtain ⟨sel', e', e3⟩ := h x hx
    rw [e] at e'; cases e'; omega
theorem runs_sample {st : Start} {m n : Machine} (r : Runs st m n) : SampOK st m.st → ∀ x, m.st.sample = some x → n.st.sample = some x := by
  induction r with
  | halt => exact fun _ _ h => h
  | advance m n _ _ ih => intro h x hx; have := step_sample (next_VS st m) h; exact ih this.1 x (this.2 x hx)

theorem align_symm {g h : Pair} : ∀ {a b : List LogLine}, balanceAlignment g h a b → balanceAlignment h g b a
  | [], [], _ => trivial
  | .event _ :: _, .event _ :: _, h1 => ⟨h1.1.symm, h1.2.1.symm, align_symm h1.2.2⟩
  | .letExtend .. :: _, .letExtend .. :: _, h1 => ⟨h1.1.symm, align_symm h1.2⟩
  | [], .event _ :: _, h1 => h1.elim
  | [], .letExtend .. :: _, h1 => h1.elim
  | .event _ :: _, [], h1 => h1.elim
  | .letExtend .. :: _, [], h1 => h1.elim
  | .event _ :: _, .letExtend .. :: _, h1 => h1.elim
  | .letExtend .. :: _, .event _ :: _, h1 => h1.elim
theorem LogRel.symm {g h : Pair} {a b : List LogLine} (x : LogRel g h a b) : LogRel h g b a := ⟨x.1.symm, align_symm x.2⟩
theorem cut_stable {m m' : Machine} (h : Cut m m') : stableRows m' = m.st.log ∧ allowanceCut m'.ctrl = true := by
  obtain ⟨⟨t, h1, h2⟩, ⟨x, h3⟩, _⟩ := h
  have : allowanceCut m'.ctrl = true := by rw [h1]; unfold allowanceCut; dsimp only; cases e : t.reason <;> simp_all [allow]
  refine ⟨?_, this⟩
  unfold stableRows; rw [if_pos this, h3]; simp
/-- both ends reached together -/
theorem together {g h : Pair} {m n : Machine} (hm : MS g h m n) (hf : semanticFinal m.ctrl = true) : PrefixResult g h m n := by
  obtain ⟨hs, hc, hk⟩ := hm
  have hsm := sample_get hs
  have h3 : shiftPair g h m.st.remaining n.st.remaining := by
    have rb := hs.rb; have ra := hs.ra
    obtain ⟨⟨_, _, _, e⟩, _⟩ := hs; rw [e] at rb ⊢; exact shift_of ra rb
  have lg := hs.lg; have sm := hs.sm
  refine ⟨by rw [← hc]; exact hf, ?_, ?_, fun e => ?_⟩
  · unfold AlignedPrefix stableRows; split
    · refine ⟨n.st.log.take (m.st.log.length - 1), n.st.log.drop (m.st.log.length - 1), (List.take_append_drop _ _).symm, ?_, ?_⟩
      · rw [List.map_take, List.map_take, lg.1]
      · exact take_align lg.2
    · exact ⟨n.st.log, [], by simp, lg.1, lg.2⟩
  · intro a ha; rw [ha] at sm
    cases e : n.st.sample with
    | none => rw [e] at sm; exact sm.elim
    | some b => rw [e] at sm; exact ⟨b, rfl, sm⟩
  · obtain ⟨⟨_, _, _, e⟩, _⟩ := hs
    exact ⟨hc, by rw [e], by rw [e], by rw [e], by rw [e], by rw [e], by rw [e], by rw [e], hk, lg.1, lg.2, h3, hsm⟩
where take_align : ∀ {k : Nat} {a b : List LogLine}, balanceAlignment g h a b → balanceAlignment g h (a.take k) (b.take k)
  | 0, _, _, _ => by simp [balanceAlignment]
  | _+1, [], [], _ => trivial
  | _+1, .event _ :: _, .event _ :: _, h1 => ⟨h1.1, h1.2.1, take_align h1.2.2⟩
  | _+1, .letExtend .. :: _, .letExtend .. :: _, h1 => ⟨h1.1, take_align h1.2⟩
  | _+1, [], .event _ :: _, h1 => h1.elim
  | _+1, [], .letExtend .. :: _, h1 => h1.elim
  | _+1, .event _ :: _, [], h1 => h1.elim
  | _+1, .letExtend .. :: _, [], h1 => h1.elim
  | _+1, .event _ :: _, .letExtend .. :: _, h1 => h1.elim
  | _+1, .letExtend .. :: _, .event _ :: _, h1 => h1.elim

theorem prefix_step (s : Start) {g h : Pair} (le_gh : le g h) {m z z' : Machine} (r : Runs s m z) : ∀ {n}, MS g h m n → SampOK s n.st →
    semanticFinal z.ctrl = true → Runs s n z' → semanticFinal z'.ctrl = true → PrefixResult g h z z' := by
  induction r with
  | halt m hf =>
    intro n hm _ hz r' _
    have : n = z' := runs_unique s (.halt n (by rw [← hm.ctrl]; exact hf)) r'
    subst this; exact together hm hz
  | advance m z hf r ih =>
    intro n hm ho hz r' hz'
    cases r' with
    | halt _ hn => rw [← hm.ctrl, hf] at hn; cases hn
    | advance _ _ hn r' =>
      rcases next_rel s hm with h1 | h1 | h1
      · exact ih h1 (step_sample (next_VS s n) ho).1 hz r' hz'
      · have ⟨e1, e2⟩ := cut_stable h1
        have fin : final (next s m).ctrl = true := by obtain ⟨⟨t, ht, _⟩, _⟩ := h1; rw [ht]; rfl
        have e : z = next s m := runs_unique s r (.halt _ fin)
        subst e
        have full : Runs s n z' := .advance n z' hn r'
        obtain ⟨xs, hx⟩ := (runs_grow full).1
        refine ⟨hz', ⟨n.st.log, xs, hx, by rw [e1]; exact hm.st.lg.1, by rw [e1]; exact hm.st.lg.2⟩, ?_, fun e => by rw [e2] at e; cases e⟩
        intro a ha; rw [h1.2.2] at ha
        have sm := hm.st.sm; rw [ha] at sm
        cases e : n.st.sample with
        | none => rw [e] at sm; exact sm.elim
        | some b => rw [e] at sm; exact ⟨b, runs_sample full ho b e, sm⟩
      · exact (h1.2.1 le_gh).elim

theorem runs_grant' {s : Start} {k : Pair} {m n : Machine} (r : Runs {s with grant := k} m n) : Runs s m n := by
  have := runs_grant (k := s.grant) r; exact this
theorem initial_sampOK (s : Start) (k : Pair) : SampOK s (initialMachine {s with grant := k}).st := by
  intro a h; simp [initialMachine, initialState] at h
/-- The larger-grant theorem, as Lifting.lean states it, from one premise only: under each larger grant the run has a semantic end. -/
theorem higherGrantPrefix (s : Start) (ends : ∀ k, le s.grant k → ∃ z, Runs {s with grant := k} (initialMachine {s with grant := k}) z ∧ semanticFinal z.ctrl = true) :
    HigherGrantPrefix s := by
  intro z r hz k hw hc
  obtain ⟨z', r', hz'⟩ := ends k ⟨hw, hc⟩
  exact ⟨z', r', prefix_step s ⟨hw, hc⟩ r (initial_rel s k) (initial_sampOK s k) hz (runs_grant' r') hz'⟩

theorem any_step (s : Start) {g h : Pair} {m z z' : Machine} (r : Runs s m z) : ∀ {n}, MS g h m n → Runs s n z' →
    AlignedPrefix g h z z' ∨ AlignedPrefix h g z' z := by
  induction r with
  | halt m hf =>
    intro n hm r'
    have : n = z' := runs_unique s (.halt n (by rw [← hm.ctrl]; exact hf)) r'
    subst this
    have lg := hm.st.lg
    left; unfold AlignedPrefix stableRows; split
    · exact ⟨n.st.log.take (m.st.log.length - 1), n.st.log.drop (m.st.log.length - 1), (List.take_append_drop _ _).symm,
        by rw [List.map_take, List.map_take, lg.1], together.take_align lg.2⟩
    · exact ⟨n.st.log, [], by simp, lg.1, lg.2⟩
  | advance m z hf r ih =>
    intro n hm r'
    have hn : final n.ctrl = false := by rw [← hm.ctrl]; exact hf
    cases r' with
    | halt _ hn' => rw [hn] at hn'; cases hn'
    | advance _ _ _ r' =>
      rcases next_rel s hm with h1 | h1 | ⟨h1, _⟩
      · exact ih h1 r'
      · have fin : final (next s m).ctrl = true := by obtain ⟨⟨t, ht, _⟩, _⟩ := h1; rw [ht]; rfl
        have e : z = next s m := runs_unique s r (.halt _ fin)
        subst e
        obtain ⟨xs, hx⟩ := (runs_grow (.advance n z' hn r')).1
        exact .inl ⟨n.st.log, xs, hx, by rw [(cut_stable h1).1]; exact hm.st.lg.1, by rw [(cut_stable h1).1]; exact hm.st.lg.2⟩
      · have fin : final (next s n).ctrl = true := by obtain ⟨⟨t, ht, _⟩, _⟩ := h1; rw [ht]; rfl
        have e : z' = next s n := runs_unique s r' (.halt _ fin)
        subst e
        obtain ⟨xs, hx⟩ := (runs_grow (.advance m z hf r)).1
        have lg := hm.st.lg.symm
        exact .inr ⟨m.st.log, xs, hx, by rw [(cut_stable h1).1]; exact lg.1, by rw [(cut_stable h1).1]; exact lg.2⟩
/-- For ANY two grants, comparable or not, and any start: of two finished runs one record, without its refused row, begins the other. -/
theorem anyTwoGrants (s : Start) (k : Pair) {z z' : Machine} (r : Runs s (initialMachine s) z)
    (r' : Runs {s with grant := k} (initialMachine {s with grant := k}) z') :
    AlignedPrefix s.grant k z z' ∨ AlignedPrefix k s.grant z' z := any_step s r (initial_rel s k) (runs_grant' r')
end Two
end LoomTrial
