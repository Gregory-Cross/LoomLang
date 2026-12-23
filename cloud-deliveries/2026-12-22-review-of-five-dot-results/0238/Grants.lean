import More
/- Reviewer's own Lean proofs, card 0238 (PROPOSED until read by somebody else). Compiles with Lean 4.28.0, no axioms beyond Lean's own.
   Part A: SufficientGrant for EVERY start, no admission premise. Any two grants: which run stops first, and what they share. -/
namespace LoomTrial
namespace Two

def allow : StopKind → Bool | .host .. => false | _ => true
def le (a b : Pair) : Prop := a.w ≤ b.w ∧ a.c ≤ b.c

/-! ### `next` never reads the grant -/
theorem next_grant (s : Start) (k : Pair) (m : Machine) : next {s with grant := k} m = next s m := by
  cases m with | mk st c f => cases c <;> rfl

/-! ### The log only grows and spending never falls -/
def Grow (a b : State) : Prop := (∃ xs, b.log = a.log ++ xs) ∧ le a.spent b.spent
theorem Grow.refl (a : State) : Grow a a := ⟨⟨[], by simp⟩, Nat.le_refl _, Nat.le_refl _⟩
theorem publish_grow {a s : State} {r k o} (h : Grow a s) (hl : s.log = a.log) : Grow a (publishStop s r k o).state :=
  ⟨⟨[_], by simp only [publishStop, hl]; rfl⟩, h.2⟩
theorem settled_grow {start : Start} {a s : State} {q : Pair} {row : Row} {l : Locus} {n : Option VName} (hl : s.log = a.log) (hs : s.spent = a.spent) :
    let t := settle q s
    let t' := if isSelected start l then {t with sample := some ⟨q,t.remaining⟩} else t
    Grow a (match hook start l .commit with
      | some cause => publishStop t' row (.host .commit cause)
      | none => (⟨{t' with log := t'.log ++ [LogLine.event row]},.paid t'.paid n⟩ : QResult)).state := by
  intro t t'
  have e1 : t'.log = a.log := by simp only [t', t]; split <;> exact hl
  have e2 : t'.spent = plus a.spent q := by simp only [t', t]; split <;> simp [settle, hs]
  split
  · exact ⟨⟨[_], by simp only [publishStop, e1]; rfl⟩, by simp only [publishStop, e2, le, plus]; omega⟩
  · exact ⟨⟨[_], by simp only [e1]; rfl⟩, by simp only [e2, le, plus]; omega⟩
theorem intern_same (k : Key) (s : State) : (intern k s).2.2.log = s.log ∧ (intern k s).2.2.spent = s.spent := by
  unfold intern; split <;> exact ⟨rfl, rfl⟩
theorem settleStage_grow {start : Start} {s : State} {r : Row} {q : Pair} {e : Effect} : Grow s (settleStage s r q e start).state := by
  cases e with
  | select n => exact settled_grow rfl rfl
  | bind e => exact settled_grow rfl rfl
  | form k => exact settled_grow (intern_same k s).1 (intern_same k s).2
theorem fullHold_grow {start : Start} {s : State} {r : Row} {q : Pair} {f g} : Grow s (fullHold start s r q f g).state := by
  unfold fullHold; dsimp only; split
  · exact publish_grow (.refl _) rfl
  · split
    · exact .refl _
    · exact settleStage_grow
theorem priceEvent_grow {start : Start} {s : State} {r : Row} {p : Spec} : Grow s (priceEvent start s r p).state := by
  unfold priceEvent; dsimp only; split
  · split
    · exact publish_grow (.refl _) rfl
    · split
      · exact publish_grow (.refl _) rfl
      · exact fullHold_grow
  · split
    · exact publish_grow (.refl _) rfl
    · split
      · split
        · exact publish_grow (.refl _) rfl
        · exact fullHold_grow
      · exact .refl _
theorem Q_grow {start : Start} {m : Machine} {c site p} : Grow m.st (Q start m c site p).state := by
  unfold Q; dsimp only; split
  · exact publish_grow ⟨⟨[], by simp [siteVisit]⟩, Nat.le_refl _, Nat.le_refl _⟩ rfl
  · split
    · split
      · exact ⟨⟨[], by simp [siteVisit]⟩, Nat.le_refl _, Nat.le_refl _⟩
      · exact (priceEvent_grow (s := {(siteVisit ⟨c.defId,site⟩ m.st).2 with assigned := _}))
    · exact (priceEvent_grow (s := (siteVisit ⟨c.defId,site⟩ m.st).2))
theorem afterQ_grow {m : Machine} {q : QResult} {k} (h : Grow m.st q.state) (hk : ∀ o n, Grow m.st (k o n).2.2) : Grow m.st (afterQ m q k).st := by
  unfold afterQ; split
  · exact h
  · exact h
  · exact hk _ _
theorem selected_grow {start : Start} {m : Machine} {c site p} : Grow m.st (selectedResult m (Q start m c site p)).st :=
  afterQ_grow Q_grow fun _ _ => Q_grow
theorem next_grow (start : Start) (m : Machine) : Grow m.st (next start m).st := by
  have read : ∀ c site k s n, Grow m.st (readRule start m c site k s n).st := by
    intro c site k s n; unfold readRule; split
    · exact .refl _
    · exact selected_grow
  have arg : ∀ c site k l, Grow m.st (args m c site k l).st := by intro c site k l; unfold args; split <;> exact .refl _
  unfold next; split
  · unfold entry; split
    · split
      · exact afterQ_grow Q_grow fun _ _ => Q_grow
      · exact .refl _
    · exact .refl _
  · unfold returnTo; split
    · exact .refl _
    · split
      · split <;> exact .refl _
      · exact ⟨⟨[_], rfl⟩, Nat.le_refl _, Nat.le_refl _⟩
      · exact .refl _
      · exact .refl _
  · unfold applyOp; split
    · unfold call; split
      · exact .refl _
      · split
        · exact afterQ_grow Q_grow fun _ _ => Q_grow
        · exact .refl _
    · split
      · exact .refl _
      · dsimp only; split
        · exact .refl _
        · exact selected_grow
  · split
    · exact .refl _
    · split <;> first | exact read _ _ _ _ _ | exact arg _ _ _ _ | exact .refl _
  · exact .refl _
theorem runs_grow {s : Start} {m n : Machine} (r : Runs s m n) : Grow m.st n.st := by
  induction r with
  | halt m _ => exact .refl _
  | advance m n _ _ ih =>
    have h := next_grow s m
    obtain ⟨⟨x, hx⟩, h1⟩ := h
    obtain ⟨⟨y, hy⟩, h2⟩ := ih
    exact ⟨⟨x ++ y, by rw [hy, hx, List.append_assoc]⟩, Nat.le_trans h1.1 h2.1, Nat.le_trans h1.2 h2.2⟩

/-! ### Two runs under grants g and h, side by side -/
def LogRel (g h : Pair) (a b : List LogLine) : Prop := a.map stripBalances = b.map stripBalances ∧ balanceAlignment g h a b
theorem align_append {g h : Pair} : ∀ {a b : List LogLine} {x y : LogLine}, balanceAlignment g h a b → balanceAlignment g h [x] [y] →
    balanceAlignment g h (a ++ [x]) (b ++ [y])
  | [], [], _, _, _, h2 => h2
  | .event _ :: _, .event _ :: _, _, _, h1, h2 => ⟨h1.1, h1.2.1, align_append h1.2.2 h2⟩
  | .letExtend .. :: _, .letExtend .. :: _, _, _, h1, h2 => ⟨h1.1, align_append h1.2 h2⟩
  | [], .event _ :: _, _, _, h1, _ => h1.elim
  | [], .letExtend .. :: _, _, _, h1, _ => h1.elim
  | .event _ :: _, [], _, _, h1, _ => h1.elim
  | .letExtend .. :: _, [], _, _, h1, _ => h1.elim
  | .event _ :: _, .letExtend .. :: _, _, _, h1, _ => h1.elim
  | .letExtend .. :: _, .event _ :: _, _, _, h1, _ => h1.elim
theorem LogRel.snoc {g h : Pair} {a b : List LogLine} {x y : LogLine} (h1 : LogRel g h a b) (h2 : LogRel g h [x] [y]) :
    LogRel g h (a ++ [x]) (b ++ [y]) :=
  ⟨by simp only [List.map_append, h1.1, h2.1], align_append h1.2 h2.2⟩
def SampRel (g h : Pair) : Option Sample → Option Sample → Prop
  | none, none => True
  | some a, some b => a.debit = b.debit ∧ shiftPair g h a.available b.available
  | _, _ => False

/-- the same state but for the balances -/
structure SS (g h : Pair) (a b : State) : Prop where
  eq : ∃ r l p, b = {a with initial := h, remaining := r, log := l, sample := p}
  ia : a.initial = g
  ra : plus a.remaining a.spent = g
  rb : plus b.remaining b.spent = h
  lg : LogRel g h a.log b.log
  sm : SampRel g h a.sample b.sample
def RR (g h : Pair) (a b : Row) : Prop := (∃ p q, b = {a with pre := p, post := q}) ∧ shiftPair g h a.pre b.pre
theorem shift_of {g h x y s : Pair} (h1 : plus x s = g) (h2 : plus y s = h) : shiftPair g h x y := by
  subst h1; subst h2; simp only [shiftPair, plus, Pair.mk.injEq]; constructor <;> omega
theorem row_rel {g h : Pair} {a b : Row} (h1 : RR g h a b) (h2 : shiftPair g h a.post b.post) : LogRel g h [.event a] [.event b] := by
  obtain ⟨⟨p, q, rfl⟩, h3⟩ := h1
  exact ⟨rfl, h3, h2, trivial⟩

/-- the outcome of one quote, seen from both sides -/
def QR (h : Pair) (g : Pair) (A B : State) (a b : QResult) : Prop :=
  (SS g h a.state b.state ∧ a.ending = b.ending) ∨
  ((∃ t, a.ending = .stopped t ∧ allow t.reason = true) ∧ (∃ x, a.state.log = A.log ++ [x]) ∧ a.state.sample = A.sample) ∨
  (((∃ t, b.ending = .stopped t ∧ allow t.reason = true) ∧ (∃ x, b.state.log = B.log ++ [x]) ∧ b.state.sample = B.sample) ∧ ¬ le g h ∧
    ((∀ o n, a.ending ≠ .paid o n) ∨ ¬ le a.state.spent h))

theorem publish_rel {g h : Pair} {a b : State} {r r' : Row} {k : StopKind} {o : Pair} (hs : SS g h a b) (hr : RR g h r r') :
    SS g h (publishStop a r k o).state (publishStop b r' k o).state ∧ (publishStop a r k o).ending = (publishStop b r' k o).ending := by
  obtain ⟨⟨rm, l, p, rfl⟩, ia, ra, rb, lg, sm⟩ := hs
  obtain ⟨⟨p1, q1, rfl⟩, h3⟩ := hr
  exact ⟨⟨⟨_, _, _, rfl⟩, ia, ra, rb, lg.snoc (row_rel ⟨⟨_, _, rfl⟩, h3⟩ (shift_of ra rb)), sm⟩, rfl⟩

theorem settled_rel {start : Start} {g h : Pair} {a b : State} {q : Pair} {l : Locus} {n : Option VName} (rw rw' : State → Row)
    (hs : SS g h a b) (ha : le q a.remaining) (hb : le q b.remaining)
    (hrw : ∀ x y, SS g h x y → RR g h (rw x) (rw' y) ∧ (rw x).post = x.remaining ∧ (rw' y).post = y.remaining) :
    let t := settle q a
    let t' := if isSelected start l then {t with sample := some ⟨q,t.remaining⟩} else t
    let u := settle q b
    let u' := if isSelected start l then {u with sample := some ⟨q,u.remaining⟩} else u
    let x : QResult := (match hook start l .commit with
      | some cause => publishStop t' (rw t') (.host .commit cause)
      | none => (⟨{t' with log := t'.log ++ [LogLine.event (rw t')]},.paid t'.paid n⟩ : QResult))
    let y : QResult := (match hook start l .commit with
      | some cause => publishStop u' (rw' u') (.host .commit cause)
      | none => (⟨{u' with log := u'.log ++ [LogLine.event (rw' u')]},.paid u'.paid n⟩ : QResult))
    SS g h x.state y.state ∧ x.ending = y.ending := by
  intro t t' u u' x y
  have base : SS g h t' u' := by
    obtain ⟨⟨rm, lo, p, rfl⟩, ia, ra, rb, lg, sm⟩ := hs
    have e1 := pay ra ha.1 ha.2
    have e2 := pay rb hb.1 hb.2
    simp only [t', u', t, u]
    split
    · exact ⟨⟨_, _, _, rfl⟩, ia, e1, e2, lg, rfl, shift_of e1 e2⟩
    · exact ⟨⟨_, _, _, rfl⟩, ia, e1, e2, lg, sm⟩
  obtain ⟨h1, h2, h3⟩ := hrw t' u' base
  simp only [x, y]
  split
  · exact publish_rel base h1
  · have hr := row_rel h1 (by rw [h2, h3]; exact shift_of base.ra (by have := base.rb; obtain ⟨⟨_, _, _, e⟩, _⟩ := base; rw [e] at this ⊢; exact this))
    generalize rw t' = r1 at *
    generalize rw' u' = r2 at *
    generalize t' = A at *
    generalize u' = B at *
    obtain ⟨⟨rm, lo, p, rfl⟩, ia, ra, rb, lg, sm⟩ := base
    exact ⟨⟨⟨_, _, _, rfl⟩, ia, ra, rb, lg.snoc hr, sm⟩, rfl⟩
theorem intern_rel {g h : Pair} {k : Key} {a b : State} (hs : SS g h a b) :
    SS g h (intern k a).2.2 (intern k b).2.2 ∧ (intern k a).1 = (intern k b).1 ∧ (intern k a).2.1 = (intern k b).2.1 ∧
      (intern k a).2.2.remaining = a.remaining ∧ (intern k b).2.2.remaining = b.remaining := by
  obtain ⟨⟨rm, lo, p, rfl⟩, ia, ra, rb, lg, sm⟩ := hs
  unfold intern; dsimp only
  cases findKey k a.keys with
  | some n => exact ⟨⟨⟨_, _, _, rfl⟩, ia, ra, rb, lg, sm⟩, rfl, rfl, rfl, rfl⟩
  | none => exact ⟨⟨⟨_, _, _, rfl⟩, ia, ra, rb, lg, sm⟩, rfl, rfl, rfl, rfl⟩
theorem settleStage_rel {start : Start} {g h : Pair} {a b : State} {r r' : Row} {q : Pair} {e : Effect}
    (hs : SS g h a b) (hr : RR g h r r') (ha : le q a.remaining) (hb : le q b.remaining) :
    SS g h (settleStage a r q e start).state (settleStage b r' q e start).state ∧
      (settleStage a r q e start).ending = (settleStage b r' q e start).ending := by
  obtain ⟨⟨p1, q1, rfl⟩, h3⟩ := hr
  have mkr : ∀ (hit : Option Bool) (n : Option VName) x y, SS g h x y →
      RR g h {r with debit := q, post := x.remaining, cumulative := x.spent, fragments := r.fragments ++ ["Stage","Commit"], ordinal := some x.paid, effect := some e, interned := hit, resultName := n}
        {r with pre := p1, debit := q, post := y.remaining, cumulative := y.spent, fragments := r.fragments ++ ["Stage","Commit"], ordinal := some y.paid, effect := some e, interned := hit, resultName := n} := by
    intro hit n x y hxy
    obtain ⟨⟨_, _, _, rfl⟩, _⟩ := hxy
    exact ⟨⟨_, _, rfl⟩, h3⟩
  cases e with
  | select n => exact settled_rel (l := r.locus) (n := some n) _ _ hs ha hb fun x y hxy => ⟨mkr none (some n) x y hxy, rfl, rfl⟩
  | bind n => exact settled_rel (l := r.locus) (n := none) _ _ hs ha hb fun x y hxy => ⟨mkr none none x y hxy, rfl, rfl⟩
  | form k =>
    obtain ⟨i1, i2, i3, i4, i5⟩ := intern_rel (k := k) hs
    have := settled_rel (start := start) (l := r.locus) (n := some (intern k a).1) _ _ i1 (by rw [i4]; exact ha) (by rw [i5]; exact hb)
      fun x y hxy => ⟨mkr (some (intern k a).2.1) (some (intern k a).1) x y hxy, rfl, rfl⟩
    unfold settleStage; dsimp only
    rw [← i2, ← i3]; exact this
theorem fullHold_rel {start : Start} {g h : Pair} {a b : State} {r r' : Row} {q : Pair} {f ac}
    (hs : SS g h a b) (hr : (∃ p q d, r' = {r with pre := p, post := q, deficits := d}) ∧ shiftPair g h r.pre r'.pre) (ha : le q a.remaining) (hb : le q b.remaining) :
    SS g h (fullHold start a r q f ac).state (fullHold start b r' q f ac).state ∧
      (fullHold start a r q f ac).ending = (fullHold start b r' q f ac).ending := by
  obtain ⟨⟨p1, q1, d1, rfl⟩, h3⟩ := hr
  unfold fullHold; dsimp only
  split
  · exact publish_rel hs ⟨⟨_, _, rfl⟩, h3⟩
  · split
    · exact ⟨hs, rfl⟩
    · exact settleStage_rel hs ⟨⟨_, _, rfl⟩, h3⟩ ha hb
theorem settleStage_spent {start : Start} {s : State} {r : Row} {q : Pair} {e : Effect} : (settleStage s r q e start).state.spent = plus s.spent q := by
  have key : ∀ (row : Row) (n : Option VName) (l : Locus) (s : State),
    let t := settle q s
    let t' := if isSelected start l then {t with sample := some ⟨q,t.remaining⟩} else t
    (match hook start l .commit with
      | some cause => publishStop t' row (.host .commit cause)
      | none => (⟨{t' with log := t'.log ++ [LogLine.event row]},.paid t'.paid n⟩ : QResult)).state.spent = plus s.spent q := by
    intro row n l s t t'
    have e2 : t'.spent = plus s.spent q := by simp only [t', t]; split <;> rfl
    split <;> exact e2
  cases e with
  | select n => exact key _ _ _ _
  | bind n => exact key _ _ _ _
  | form k => exact (key _ _ _ _).trans (by show plus (intern k s).2.2.spent q = _; rw [(intern_same k s).2])
/-- a funded event is paid in full, or ends without paying an ordinal out -/
theorem fullHold_done {start : Start} {s : State} {r : Row} {q : Pair} {f g} :
    (∀ o n, (fullHold start s r q f g).ending ≠ .paid o n) ∨ (fullHold start s r q f g).state.spent = plus s.spent q := by
  unfold fullHold; dsimp only; split
  · exact .inl (by intro o n; simp [publishStop])
  · split
    · exact .inl (by intro o n; simp)
    · exact .inr settleStage_spent
theorem short {h : Pair} {b : State} {A : QResult} {sp q : Pair} (hb : plus b.remaining sp = h) (hq : ¬ le q b.remaining)
    (hd : (∀ o n, A.ending ≠ .paid o n) ∨ A.state.spent = plus sp q) : (∀ o n, A.ending ≠ .paid o n) ∨ ¬ le A.state.spent h := by
  refine hd.imp id fun e => ?_
  subst hb; rw [e]; simp only [le, plus] at *; omega
theorem notle {g h r r' s q : Pair} (h1 : plus r s = g) (h2 : plus r' s = h) (a : le q r) (b : ¬ le q r') : ¬ le g h := by
  subst h1; subst h2; simp only [le, plus] at *; omega

theorem priceEvent_rel {start : Start} {g h : Pair} {a b : State} {r r' : Row} {p : Spec}
    (hs : SS g h a b) (hr : RR g h r r') :
    QR h g a b (priceEvent start a r p) (priceEvent start b r' p) := by
  have hsp : b.spent = a.spent := by obtain ⟨⟨_, _, _, rfl⟩, _⟩ := hs; rfl
  have rb := hs.rb; rw [hsp] at rb
  have ra := hs.ra
  obtain ⟨⟨p1, q1, rfl⟩, h3⟩ := hr
  unfold priceEvent; dsimp only
  cases p.tariff with
  | known q pc =>
    dsimp only
    by_cases c1 : 0 < (minus q a.remaining).w
    · rw [if_pos c1]; exact .inr (.inl ⟨⟨_, rfl, rfl⟩, ⟨_, rfl⟩, rfl⟩)
    by_cases c2 : 0 < (minus q a.remaining).c
    · rw [if_neg c1, if_pos c2]; exact .inr (.inl ⟨⟨_, rfl, rfl⟩, ⟨_, rfl⟩, rfl⟩)
    rw [if_neg c1, if_neg c2]
    have ha : le q a.remaining := by simp only [minus, le] at *; omega
    by_cases d1 : 0 < (minus q b.remaining).w
    · have hb : ¬ le q b.remaining := by simp only [minus, le] at *; omega
      rw [if_pos d1]; exact .inr (.inr ⟨⟨⟨_, rfl, rfl⟩, ⟨_, rfl⟩, rfl⟩, notle ra rb ha hb, short rb hb fullHold_done⟩)
    by_cases d2 : 0 < (minus q b.remaining).c
    · have hb : ¬ le q b.remaining := by simp only [minus, le] at *; omega
      rw [if_neg d1, if_pos d2]; exact .inr (.inr ⟨⟨⟨_, rfl, rfl⟩, ⟨_, rfl⟩, rfl⟩, notle ra rb ha hb, short rb hb fullHold_done⟩)
    rw [if_neg d1, if_neg d2]
    have hb : le q b.remaining := by simp only [minus, le] at *; omega
    exact .inl (fullHold_rel hs ⟨⟨p1, q1, _, rfl⟩, h3⟩ ha hb)
  | sized w lo hi shape term =>
    dsimp only
    by_cases c1 : 0 < w - a.remaining.w
    · rw [if_pos c1]; exact .inr (.inl ⟨⟨_, rfl, rfl⟩, ⟨_, rfl⟩, rfl⟩)
    rw [if_neg c1]
    have done : ∀ (f : QResult → Prop) (A : QResult), f A → f A := fun _ _ => id
    by_cases d1 : 0 < w - b.remaining.w
    · rw [if_pos d1]
      split
      · split
        · exact .inr (.inl ⟨⟨_, rfl, rfl⟩, ⟨_, rfl⟩, rfl⟩)
        · next n _ c2 =>
          have ha : le ⟨w, bits n⟩ a.remaining := by simp only [le]; omega
          have hb : ¬ le ⟨w, bits n⟩ b.remaining := by simp only [le]; omega
          exact .inr (.inr ⟨⟨⟨_, rfl, rfl⟩, ⟨_, rfl⟩, rfl⟩, notle ra rb ha hb, short rb hb fullHold_done⟩)
      · refine .inr (.inr ⟨⟨⟨_, rfl, rfl⟩, ⟨_, rfl⟩, rfl⟩, ?_, .inl (by intro o n; simp)⟩)
        have ha : le ⟨w, 0⟩ a.remaining := by simp only [le]; omega
        have hb : ¬ le ⟨w, 0⟩ b.remaining := by simp only [le]; omega
        exact notle ra rb ha hb
    rw [if_neg d1]
    split
    · next n _ =>
      by_cases c2 : a.remaining.c < bits n
      · rw [if_pos c2]; exact .inr (.inl ⟨⟨_, rfl, rfl⟩, ⟨_, rfl⟩, rfl⟩)
      have ha : le ⟨w, bits n⟩ a.remaining := by simp only [le]; omega
      by_cases d2 : b.remaining.c < bits n
      · have hb : ¬ le ⟨w, bits n⟩ b.remaining := by simp only [le]; omega
        rw [if_neg c2, if_pos d2]
        exact .inr (.inr ⟨⟨⟨_, rfl, rfl⟩, ⟨_, rfl⟩, rfl⟩, notle ra rb ha hb, short rb hb fullHold_done⟩)
      have hb : le ⟨w, bits n⟩ b.remaining := by simp only [le]; omega
      rw [if_neg c2, if_neg d2]
      exact .inl (fullHold_rel hs ⟨⟨p1, q1, _, rfl⟩, h3⟩ ha hb)
    · exact .inl ⟨hs, rfl⟩

theorem cond_rel {C : Prop} [Decidable C] {h g : Pair} {A B : State} {x y x' y' : QResult} (h1 : C → QR h g A B x x') (h2 : ¬ C → QR h g A B y y') :
    QR h g A B (if C then x else y) (if C then x' else y') := by
  by_cases c : C
  · rw [if_pos c, if_pos c]; exact h1 c
  · rw [if_neg c, if_neg c]; exact h2 c
theorem Q_rel {start : Start} {g h : Pair} {m n : Machine} {c : Context} {site : Site} {p : Spec}
    (hs : SS g h m.st n.st) (hk : m.stack = n.stack) :
    QR h g m.st n.st (Q start m c site p) (Q start n c site p) := by
  cases m with | mk a mc ms => cases n with | mk b nc ns =>
  dsimp only at hs hk; subst hk
  obtain ⟨⟨rm, lo, sp, rfl⟩, ia, ra, rb, lg, sm⟩ := hs
  have h3 := shift_of ra rb
  unfold Q; dsimp only [siteVisit]
  have hs' : SS g h {a with visits := (siteVisit ⟨c.defId,site⟩ a).2.visits}
      {a with initial := h, remaining := rm, log := lo, sample := sp, visits := (siteVisit ⟨c.defId,site⟩ a).2.visits} :=
    ⟨⟨_, _, _, rfl⟩, ia, ra, rb, lg, sm⟩
  split
  · exact .inl (publish_rel hs' ⟨⟨_, _, rfl⟩, h3⟩)
  · split
    · refine cond_rel (fun _ => ?_) (fun _ => ?_)
      · exact .inl ⟨hs', rfl⟩
      · exact priceEvent_rel ⟨⟨_, _, _, rfl⟩, ia, ra, rb, lg, sm⟩ ⟨⟨_, _, rfl⟩, h3⟩
    · exact priceEvent_rel hs' ⟨⟨_, _, rfl⟩, h3⟩

structure MS (g h : Pair) (m n : Machine) : Prop where
  st : SS g h m.st n.st
  ctrl : m.ctrl = n.ctrl
  stack : m.stack = n.stack
/-- this machine has just stopped for an allowance: one row was added, the sample is as before -/
def Cut (before after : Machine) : Prop :=
  (∃ t, after.ctrl = .cut t ∧ allow t.reason = true) ∧ (∃ x, after.st.log = before.st.log ++ [x]) ∧ after.st.sample = before.st.sample
def SR (g h : Pair) (m n m' n' : Machine) : Prop :=
  MS g h m' n' ∨ Cut m m' ∨
  (Cut n n' ∧ ¬ le g h ∧ ((final m'.ctrl = true ∧ ∀ v, m'.ctrl ≠ .returned v) ∨ ¬ le m'.st.spent h))

theorem afterQ_rel {g h : Pair} {m n : Machine} {qa qb : QResult} {k k' : Nat → Option VName → Control × List Frame × State}
    (hk : m.stack = n.stack) (hq : QR h g m.st n.st qa qb)
    (hkk : ∀ o v, SS g h qa.state qb.state → (k o v).1 = (k' o v).1 ∧ (k o v).2.1 = (k' o v).2.1 ∧ SS g h (k o v).2.2 (k' o v).2.2)
    (hsp : ∀ o v, (k o v).2.2.spent = qa.state.spent) :
    SR g h m n (afterQ m qa k) (afterQ n qb k') := by
  rcases hq with ⟨h1, h2⟩ | ⟨⟨t, h1, h2⟩, h3, h4⟩ | ⟨⟨⟨t, h1, h2⟩, h3, h4⟩, h5, h6⟩
  · refine .inl ?_
    unfold afterQ; rw [← h2]
    split
    · exact ⟨h1, rfl, hk⟩
    · exact ⟨h1, rfl, hk⟩
    · next o v _ => exact ⟨(hkk o v h1).2.2, (hkk o v h1).1, (hkk o v h1).2.1⟩
  · refine .inr (.inl ?_)
    unfold afterQ; rw [h1]; exact ⟨⟨t, rfl, h2⟩, h3, h4⟩
  · refine .inr (.inr ⟨?_, h5, ?_⟩)
    · unfold afterQ; rw [h1]; exact ⟨⟨t, rfl, h2⟩, h3, h4⟩
    · unfold afterQ; split
      · exact .inl ⟨rfl, by intro v; simp⟩
      · exact .inl ⟨rfl, by intro v; simp⟩
      · next o v e => exact .inr (by rw [hsp]; exact h6.resolve_left fun f => f o v e)

theorem selected_rel {start : Start} {g h : Pair} {m n : Machine} {c site p} (hm : MS g h m n) :
    SR g h m n (selectedResult m (Q start m c site p)) (selectedResult n (Q start n c site p)) :=
  afterQ_rel hm.stack (Q_rel hm.st hm.stack) (fun _ _ e => ⟨rfl, hm.stack, e⟩) (fun _ _ => rfl)

/-- one step of both runs -/
theorem next_rel (start : Start) {g h : Pair} {m n : Machine} (hm : MS g h m n) : SR g h m n (next start m) (next start n) := by
  have hst := hm.st
  have same : ∀ ctl stk, SR g h m n {m with ctrl := ctl, stack := stk} {n with ctrl := ctl, stack := stk} := fun _ _ => .inl ⟨hst, rfl, rfl⟩
  cases m with | mk a mc ms => cases n with | mk b nc ns =>
  obtain ⟨_, hc, hk⟩ := hm
  dsimp only at hc hk hst; subst hc; subst hk
  have hm : MS g h ⟨a, mc, ms⟩ ⟨b, mc, ms⟩ := ⟨hst, rfl, rfl⟩
  have read : ∀ c site k s v, SR g h ⟨a, mc, ms⟩ ⟨b, mc, ms⟩ (readRule start ⟨a, mc, ms⟩ c site k s v) (readRule start ⟨b, mc, ms⟩ c site k s v) := by
    intro c site k s v; unfold readRule; split
    · exact same _ _
    · exact selected_rel hm
  have arg : ∀ c site k l, SR g h ⟨a, mc, ms⟩ ⟨b, mc, ms⟩ (args ⟨a, mc, ms⟩ c site k l) (args ⟨b, mc, ms⟩ c site k l) := by
    intro c site k l; unfold args; split <;> exact same _ _
  unfold next; dsimp only
  cases mc with
  | entry =>
    dsimp only; unfold entry; split
    · split
      · exact afterQ_rel rfl (Q_rel hst rfl) (fun _ _ e => ⟨rfl, rfl, e⟩) (fun _ _ => rfl)
      · exact same _ _
    · exact same _ _
  | ret v =>
    dsimp only; unfold returnTo; dsimp only; split
    · exact same _ _
    · split
      · split <;> exact same _ _
      · obtain ⟨⟨rm, lo, sp, rfl⟩, ia, ra, rb, lg, sm⟩ := hst
        exact .inl ⟨⟨⟨_, _, _, rfl⟩, ia, ra, rb, lg.snoc ⟨rfl, shift_of ra rb, trivial⟩, sm⟩, rfl, rfl⟩
      · exact same _ _
      · exact same _ _
  | ready c site k xs =>
    dsimp only; unfold applyOp; split
    · unfold call; split
      · exact same _ _
      · split
        · refine afterQ_rel rfl (Q_rel hst rfl) (fun o _ e => ?_) (fun _ _ => rfl)
          generalize (Q start ⟨a, _, ms⟩ c site _).state = A at *
          generalize (Q start ⟨b, _, ms⟩ c site _).state = B at *
          obtain ⟨⟨rm, lo, sp, rfl⟩, ia, ra, rb, lg, sm⟩ := e
          exact ⟨rfl, rfl, ⟨⟨_, _, _, rfl⟩, ia, ra, rb, lg, sm⟩⟩
        · exact same _ _
    · have hv : valueKeys b xs = valueKeys a xs := by obtain ⟨⟨_, _, _, rfl⟩, _⟩ := hst; rfl
      dsimp only; rw [hv]; split
      · exact same _ _
      · split
        · exact same _ _
        · exact selected_rel hm
  | eval c site =>
    dsimp only; split
    · exact same _ _
    · split <;> first | exact read _ _ _ _ _ | exact arg _ _ _ _ | exact same _ _
  | cut t => exact same _ _
  | returned v => exact same _ _
  | preEntry g => exact same _ _
  | outside r => exact same _ _

theorem runs_grant {s : Start} {k : Pair} {m n : Machine} (r : Runs s m n) : Runs {s with grant := k} m n := by
  induction r with
  | halt m h => exact .halt m h
  | advance m n h _ ih => exact .advance m n h (by rw [next_grant]; exact ih)

theorem initial_rel (s : Start) (k : Pair) : MS s.grant k (initialMachine s) (initialMachine {s with grant := k}) :=
  ⟨⟨⟨k, [], none, rfl⟩, rfl, by simp [initialMachine, initialState, plus, zero], by simp [initialMachine, initialState, plus, zero],
    ⟨rfl, trivial⟩, trivial⟩, rfl, rfl⟩

theorem sample_get {g h : Pair} {a b : State} (hs : SS g h a b) :
    (a.sample.getD ⟨zero,a.remaining⟩).debit = (b.sample.getD ⟨zero,b.remaining⟩).debit ∧
    shiftPair g h (a.sample.getD ⟨zero,a.remaining⟩).available (b.sample.getD ⟨zero,b.remaining⟩).available := by
  obtain ⟨⟨rm, lo, sp, rfl⟩, ia, ra, rb, lg, sm⟩ := hs
  have h3 := shift_of ra rb
  revert sm; dsimp only; cases a.sample <;> cases sp <;> simp only [SampRel, Option.getD] <;> intro sm
  · exact ⟨trivial, h3⟩
  · exact sm.elim
  · exact sm.elim
  · exact sm

theorem same_trace {g h : Pair} {m n : Machine} (hm : MS g h m n) (hr : ∃ v, m.ctrl = .returned v) : SameReturningTrace m n := by
  obtain ⟨hs, hc, _⟩ := hm
  obtain ⟨v, hv⟩ := hr
  have hsm := sample_get hs
  have h3 : shiftPair g h m.st.remaining n.st.remaining := by
    have rb := hs.rb; have ra := hs.ra
    obtain ⟨⟨_, _, _, e⟩, _⟩ := hs; rw [e] at rb ⊢; exact shift_of ra rb
  have ib : n.st.initial = h := by obtain ⟨⟨_, _, _, e⟩, _⟩ := hs; rw [e]
  have ia := hs.ia; have lg := hs.lg
  unfold SameReturningTrace sampleFor; rw [ia, ib]
  refine ⟨⟨v, v, hv, by rw [← hc]; exact hv, rfl⟩, ?_⟩
  obtain ⟨⟨_, _, _, e⟩, _⟩ := hs
  refine ⟨by rw [e], by rw [e], by rw [e], by rw [e], by rw [e], by rw [e], by rw [e], lg.1, lg.2, h3, hsm⟩

/-- the replay, in the small -/
theorem replay (s : Start) {g h : Pair} {m z : Machine} (r : Runs s m z) : ∀ {n}, MS g h m n → (∃ v, z.ctrl = .returned v) →
    le z.st.spent h → ∃ z', Runs s n z' ∧ MS g h z z' := by
  induction r with
  | halt m hf => intro n hm _ _; exact ⟨n, .halt n (by rw [← hm.ctrl]; exact hf), hm⟩
  | advance m z hf r ih =>
    intro n hm hv hsp
    obtain ⟨v, hv'⟩ := hv
    have halted : ∀ x, final x.ctrl = true → Runs s x z → z = x := fun x hx rx => runs_unique s rx (.halt x hx)
    rcases next_rel s hm with h1 | h1 | h1
    · obtain ⟨z', rz, hz⟩ := ih h1 ⟨v, hv'⟩ hsp
      exact ⟨z', .advance n z' (by rw [← hm.ctrl]; exact hf) rz, hz⟩
    · obtain ⟨⟨t, ht, _⟩, _⟩ := h1
      have := halted _ (by rw [ht]; rfl) r
      rw [← this, hv'] at ht; cases ht
    · obtain ⟨_, _, h2⟩ := h1
      rcases h2 with ⟨h3, h4⟩ | h3
      · have := halted _ h3 r
        rw [this] at hv'; exact (h4 v hv').elim
      · have g1 := (runs_grow r).2
        exact (h3 ⟨Nat.le_trans g1.1 hsp.1, Nat.le_trans g1.2 hsp.2⟩).elim

/-- Core 738-742, for every start, with no admission premise. -/
theorem sufficientGrant (s : Start) : SufficientGrant s := by
  intro z r hv k hw hc
  obtain ⟨z', rz, hz⟩ := replay s r (initial_rel s k) hv ⟨hw, hc⟩
  exact ⟨z', runs_grant rz, same_trace hz hv⟩
end Two
end LoomTrial
