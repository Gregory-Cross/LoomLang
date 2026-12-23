import LoomE3.Names.Theorem
/-
Names are good references. Under both rules one name never stands on two different values, so a state
written with names alone, beside a store that says once what each name denotes, loses nothing. Under the
rule of today the converse holds too: equal contents have equal names. Under the decided rule it does not.
-/
namespace LoomE3.Names

abbrev Log := List (Key × Name)

/-- One name has one key. -/
def OneKey (L : Log) : Prop := ∀ k k' a, (k, a) ∈ L → (k', a) ∈ L → k = k'
/-- One key has one name. -/
def OneName (L : Log) : Prop := ∀ k a a', (k, a) ∈ L → (k, a') ∈ L → a = a'

mutual
/-- Every node of the value stands in L with its key. -/
def NValue.In (L : Log) : NValue → Prop
  | .nat a n => (.nat n, a) ∈ L
  | .tuple a vs => (.tuple (vs.map NValue.name), a) ∈ L ∧ InAll L vs
  | .case a c j v => (.case c j v.name, a) ∈ L ∧ v.In L
def InAll (L : Log) : List NValue → Prop
  | [] => True
  | v :: vs => v.In L ∧ InAll L vs
end

theorem inAll_iff {L : Log} {vs : List NValue} : InAll L vs ↔ ∀ v ∈ vs, v.In L := by
  induction vs with
  | nil => simp [InAll]
  | cons v vs ih => simp [InAll, ih]

theorem NValue.In.top {L : Log} {v : NValue} (h : v.In L) : ∃ k, (k, v.name) ∈ L := by
  cases v <;> simp only [NValue.In] at h
  · exact ⟨_, h⟩
  · exact ⟨_, h.1⟩
  · exact ⟨_, h.1⟩

mutual
theorem NValue.In.mono {L M : Log} (h : ∀ x ∈ L, x ∈ M) : (v : NValue) → v.In L → v.In M
  | .nat _ _, hv => by simp only [NValue.In] at *; exact h _ hv
  | .tuple _ vs, hv => by simp only [NValue.In] at *; exact ⟨h _ hv.1, InAll.mono h vs hv.2⟩
  | .case _ _ _ v, hv => by simp only [NValue.In] at *; exact ⟨h _ hv.1, NValue.In.mono h v hv.2⟩
theorem InAll.mono {L M : Log} (h : ∀ x ∈ L, x ∈ M) : (vs : List NValue) → InAll L vs → InAll M vs
  | [], _ => trivial
  | v :: vs, hv => ⟨NValue.In.mono h v hv.1, InAll.mono h vs hv.2⟩
end

mutual
/-- Equal names, equal values, at every depth. -/
theorem same_name {L : Log} (hL : OneKey L) : (v w : NValue) → v.In L → w.In L → v.name = w.name → v = w
  | .nat a n, w, hv, hw, h => by
      cases w <;> simp only [NValue.name, NValue.In] at * <;> subst h
      · have := hL _ _ _ hv hw; simp_all
      · have := hL _ _ _ hv hw.1; simp at this
      · have := hL _ _ _ hv hw.1; simp at this
  | .tuple a vs, w, hv, hw, h => by
      cases w <;> simp only [NValue.name, NValue.In] at * <;> subst h
      · have := hL _ _ _ hv.1 hw; simp at this
      · have := hL _ _ _ hv.1 hw.1
        simp only [Key.tuple.injEq] at this
        rw [same_names hL vs _ hv.2 hw.2 this]
      · have := hL _ _ _ hv.1 hw.1; simp at this
  | .case a c j v, w, hv, hw, h => by
      cases w <;> simp only [NValue.name, NValue.In] at * <;> subst h
      · have := hL _ _ _ hv.1 hw; simp at this
      · have := hL _ _ _ hv.1 hw.1; simp at this
      · have := hL _ _ _ hv.1 hw.1
        simp only [Key.case.injEq] at this
        obtain ⟨rfl, rfl, h⟩ := this
        rw [same_name hL v _ hv.2 hw.2 h]
theorem same_names {L : Log} (hL : OneKey L) : (vs ws : List NValue) → InAll L vs → InAll L ws →
    vs.map NValue.name = ws.map NValue.name → vs = ws
  | [], ws, _, _, h => by cases ws <;> simp at h; rfl
  | v :: vs, ws, hv, hw, h => by
      cases ws with
      | nil => simp at h
      | cons w ws =>
        simp only [List.map_cons, List.cons.injEq] at h
        rw [same_name hL v w hv.1 hw.1 h.1, same_names hL vs ws hv.2 hw.2 h.2]
end

mutual
/-- Where one key has one name: equal contents, equal values, names included. -/
theorem same_content {L : Log} (hL : OneName L) : (v w : NValue) → v.In L → w.In L → v.erase = w.erase → v = w
  | .nat a n, w, hv, hw, h => by
      cases w <;> simp [NValue.erase] at h; subst h
      simp only [NValue.In] at *; rw [hL _ _ _ hv hw]
  | .tuple a vs, w, hv, hw, h => by
      cases w <;> simp [NValue.erase] at h
      simp only [NValue.In] at *
      have := same_contents hL vs _ hv.2 hw.2 h; subst this
      rw [hL _ _ _ hv.1 hw.1]
  | .case a c j v, w, hv, hw, h => by
      cases w <;> simp [NValue.erase] at h
      obtain ⟨rfl, rfl, h⟩ := h
      simp only [NValue.In] at *
      have := same_content hL v _ hv.2 hw.2 h; subst this
      rw [hL _ _ _ hv.1 hw.1]
theorem same_contents {L : Log} (hL : OneName L) : (vs ws : List NValue) → InAll L vs → InAll L ws →
    eraseAll vs = eraseAll ws → vs = ws
  | [], ws, _, _, h => by cases ws <;> simp [eraseAll] at h; rfl
  | v :: vs, ws, hv, hw, h => by
      cases ws with
      | nil => simp [eraseAll] at h
      | cons w ws =>
        simp only [eraseAll, List.cons.injEq] at h
        rw [same_content hL v w hv.1 hw.1 h.1, same_contents hL vs ws hv.2 hw.2 h.2]
end

/-! ## The condition on the names of the document -/

/-- The names of the document are in order: one name for one content, and every value that the run starts
with, reads or falls back on is installed with all its parts. The page demands it of a document.
SOURCE compiler/m2/editions/E3/EDITION.md: "Require all references, acyclicity and unique content even off root." -/
structure Good (D : Catalogue) (P : Program) (x : Value) : Prop where
  oneKey : OneKey D.table.keys
  oneName : OneName D.table.keys
  literals : ∀ v ∈ programLits P, (D.dress v).In D.table.keys
  input : (D.dress x).In D.table.keys
  empty : (D.dress .empty).In D.table.keys
  none : (D.dress .none).In D.table.keys

mutual
def inB (L : Log) : NValue → Bool
  | .nat a n => decide ((Key.nat n, a) ∈ L)
  | .tuple a vs => decide ((Key.tuple (vs.map NValue.name), a) ∈ L) && inAllB L vs
  | .case a c j v => decide ((Key.case c j v.name, a) ∈ L) && inB L v
def inAllB (L : Log) : List NValue → Bool
  | [] => true
  | v :: vs => inB L v && inAllB L vs
end

mutual
theorem inB_iff (L : Log) : (v : NValue) → inB L v = true → v.In L
  | .nat _ _, h => by simpa [inB, NValue.In] using h
  | .tuple _ vs, h => by
      simp only [inB, Bool.and_eq_true, decide_eq_true_eq] at h; exact ⟨h.1, inAllB_iff L vs h.2⟩
  | .case _ _ _ v, h => by
      simp only [inB, Bool.and_eq_true, decide_eq_true_eq] at h; exact ⟨h.1, inB_iff L v h.2⟩
theorem inAllB_iff (L : Log) : (vs : List NValue) → inAllB L vs = true → InAll L vs
  | [], _ => trivial
  | v :: vs, h => by
      simp only [inAllB, Bool.and_eq_true] at h; exact ⟨inB_iff L v h.1, inAllB_iff L vs h.2⟩
end

/-- The condition as a finite check, which `e3names` makes for every document. -/
def Catalogue.good (D : Catalogue) (P : Program) (x : Value) : Bool :=
  let L := D.table.keys
  decide (L.map (·.2)).Nodup && decide (L.map (·.1)).Nodup &&
    (.empty :: .none :: x :: programLits P).all fun v => inB L (D.dress v)

theorem nodup_map_inj {α β : Type} {f : α → β} {l : List α} (h : (l.map f).Nodup) :
    ∀ x ∈ l, ∀ y ∈ l, f x = f y → x = y := by
  induction l with
  | nil => simp
  | cons a l ih =>
    simp only [List.map_cons, List.nodup_cons, List.mem_map, not_exists, not_and] at h
    intro x hx y hy hxy
    rcases List.mem_cons.1 hx with hx' | hx' <;> rcases List.mem_cons.1 hy with hy' | hy'
    · rw [hx', hy']
    · subst hx'; exact absurd hxy.symm (h.1 y hy')
    · subst hy'; exact absurd hxy (h.1 x hx')
    · exact ih h.2 x hx' y hy' hxy

theorem Catalogue.good_sound {D : Catalogue} {P : Program} {x : Value} (h : D.good P x = true) : Good D P x := by
  simp only [Catalogue.good, Bool.and_eq_true, decide_eq_true_eq, List.all_cons, List.all_eq_true] at h
  obtain ⟨⟨h1, h2⟩, h3, h4, h5, h6⟩ := h
  exact {
    oneKey := fun k k' a hk hk' => congrArg Prod.fst (nodup_map_inj h1 _ hk _ hk' rfl)
    oneName := fun k a a' ha ha' => congrArg Prod.snd (nodup_map_inj h2 _ ha _ ha' rfl)
    literals := fun v hv => inB_iff _ _ (h6 v hv)
    input := inB_iff _ _ h5, empty := inB_iff _ _ h3, none := inB_iff _ _ h4 }

/-! ## The invariant -/

/-- What was named so far: the values of the document, and every formation in the record. -/
def log (D : Catalogue) : List NEvent → Log
  | [] => D.table.keys
  | x :: t =>
    match x.act with
    | .formed k a _ => (k, a) :: log D t
    | _ => log D t

theorem table_doc {D : Catalogue} {k : Key} {a : Name} (h : (k, a) ∈ D.table.keys) : ∃ d, a = .doc d := by
  simp only [Catalogue.table, List.mem_map, Prod.mk.injEq] at h
  obtain ⟨v, _, _, rfl⟩ := h; exact ⟨_, rfl⟩

theorem in_closed {L : Log} (h1 : (D.dress .empty).In L) (h2 : (D.dress .none).In L) : Closed D (NValue.In L) where
  tuple := fun h v hv => inAll_iff.1 (by simp only [NValue.In] at h; exact h.2) v hv
  case := fun h => by simp only [NValue.In] at h; exact h.2
  empty := h1
  none := h2

theorem in_named {L : Log} {w : Shape} {a : Name} (h : (w.key, a) ∈ L) (hw : ∀ v ∈ w.children, v.In L) :
    (w.named a).In L := by
  cases w with
  | nat n => exact h
  | tuple vs => exact ⟨h, inAll_iff.2 hw⟩
  | case c j v => exact ⟨h, hw v (by simp [Shape.children])⟩

/-- The state of the new run: names are given once, and all that is held is in the log. -/
structure NewInv (D : Catalogue) (c : NConfig Nat) : Prop where
  doc : ∀ x ∈ D.table.keys, x ∈ log D c.trace
  oneKey : OneKey (log D c.trace)
  below : ∀ k a, (k, a) ∈ log D c.trace → Below c.names a
  held : c.OK D (NValue.In (log D c.trace))

/-- The state of the run of today: its table is a one-to-one map, and all that is held is in it. -/
structure OldInv (D : Catalogue) (c : NConfig Table) : Prop where
  doc : ∀ x ∈ D.table.keys, x ∈ c.names.keys
  oneKey : OneKey c.names.keys
  oneName : OneName c.names.keys
  below : ∀ k a, (k, a) ∈ c.names.keys → Below c.names.next a
  held : c.OK D (NValue.In c.names.keys)

theorem oneKey_cons {L : Log} {n : Nat} {k : Key} (h : OneKey L) (hb : ∀ k a, (k, a) ∈ L → Below n a) :
    OneKey ((k, .formed n) :: L) := by
  intro x y a hx hy
  have no : ∀ {z}, (z, Name.formed n) ∉ L := fun hz => Nat.lt_irrefl _ (hb _ _ hz n rfl)
  rcases List.mem_cons.1 hx with hx | hx <;> rcases List.mem_cons.1 hy with hy | hy
  · cases hx; cases hy; rfl
  · cases hx; exact absurd hy no
  · cases hy; exact absurd hx no
  · exact h _ _ _ hx hy

theorem below_cons {L : Log} {n : Nat} {k : Key} (hb : ∀ k a, (k, a) ∈ L → Below n a) :
    ∀ x a, (x, a) ∈ ((k, .formed n) :: L : Log) → Below (n + 1) a := by
  intro x a hx
  rcases List.mem_cons.1 hx with hx | hx
  · cases hx; intro m hm; cases hm; exact Nat.lt_succ_self _
  · exact below_mono (Nat.le_succ _) (hb _ _ hx)

theorem new_step {P : Program} {x : Value} {σ : Schedule} {c c' : NConfig Nat} (hD : Good D P x) (hc : NewInv D c)
    (h : nstep newRule D P σ c = .go c') : NewInv D c' := by
  have up : ∀ {v}, NValue.In D.table.keys v → v.In (log D c.trace) := fun h => NValue.In.mono hc.doc _ h
  have hok := plan_ok (P := P) (in_closed (up hD.empty) (up hD.none)) (fun v hv => up (hD.literals v hv)) hc.held.1 hc.held.2
  unfold nstep at h
  split at h
  · rename_i hp; rw [hp] at hok; cases h
    exact ⟨hc.doc, hc.oneKey, hc.below, hok⟩
  · rename_i s q ops e k hp
    rw [hp] at hok
    have := npay_go h; subst this
    cases e with
    | go a c1 =>
      have hl : ∀ b, log D (⟨b, ops, a⟩ :: c.trace) = log D c.trace := by
        intro b
        cases a with
        | formed k x i => exact absurd rfl (plan_go hp k x i)
        | _ => rfl
      constructor <;> simp only [Effect.commit, hl]
      · exact hc.doc
      · exact hc.oneKey
      · exact hc.below
      · unfold NConfig.OK; simp only [hl]; exact hok
    | form w =>
      have hm : ∀ x ∈ log D c.trace, x ∈ ((w.key, .formed c.names) :: log D c.trace : Log) :=
        fun x hx => List.mem_cons_of_mem _ hx
      constructor <;> simp only [Effect.commit, newRule, log]
      · exact fun x hx => hm x (hc.doc x hx)
      · exact oneKey_cons hc.oneKey hc.below
      · exact below_cons hc.below
      · refine ⟨⟨?_, by simp [NControl.lits]⟩, fun f hf => (hok.2 f hf).mono fun v => NValue.In.mono hm v⟩
        simp only [NControl.holders, List.mem_singleton]
        rintro v rfl
        exact in_named (List.mem_cons_self ..) fun v hv => NValue.In.mono hm v (hok.1 v hv)
  · cases h

theorem lookup_mem {L : Log} {k : Key} {a : Name} (h : L.lookup k = some a) : (k, a) ∈ L := by
  induction L with
  | nil => simp at h
  | cons x L ih =>
    obtain ⟨k', b⟩ := x
    rw [List.lookup_cons] at h
    split at h
    · rename_i hk; simp only [beq_iff_eq] at hk; cases h; subst hk; exact List.mem_cons_self ..
    · exact List.mem_cons_of_mem _ (ih h)

theorem lookup_not_mem {L : Log} {k : Key} (h : L.lookup k = none) : ∀ a, (k, a) ∉ L := by
  induction L with
  | nil => simp
  | cons x L ih =>
    obtain ⟨k', b⟩ := x
    rw [List.lookup_cons] at h
    split at h
    · simp at h
    · rename_i hk
      intro a ha
      rcases List.mem_cons.1 ha with ha | ha
      · cases ha; simp at hk
      · exact ih h a ha

theorem old_step {P : Program} {x : Value} {σ : Schedule} {c c' : NConfig Table} (hD : Good D P x) (hc : OldInv D c)
    (h : nstep oldRule D P σ c = .go c') : OldInv D c' := by
  have up : ∀ {v}, NValue.In D.table.keys v → v.In c.names.keys := fun h => NValue.In.mono hc.doc _ h
  have hok := plan_ok (P := P) (in_closed (up hD.empty) (up hD.none)) (fun v hv => up (hD.literals v hv)) hc.held.1 hc.held.2
  unfold nstep at h
  split at h
  · rename_i hp; rw [hp] at hok; cases h
    exact ⟨hc.doc, hc.oneKey, hc.oneName, hc.below, hok⟩
  · rename_i s q ops e k hp
    rw [hp] at hok
    have := npay_go h; subst this
    cases e with
    | go a c1 => exact ⟨hc.doc, hc.oneKey, hc.oneName, hc.below, hok⟩
    | form w =>
      cases hl : c.names.keys.lookup w.key with
      | some a =>
        constructor <;> simp only [Effect.commit, oldRule, hl]
        · exact hc.doc
        · exact hc.oneKey
        · exact hc.oneName
        · exact hc.below
        · refine ⟨⟨?_, by simp [NControl.lits]⟩, hok.2⟩
          simp only [NControl.holders, List.mem_singleton]
          rintro v rfl
          exact in_named (lookup_mem hl) hok.1
      | none =>
        have hm : ∀ x ∈ c.names.keys, x ∈ ((w.key, .formed c.names.next) :: c.names.keys : Log) :=
          fun x hx => List.mem_cons_of_mem _ hx
        constructor <;> simp only [Effect.commit, oldRule, hl]
        · exact fun x hx => hm x (hc.doc x hx)
        · exact oneKey_cons hc.oneKey hc.below
        · intro k a a' ha ha'
          rcases List.mem_cons.1 ha with ha | ha <;> rcases List.mem_cons.1 ha' with ha' | ha'
          · cases ha; cases ha'; rfl
          · cases ha; exact absurd ha' (lookup_not_mem hl _)
          · cases ha'; exact absurd ha (lookup_not_mem hl _)
          · exact hc.oneName _ _ _ ha ha'
        · exact below_cons hc.below
        · refine ⟨⟨?_, by simp [NControl.lits]⟩, fun f hf => (hok.2 f hf).mono fun v => NValue.In.mono hm v⟩
          simp only [NControl.holders, List.mem_singleton]
          rintro v rfl
          exact in_named (List.mem_cons_self ..) fun v hv => NValue.In.mono hm v (hok.1 v hv)
  · cases h

theorem after_keeps {S : Type} {R : Rule S} {P : Program} {σ : Schedule} {q : NConfig S → Prop}
    (hs : ∀ c c', q c → nstep R D P σ c = .go c' → q c') {n : Nat} {c c' : NConfig S} (hc : q c)
    (h : after R D P σ n c = some c') : q c' := by
  induction n generalizing c with
  | zero => cases h; exact hc
  | succ n ih =>
    simp only [after] at h
    split at h
    · rename_i hg; exact ih (hs _ _ hc hg) h
    · simp at h

/-- A name denotes one value, at any time under the decided rule. -/
theorem new_names_denote {P : Program} {x : Value} {σ : Schedule} {k : Pair} {n : Nat} {c : NConfig Nat} (hD : Good D P x)
    (h : after newRule D P σ n (nstart D 1 x k) = some c) :
    ∀ v ∈ c.holders, ∀ w ∈ c.holders, v.name = w.name → v = w := by
  have start : NewInv D (nstart D 1 x k) := {
    doc := fun _ h => h
    oneKey := hD.oneKey
    below := fun k a h => by obtain ⟨d, rfl⟩ := table_doc h; exact below_doc _ _
    held := ⟨⟨by simpa [nstart, NControl.holders, log] using hD.input, by simp [nstart, NControl.lits]⟩, by simp [nstart]⟩ }
  have hc := after_keeps (fun c c' h1 h2 => new_step hD h1 h2) start h
  exact fun v hv w hw => same_name hc.oneKey v w (hc.held.held v hv) (hc.held.held w hw)

/-- Under the rule of today a name denotes one value, and a value has one name: names are equal exactly
if the contents are. So the old rule in Lean is what the page describes. -/
theorem old_names_are_contents {P : Program} {x : Value} {σ : Schedule} {k : Pair} {n : Nat} {c : NConfig Table}
    (hD : Good D P x) (h : after oldRule D P σ n (nstart D D.table x k) = some c) :
    ∀ v ∈ c.holders, ∀ w ∈ c.holders, v.name = w.name ↔ v.erase = w.erase := by
  have start : OldInv D (nstart D D.table x k) := {
    doc := fun _ h => h
    oneKey := hD.oneKey
    oneName := hD.oneName
    below := fun k a h => by obtain ⟨d, rfl⟩ := table_doc h; exact below_doc _ _
    held := ⟨⟨by simpa [nstart, NControl.holders] using hD.input, by simp [nstart, NControl.lits]⟩, by simp [nstart]⟩ }
  have hc := after_keeps (fun c c' h1 h2 => old_step hD h1 h2) start h
  intro v hv w hw
  have h1 := hc.held.held v hv
  have h2 := hc.held.held w hw
  constructor
  · intro h; rw [same_name hc.oneKey v w h1 h2 h]
  · intro h; rw [same_content hc.oneName v w h1 h2 h]

end LoomE3.Names
