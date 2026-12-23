import LoomE3.Names.Memory
/-
The earlier rule for names, as far as the theorem of `Compare.lean` needs it. Editions 1 and 2 have this rule, and
edition 3 had it in its first pages. Edition 3 uses `newRule`; nothing outside this file, `Translate.lean` and
`Compare.lean` refers to the earlier rule, but for the program `e3run`, which prints it for comparison.
-/
namespace LoomE3.Names

/-- What the earlier rule keeps: the number of the next new name; every key that was ever named, so also those
of dead values; and for each formation, the latest first, the member `interned` of its record. -/
structure Table where
  next : Nat
  keys : List (Key × Name)
  interned : List Bool
deriving Repr

/-- The earlier rule.
SOURCE compiler/m2/editions/E3/EDITION.md: "In editions 1 and 2 equal contents have one name, so a formation may return a name that is already in use, and their member `interned` stays."
SOURCE compiler/m2/editions/E2/EDITION.md: "On a hit use the existing name and `interned=true`, consuming no ordinal. On a miss reserve the next ordinal privately, `interned=false`." -/
def oldRule : Rule Table where
  form T k :=
    match T.keys.lookup k with
    | some a => (a, { T with interned := true :: T.interned })
    | none => (.formed T.next, ⟨T.next + 1, (k, .formed T.next) :: T.keys, false :: T.interned⟩)

/-- What the earlier rule holds at entry: the counter 1 and the keys of the installed values. -/
def Catalogue.table (D : Catalogue) : Table := ⟨1, D.keys, []⟩

/-- The run of the earlier rule: an equal value formed again gets its old name back. -/
def oldRun (D : Catalogue) (P : Program) (σ : Schedule) (input : Value) (k : Pair) : NOutcome Table :=
  nrun oldRule D P σ (nstart D D.table input k)

theorem oldRun_erase (D P σ x k) : (oldRun D P σ x k).erase = outcome P σ x k := by
  rw [oldRun, run_erase, nstart_erase, outcome]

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

/-- The state of the run of the earlier rule: its table is a one-to-one map, and all that is held is in it. -/
structure OldInv (D : Catalogue) (c : NConfig Table) : Prop where
  doc : ∀ x ∈ D.keys, x ∈ c.names.keys
  oneKey : OneKey c.names.keys
  oneName : OneName c.names.keys
  below : ∀ k a, (k, a) ∈ c.names.keys → Below c.names.next a
  held : c.OK D (NValue.In c.names.keys)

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
  have up : ∀ {v}, NValue.In D.keys v → v.In c.names.keys := fun h => NValue.In.mono hc.doc _ h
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

/-- Under the earlier rule a name denotes one value, and a value has one name: names are equal exactly
if the contents are. So the earlier rule in Lean is what the sentences at `oldRule` describe. -/
theorem old_names_are_contents {P : Program} {x : Value} {σ : Schedule} {k : Pair} {n : Nat} {c : NConfig Table}
    (hD : Good D P x) (h : after oldRule D P σ n (nstart D D.table x k) = some c) :
    ∀ v ∈ c.holders, ∀ w ∈ c.holders, v.name = w.name ↔ v.erase = w.erase := by
  have start : OldInv D (nstart D D.table x k) := {
    doc := fun _ h => h
    oneKey := hD.oneKey
    oneName := hD.oneName
    below := fun k a h => by obtain ⟨d, rfl⟩ := keys_doc h; exact below_doc _ _
    held := ⟨⟨by simpa [nstart, NControl.holders, Catalogue.table] using hD.input, by simp [nstart, NControl.lits]⟩, by simp [nstart]⟩ }
  have hc := after_keeps (fun c c' h1 h2 => old_step hD h1 h2) start h
  intro v hv w hw
  have h1 := hc.held.held v hv
  have h2 := hc.held.held w hw
  constructor
  · intro h; rw [same_name hc.oneKey v w h1 h2 h]
  · intro h; rw [same_content hc.oneName v w h1 h2 h]

/-! ## The earlier rule has neither property -/

namespace Example

def at' (d o : String) : Site := ⟨d, o⟩
/-- 0, 4 and 5 are the naturals of the document. -/
def D : Catalogue := ⟨[(.nat 0, .zero), (.nat 4, .label "four"), (.nat 5, .label "five")]⟩
/-- main(x) = last(drop(tuple(x))), drop(y) = 0, last(z) = tuple(4). When the body of `last` begins, the
tuple formed first has no holder. -/
def P : Program := ⟨[], [
  ⟨"main", 1, .plain (.call (at' "main" "l") 2 [.call (at' "main" "d") 1 [.tup (at' "main" "t") [.loc (at' "main" "x") 0]]])⟩,
  ⟨"drop", 1, .plain (.lit (at' "drop" "z") (.nat 0))⟩,
  ⟨"last", 1, .plain (.tup (at' "last" "t") [.lit (at' "last" "four") (.nat 4)])⟩], 0⟩

/-- The state after n steps of the run of the earlier rule on the natural x. -/
def old (x n : Nat) : Option (NConfig Table) := after oldRule D P none n (nstart D D.table (.nat x) ⟨100, 100⟩)
def new (x n : Nat) : Option (NConfig Nat) := after newRule D P none n (nstart D 1 (.nat x) ⟨100, 100⟩)

/-- What a state holds, by names: enough to see whether a value is there. -/
def held {S : Type} (c : Option (NConfig S)) : List Name := (c.map fun c => namesAll c.holders).getD []

/-- The earlier rule brings a name back: `["formed",1]` is held after 11 steps, held by nothing after 17, and
held again after 23. Under the rule for names the second tuple is value 2. -/
theorem old_name_returns :
    Name.formed 1 ∈ held (old 4 11) ∧ Name.formed 1 ∉ held (old 4 17) ∧ Name.formed 1 ∈ held (old 4 23) ∧
    Name.formed 1 ∉ held (new 4 23) ∧ Name.formed 2 ∈ held (new 4 23) := by decide

/-- The earlier rule needs the dead: after 17 steps the runs on 4 and on 5 hold the same values, wait for the
same frames, and have the same balances, counter and events, sites and prices alike; and 6 steps later one
has formed a value of the old name 1 and the other one of the new name 2. No state that keeps only what is
held, with the balances, the counter and the visits, can tell which name to give. -/
theorem old_needs_the_dead :
    (old 4 17).map NConfig.control = (old 5 17).map NConfig.control ∧
    (old 4 17).map NConfig.stack = (old 5 17).map NConfig.stack ∧
    (old 4 17).map NConfig.bal = (old 5 17).map NConfig.bal ∧
    (old 4 17).map (fun c => c.names.next) = (old 5 17).map (fun c => c.names.next) ∧
    (old 4 17).map (fun c => c.trace.map NEvent.base) = (old 5 17).map (fun c => c.trace.map NEvent.base) ∧
    held (old 4 23) = [.formed 1, .doc (.label "four")] ∧
    held (old 5 23) = [.formed 2, .doc (.label "four")] :=
  ⟨rfl, rfl, by decide, by decide, by decide, by decide, by decide⟩

/-- The document of the example is in order. -/
theorem good : Good D P (.nat 4) ∧ Good D P (.nat 5) :=
  ⟨Catalogue.good_sound (by decide), Catalogue.good_sound (by decide)⟩

end Example

end LoomE3.Names
