import Borrow
import LoomE4.Names.Old
borrow "E3/LoomE3/Names/Translate.lean" until Trans.add

/-- The translation of one formation, with the old name of the value formed. The events are not touched. -/
def Trans.form (T : Trans) (key : Key) (a : Name) : Name × Trans :=
  let r := oldRule.form T.table (key.rename T.name)
  (r.1, ⟨r.2, match a with | .formed k => (k, r.1) :: T.map | .doc _ => T.map, T.events⟩)

/-- The translation of one more event. A division is three formations, one after the other. -/
def Trans.add (T : Trans) (x : NEvent) : Trans :=
  let ops := x.operands.map T.name
  match x.act with
  | .formed key a =>
    let r := T.form key a
    ⟨r.2.table, r.2.map, ⟨x.base, ops, .formed (key.rename T.name) r.1⟩ :: T.events⟩
  | .divided q r a b c =>
    let u := T.form (.nat q) a
    let v := u.2.form (.nat r) b
    let w := v.2.form (.tuple [a, b]) c
    ⟨w.2.table, w.2.map, ⟨x.base, ops, .divided q r u.1 v.1 w.1⟩ :: T.events⟩
  | .chose a => ⟨T.table, T.map, ⟨x.base, ops, .chose (T.name a)⟩ :: T.events⟩
  | .entered => ⟨T.table, T.map, ⟨x.base, ops, .entered⟩ :: T.events⟩

borrow "E3/LoomE3/Names/Translate.lean" from back until Act.rename

def Act.rename (f : Name → Name) : Act → Act
  | .formed k a => .formed (k.rename f) (f a)
  | .divided q r a b c => .divided q r (f a) (f b) (f c)
  | .chose a => .chose (f a)
  | .entered => .entered

def Effect.rename (f : Name → Name) : Effect → Effect
  | .go a c => .go (a.rename f) (c.rename f)
  | .form w => .form (w.rename f)
  | .divide q r => .divide q r

borrow "E3/LoomE3/Names/Translate.lean" from NPlan.rename until primEffect_rename

theorem primEffect_rename (op : PrimOp) (x y : NValue) :
    primEffect D op (x.rename f) (y.rename f) = (primEffect D op x y).rename f := by
  cases op <;> cases x <;> cases y <;> try
    simp [primEffect, NValue.rename, choose_rename, dress_rename hf, form_rename, Shape.rename]
  split
  · simp [form_rename, Shape.rename, Catalogue.zero, dress_rename hf, NValue.rename]
  · rfl

borrow "E3/LoomE3/Names/Translate.lean" from lengthEffect_rename until add_plain

theorem add_plain {T : Trans} {x : NEvent} (h : x.act.made = []) : (T.add x).name = T.name := by
  unfold Trans.add
  split <;> first | rfl | (rename_i hx; rw [hx] at h; cases h)

/-- After a formation the name of every value that was there is translated as before. -/
theorem add_formed_below {T : Trans} {b : Event} {ops : List Name} {key : Key} {n : Nat}
    {a : Name} (h : Below n a) : (T.add ⟨b, ops, .formed key (.formed n)⟩).name a = T.name a := by
  cases a with
  | doc d => rfl
  | formed k =>
    have : k ≠ n := by have := h k rfl; omega
    simp [Trans.add, Trans.form, Trans.name, List.lookup_cons, beq_eq_false_iff_ne.2 this]

theorem stack_rename_congr {f g : Name → Name} {q : Name → Prop} {k : List NFrame} (hk : ∀ f ∈ k, f.OK D (Among q))
    (h : ∀ a, q a → f a = g a) : k.map (NFrame.rename f) = k.map (NFrame.rename g) :=
  List.map_congr_left fun fr hfr => NFrame.rename_congr fun v hv a ha => h a ((hk fr hfr).1 v hv a ha)

/-- Committing under the earlier rule what the translation gives is the translation of the commit. -/
theorem commit_toOld {T : Trans} {n : Nat} {e : Effect} (b : Event) (ops : List Name)
    (hg : ∀ a c, e = .go a c → a.made = [])
    (he : e.OK D (Among (Below n))) {k : List NFrame} (hk : ∀ f ∈ k, f.OK D (Among (Below n))) :
    let r := e.commit newRule n
    let T' := T.add ⟨b, ops, r.1⟩
    let r' := (e.rename T.name).commit oldRule T.table
    r'.2.1 = r.2.1.rename T'.name ∧ r'.2.2 = T'.table ∧
      T'.events = ⟨b, ops.map T.name, r'.1⟩ :: T.events ∧
      k.map (NFrame.rename T.name) = k.map (NFrame.rename T'.name) := by
  cases e with
  | go a c =>
    have hn : ∀ i, (T.add ⟨b, ops, a⟩).name i = T.name i := fun i => by rw [add_plain (hg a c rfl)]
    have hn' : (T.add ⟨b, ops, a⟩).name = T.name := funext hn
    refine ⟨?_, ?_, ?_, ?_⟩
    · simp [Effect.commit, Effect.rename, hn']
    · cases a with
      | formed k x | divided q r a b c' => cases hg _ c rfl
      | _ => simp [Effect.commit, Effect.rename, Trans.add]
    · cases a with
      | formed k x | divided q r a b c' => cases hg _ c rfl
      | _ => simp [Effect.commit, Effect.rename, Trans.add, Act.rename]
    · simp [Effect.commit, hn']
  | form w =>
    have hb : ∀ a, Below n a → (T.add ⟨b, ops, .formed w.key (.formed n)⟩).name a = T.name a :=
      fun a h => add_formed_below h
    refine ⟨?_, ?_, ?_, ?_⟩
    · have hw : w.rename (T.add ⟨b, ops, .formed w.key (.formed n)⟩).name = w.rename T.name := by
        cases w with
        | nat m => rfl
        | tuple vs =>
          simp only [Shape.rename]
          rw [map_rename_congr (vs := vs) fun v hv a ha => hb a (he v hv a ha)]
        | case c j v =>
          simp only [Shape.rename]
          rw [NValue.rename_congr v fun a ha => hb a (he v (by simp [Shape.children]) a ha)]
      simp only [Effect.commit, Effect.rename, newRule, NControl.rename, Shape.named_rename, hw]
      simp [Trans.add, Trans.form, Trans.name, Shape.key_rename]
    · simp [Effect.commit, Effect.rename, newRule, Trans.add, Trans.form, Shape.key_rename]
    · simp [Effect.commit, Effect.rename, newRule, Trans.add, Trans.form, Shape.key_rename]
    · exact stack_rename_congr hk fun a ha => (hb a ha).symm
  | divide q r =>
    -- the three numbers differ, so each keeps the old name that it got
    have n1 : (n == n + 1) = false := by simp
    have n2 : (n == n + 1 + 1) = false := beq_eq_false_iff_ne.2 (by omega)
    have n3 : (n + 1 == n + 1 + 1) = false := by simp
    have hb : ∀ a, Below n a →
        (T.add ⟨b, ops, .divided q r (.formed n) (.formed (n + 1)) (.formed (n + 1 + 1))⟩).name a = T.name a := by
      intro a h
      cases a with
      | doc d => rfl
      | formed k =>
        have h := h k rfl
        have k1 : (k == n) = false := beq_eq_false_iff_ne.2 (by omega)
        have k2 : (k == n + 1) = false := beq_eq_false_iff_ne.2 (by omega)
        have k3 : (k == n + 1 + 1) = false := beq_eq_false_iff_ne.2 (by omega)
        simp [Trans.add, Trans.form, Trans.name, List.lookup_cons, k1, k2, k3]
    refine ⟨?_, ?_, ?_, ?_⟩
    · simp [Effect.commit, Effect.rename, newRule, NControl.rename, NValue.rename, renameAll, Trans.add, Trans.form, Trans.name, Key.rename,
        List.lookup_cons, n1, n2, n3]
    · simp [Effect.commit, Effect.rename, newRule, Trans.add, Trans.form, Trans.name, Key.rename, List.lookup_cons, n1]
    · simp [Effect.commit, Effect.rename, newRule, Trans.add, Trans.form, Trans.name, Key.rename, List.lookup_cons, n1]
    · exact stack_rename_congr hk fun a ha => (hb a ha).symm

theorem pay_toOld {σ : Schedule} {s : Site} {q : Quote} {ops : List Name} {e : Effect} {k : List NFrame}
    {b : Pair} {t : List NEvent} {n : Nat} (hg : ∀ a c, e = .go a c → a.made = [])
    (he : e.OK D (Among (Below n))) (hk : ∀ f ∈ k, f.OK D (Among (Below n))) :
    npay oldRule σ s q (ops.map (back D t).name) (e.rename (back D t).name)
      (k.map (NFrame.rename (back D t).name)) b (back D t).events (back D t).table =
    (npay newRule σ s q ops e k b t n).toOld D := by
  unfold npay
  simp only [back_base]
  obtain ⟨h1, h2, h3, h4⟩ := commit_toOld (T := back D t)
    ⟨s, visitOf s (t.map NEvent.base), q.row, q.work, q.cons⟩ ops hg he hk
  cases σ <;> (repeat' split) <;>
    simp_all [NNext.toOld, NOutcome.toOld, NConfig.toOld, NEnd.rename, back]

borrow "E3/LoomE3/Names/Translate.lean" from step_toOld
