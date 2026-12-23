import LoomE3.Names.Count
/-
Names are good references. One name never stands on two different values, at any depth and at any two moments of a
run, so a state written with names alone, beside a store that says once what each name denotes, loses nothing.
The converse does not hold: equal contents may have different names (under the earlier rule they had one, `Old.lean`).
-/
namespace LoomE3.Names

/-! ## The parts of a value, and the moments of a run -/

mutual
/-- A value and everything in it, at every depth. A value that stands in two places is listed twice. -/
def NValue.parts : NValue → List NValue
  | .nat a n => [.nat a n]
  | .tuple a vs => .tuple a vs :: partsAll vs
  | .case a c j v => .case a c j v :: v.parts
def partsAll : List NValue → List NValue
  | [] => []
  | v :: vs => v.parts ++ partsAll vs
end

theorem mem_partsAll {u : NValue} {vs : List NValue} : u ∈ partsAll vs ↔ ∃ v ∈ vs, u ∈ v.parts := by
  induction vs with
  | nil => simp [partsAll]
  | cons v vs ih => simp [partsAll, ih]

theorem NValue.self_mem_parts (v : NValue) : v ∈ v.parts := by cases v <;> simp [NValue.parts]

/-- A moment of the run: after some number of steps, or its end. t are the events committed by then, the latest
first, and vs the held values: at the end the returned value or the arguments of a failure. -/
def Moment (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (t : List NEvent) (vs : List NValue) :
    Prop :=
  (∃ n c, after newRule D P σ n (nstart D 1 x k) = some c ∧ t = c.trace ∧ vs = c.holders) ∨
  (t = (newRun D P σ x k).trace ∧ vs = (newRun D P σ x k).result.holders)

/-! ## Names and contents -/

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

/-! ## The condition on the names of the document -/

/-- The names of the document are in order: one name for one content, and every value that the run starts
with, reads or falls back on is installed with all its parts. The page demands it of a document.
SOURCE compiler/m2/editions/E3/EDITION.md: "Require all references, acyclicity and unique content even off root." -/
structure Good (D : Catalogue) (P : Program) (x : Value) : Prop where
  oneKey : OneKey D.keys
  oneName : OneName D.keys
  literals : ∀ v ∈ programLits P, (D.dress v).In D.keys
  input : (D.dress x).In D.keys
  empty : (D.dress .empty).In D.keys
  none : (D.dress .none).In D.keys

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

/-- The condition as a finite check, which `e3run` makes for every document. -/
def Catalogue.good (D : Catalogue) (P : Program) (x : Value) : Bool :=
  let L := D.keys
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
  | [] => D.keys
  | x :: t =>
    match x.act with
    | .formed k a => (k, a) :: log D t
    | _ => log D t

theorem keys_doc {D : Catalogue} {k : Key} {a : Name} (h : (k, a) ∈ D.keys) : ∃ d, a = .doc d := by
  simp only [Catalogue.keys, List.mem_map, Prod.mk.injEq] at h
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

/-- The state of the run of the edition: names are given once, and all that is held is in the log. -/
structure NewInv (D : Catalogue) (c : NConfig Nat) : Prop where
  doc : ∀ x ∈ D.keys, x ∈ log D c.trace
  oneKey : OneKey (log D c.trace)
  below : ∀ k a, (k, a) ∈ log D c.trace → Below c.names a
  held : c.OK D (NValue.In (log D c.trace))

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
  have up : ∀ {v}, NValue.In D.keys v → v.In (log D c.trace) := fun h => NValue.In.mono hc.doc _ h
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
        | formed k x => exact absurd rfl (plan_go hp k x)
        | _ => rfl
      refine ⟨?_, ?_, ?_, ?_⟩ <;> simp only [Effect.commit]
      · rw [hl]; exact hc.doc
      · rw [hl]; exact hc.oneKey
      · rw [hl]; exact hc.below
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

theorem new_start {P : Program} {x : Value} (hD : Good D P x) (k : Pair) : NewInv D (nstart D 1 x k) := {
  doc := fun _ h => h
  oneKey := hD.oneKey
  below := fun k a h => by obtain ⟨d, rfl⟩ := keys_doc h; exact below_doc _ _
  held := ⟨⟨by simpa [nstart, NControl.holders, log] using hD.input, by simp [nstart, NControl.lits]⟩, by simp [nstart]⟩ }

mutual
theorem NValue.In.part {L : Log} {u : NValue} : (v : NValue) → v.In L → u ∈ v.parts → u.In L
  | .nat _ _, h, hu => by simp only [NValue.parts, List.mem_singleton] at hu; subst hu; exact h
  | .tuple _ vs, h, hu => by
      simp only [NValue.parts, List.mem_cons] at hu
      rcases hu with rfl | hu
      · exact h
      · simp only [NValue.In] at h; exact InAll.part vs h.2 hu
  | .case _ _ _ v, h, hu => by
      simp only [NValue.parts, List.mem_cons] at hu
      rcases hu with rfl | hu
      · exact h
      · simp only [NValue.In] at h; exact NValue.In.part v h.2 hu
theorem InAll.part {L : Log} {u : NValue} : (vs : List NValue) → InAll L vs → u ∈ partsAll vs → u.In L
  | [], _, hu => by simp [partsAll] at hu
  | v :: vs, h, hu => by
      simp only [partsAll, List.mem_append] at hu
      rcases hu with hu | hu
      · exact NValue.In.part v h.1 hu
      · exact InAll.part vs h.2 hu
end

/-- What was named stays named, and at the end too one name has one key. -/
theorem new_end {P : Program} {x : Value} {σ : Schedule} {c : NConfig Nat} (hD : Good D P x) (hc : NewInv D c) :
    let o := nrun newRule D P σ c
    (∀ y ∈ log D c.trace, y ∈ log D o.trace) ∧ OneKey (log D o.trace) ∧ ∀ v ∈ o.result.holders, v.In (log D o.trace) := by
  match h : nstep newRule D P σ c with
  | .go c' =>
    have hc' := new_step hD hc h
    obtain ⟨h1, h2, h3⟩ := new_end hD hc' (σ := σ)
    rw [nrun_go h]
    refine ⟨fun y hy => h1 y ?_, h2, h3⟩
    unfold nstep at h
    split at h
    · cases h; exact hy
    · have := npay_go h; subst this
      simp only [log]; split
      · exact List.mem_cons_of_mem _ hy
      · exact hy
    · cases h
  | .stop o =>
    rw [nrun_stop h]
    have up : ∀ {v}, NValue.In D.keys v → v.In (log D c.trace) := fun h => NValue.In.mono hc.doc _ h
    have hok := plan_ok (P := P) (in_closed (up hD.empty) (up hD.none)) (fun v hv => up (hD.literals v hv)) hc.held.1 hc.held.2
    unfold nstep at h
    split at h
    · cases h
    · rename_i s q ops e k hp
      have hx : ∀ b, (∀ y ∈ log D c.trace, y ∈ log D (⟨b, ops, (e.commit newRule c.names).1⟩ :: c.trace)) ∧
          OneKey (log D (⟨b, ops, (e.commit newRule c.names).1⟩ :: c.trace)) := by
        intro b
        cases e with
        | go a c1 =>
          have hl : log D (⟨b, ops, a⟩ :: c.trace) = log D c.trace := by
            cases a with
            | formed k x => exact absurd rfl (plan_go hp k x)
            | _ => rfl
          simp only [Effect.commit, hl]; exact ⟨fun _ h => h, hc.oneKey⟩
        | form w =>
          simp only [Effect.commit, newRule, log]
          exact ⟨fun y hy => List.mem_cons_of_mem _ hy, oneKey_cons hc.oneKey hc.below⟩
      unfold npay at h
      cases σ <;> dsimp only at h <;> (repeat' split at h) <;> cases h <;>
        first
          | exact ⟨fun _ h => h, hc.oneKey, by simp [NEnd.holders]⟩
          | exact ⟨(hx _).1, (hx _).2, by simp [NEnd.holders]⟩
    · rename_i e hp
      rw [hp] at hok; cases h
      exact ⟨fun _ h => h, hc.oneKey, hok⟩
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

theorem after_run {S : Type} {R : Rule S} {P : Program} {σ : Schedule} {n : Nat} {c c' : NConfig S}
    (h : after R D P σ n c = some c') : nrun R D P σ c = nrun R D P σ c' := by
  induction n generalizing c with
  | zero => cases h; rfl
  | succ n ih =>
    simp only [after] at h
    split at h
    · rename_i hg; rw [nrun_go hg]; exact ih h
    · simp at h

/-- THEOREM (one name, one value). Take any two moments of a run, its end included, and any two places inside
the values held then, at any depth. If the same name stands at both, the same value stands at both. The
condition on the document is that its own names are in order.
SOURCE compiler/m2/editions/E3/EDITION.md: "Equal names prove equal contents, different names prove nothing." -/
theorem one_name_one_value {P : Program} {x : Value} {σ : Schedule} {k : Pair} (hD : Good D P x)
    {t t' : List NEvent} {vs vs' : List NValue} (h : Moment D P σ x k t vs) (h' : Moment D P σ x k t' vs')
    {u u' : NValue} (hu : ∃ v ∈ vs, u ∈ v.parts) (hu' : ∃ v ∈ vs', u' ∈ v.parts) (he : u.name = u'.name) : u = u' := by
  have key : ∀ {t vs}, Moment D P σ x k t vs → ∀ v ∈ vs, v.In (log D (newRun D P σ x k).trace) := by
    rintro t vs (⟨n, c, ha, rfl, rfl⟩ | ⟨rfl, rfl⟩) v hv
    · have hc := after_keeps (fun c c' h1 h2 => new_step hD h1 h2) (new_start hD k) ha
      have := (new_end (σ := σ) hD hc).1
      rw [newRun, after_run ha]
      exact NValue.In.mono this v (hc.held.held v hv)
    · exact (new_end hD (new_start hD k)).2.2 v hv
  have hone := (new_end (σ := σ) hD (new_start hD k)).2.1
  obtain ⟨v, hv, hu⟩ := hu
  obtain ⟨w, hw, hu'⟩ := hu'
  exact same_name hone u u' ((key h v hv).part v hu) ((key h' w hw).part w hu') he

end LoomE3.Names
