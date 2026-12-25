import Text.Model
/-
When a start begins a run, when it only gets a report, and when it is refused. `Right` speaks of starts that the computer "takes", and leaves that
word open. Here it is said by `m1_program_run` of compiler/m2/runtime/a1_runtime.c, for a text of this kind: such a text has no ground of its own
(`choice_faults` is 0), no choice declared twice and no site that the screen refuses; `CText.lines` prints just that.

A *ground* is what keeps a start whose document is in order from its entry. With one the image writes one line, whose member `kind` is
`pre-entry`, and ends with exit 0 as a run does; with several, and for a document that isn't in order, the exit isn't 0. A run closes with a line whose
`kind` is `public-projection`. So a reader knows a run by its last line, and the theorem at the end needs no other word for it.
-/
namespace LoomText4
open LoomE4

/-! ## A start -/

/-- What a start has besides what `Offer` has. -/
structure Rest where
  /-- the digest of the program for which the start was made -/
  subject : String
  /-- the declarations again, as written -/
  declared : List (String × Nat)
  /-- the observer `linked-exact`; else `ordinary` -/
  linked : Bool
  /-- `selection`: definition, occurrence, visit -/
  selection : String × String × Nat
  /-- handles and the labels that they name -/
  admissions : List (String × String)
  offered : String
  work : Option Nat
  construction : Option Nat
  /-- `builtin_pool`: labels -/
  reserved : List String

/-- A whole start, for an image. -/
structure Start where
  rest : Rest
  /-- the value of each label, with all that it holds -/
  pool : String → Option Value
  schedule : Schedule

/-- The label of the offered value. None if the handle isn't admitted. -/
def Start.label (s : Start) : Option String := s.rest.admissions.lookup s.rest.offered

/-- What the run gets, if the start has it all. -/
def Start.offer (s : Start) : Option Offer := do
  return ⟨s.pool, ← s.pool (← s.label), ⟨← s.rest.work, ← s.rest.construction⟩, s.schedule⟩

/-! ## The document against the image, and the grounds -/

/-- `STRUCTURAL`: a site without an event. -/
def Op.structural : Op → Bool
  | .letIn | .analysis | .rules => true
  | _ => false

mutual
/-- The grounds in a value (`walk_root`): for each case in it one if its choice isn't one of the program's with this count, and one if its number isn't
below its own count. -/
def faults (ch : List (Chars × Nat)) : Value → Nat
  | .nat _ => 0
  | .tuple vs => allFaults ch vs
  | .case c j v => (if ch.lookup c.name.toList = some c.count then 0 else 1) + (if j < c.count then 0 else 1) + faults ch v
def allFaults (ch : List (Chars × Nat)) : List Value → Nat
  | [] => 0
  | v :: vs => faults ch v + allFaults ch vs
end

/-- The labels of the literals: all, and in the order of `written` those of the sites. -/
def CText.labels (t : CText) : List String := t.rows.filterMap fun r => if r.op = .lit then r.label.map String.ofList else none
def CText.writtenLabels (t : CText) : List String := t.written.filterMap fun i => ((t.rows[i]?).bind Row.label).map String.ofList

/-- `valid_schedule`: a plan names a site with an event and a visit from 1 on. -/
def CText.plans (t : CText) : Schedule → Bool
  | none => true
  | some i => decide (0 < i.visit) && t.rows.any fun r => !r.op.structural && r.definition = i.site.definition.toList && r.occ = i.site.occurrence.toList

/-- The document is in order for this image: its digest, its declarations and its plan, and each label that it uses is one of its pool. -/
def CText.orderly (t : CText) (s : Start) : Bool :=
  s.rest.subject.toList = t.subject && s.rest.declared.map (fun (n, k) => (n.toList, k)) = t.declared && t.plans s.schedule &&
  (t.labels ++ s.rest.reserved ++ s.rest.admissions.map (·.2)).all fun l => (s.pool l).isSome

/-- Does the image know the selected place as one with an event? The last row that fits decides, as in the loop of the C text,
which passes over the row of rules. -/
def CText.selects (t : CText) (f x : String) : Bool :=
  let fit := if x = "entry" then (t.rows.filter fun r => r.definition = f.toList && r.op ≠ .rules).map fun _ => decide (f.toList = t.entry)
    else (t.rows.filter fun r => r.definition = f.toList && r.occ = x.toList && r.op ≠ .rules).map (!·.op.structural)
  fit.getLast?.getD false

/-- How many grounds: visit 0; another selected place; an allowance that is missing; a handle that isn't admitted; and those in the offered value, in
the literals and in the reserved values. The selection counts for the observer `linked-exact` alone. -/
def CText.grounds (t : CText) (s : Start) : Nat :=
  let (f, x, n) := s.rest.selection
  let inside (l : String) := ((s.pool l).map (faults t.choices)).getD 0
  (if s.rest.linked && n = 0 then 1 else 0) + (if s.rest.linked && !t.selects f x then 1 else 0) +
  (if s.rest.work.isNone || s.rest.construction.isNone then 1 else 0) + (if s.label.isNone then 1 else 0) +
  (((s.label.map inside).getD 0) + (t.writtenLabels.map inside).sum + (s.rest.reserved.map inside).sum)

/-! ## The computer, for whole starts -/

/-- The member `kind` of a last line. -/
inductive Kind where
  | report      -- "pre-entry": it is the only line
  | projection  -- "public-projection"
  | other
deriving DecidableEq, Repr

/-- A computer that is given whole starts. -/
structure Computer where
  /-- what it is for the offer of a start with this rest -/
  on : Rest → Machine
  exit : String → Start → Nat
  /-- of the last line on the standard output, if there is one -/
  last : String → Start → Option Kind

/-- What is supposed of it, for a text of this kind: the properties of `Assumed` for each rest, and of `m1_program_run` and `child.c` three more. All three speak only of
starts that end with exit 0. -/
structure Starts (C : Computer) : Prop where
  machine : ∀ x, Assumed (C.on x)
  /-- `finish` gives 0 for M1_REPORT and M1_DONE alone. The first comes from `a1_report`, whose line is the only one and has `"kind":"pre-entry"`; the
  second from `a1_root`, whose last line is that of `a1_project`, with `"kind":"public-projection"`. -/
  s_last : ∀ {text t s}, read text = some t → (∃ p : Source, p.laid t = true) → C.exit text s = 0 →
    C.last text s = some .report ∨ C.last text s = some .projection
  /-- `else status=a1_root(&r)`: a run begins only if the document is in order and has no ground. It is that of the start's own offer, and so is its exit. -/
  s_run : ∀ {text t s}, read text = some t → (∃ p : Source, p.laid t = true) → C.exit text s = 0 → C.last text s = some .projection →
    t.orderly s = true ∧ t.grounds s = 0 ∧ ∃ o, s.offer = some o ∧ (C.on s.rest).taken text o ∧ (C.on s.rest).exit text o = 0
  /-- `if (grounds) status=a1_report(..)`: a report says that there is a ground. (There is just one, since `if (grounds>1)` ends with exit 2; nobody needs that here.) -/
  s_report : ∀ {text t s}, read text = some t → (∃ p : Source, p.laid t = true) → C.exit text s = 0 → C.last text s = some .report → t.grounds s ≠ 0

/-- The record of the start's run. -/
def Computer.record (C : Computer) (text : String) (s : Start) : Option Outcome := s.offer.bind ((C.on s.rest).record text)

/-! ## What a run that begins has: a value for each literal, an input and a plan that the language admits -/

theorem mem_insert {x y : Chars × Nat} : ∀ {l : List (Chars × Nat)}, y ∈ insert x l → y = x ∨ y ∈ l
  | [], h => by simpa [insert] using h
  | z :: l, h => by
    unfold insert at h
    split at h
    · simpa using h
    · rcases List.mem_cons.1 h with h | h
      · exact .inr (by simp [h])
      · rcases mem_insert h with h | h
        · exact .inl h
        · exact .inr (by simp [h])

theorem mem_sorted {y : Chars × Nat} : ∀ {l : List (Chars × Nat)}, y ∈ l.foldr insert [] → y ∈ l
  | [], h => h
  | x :: l, h => by
    rcases mem_insert h with h | h
    · simp [h]
    · exact List.mem_cons_of_mem _ (mem_sorted h)

/-- A choice of the image's table is one of the program's. -/
theorem choice_of {p : Source} {pool : String → Option Value} {c : Choice} (h : p.choices.lookup c.name.toList = some c.count) :
    (p.program pool).choices.contains c = true := by
  obtain ⟨a, b, hab, -⟩ := List.lookup_eq_some_iff.1 h
  have mem : (c.name.toList, c.count) ∈ p.choices := by rw [hab]; simp
  obtain ⟨n, k⟩ := c
  rw [List.contains_iff_mem]
  simp only [Source.choices, List.mem_append, List.mem_cons, Prod.mk.injEq, List.not_mem_nil, or_false] at mem
  simp only [Program.choices, Source.program, List.mem_cons, List.mem_map]
  rcases mem with (⟨h1, h2⟩ | ⟨h1, h2⟩ | ⟨h1, h2⟩) | mem
  · exact .inl (by rw [show n = "option" from String.toList_injective h1, h2]; rfl)
  · exact .inr (.inl (by rw [show n = "order" from String.toList_injective h1, h2]; rfl))
  · exact .inr (.inr (.inl (by rw [show n = "truth" from String.toList_injective h1, h2]; rfl)))
  · obtain ⟨⟨m, j⟩, h1, h2⟩ := List.mem_map.1 (mem_sorted mem)
    simp only [Prod.mk.injEq] at h2
    exact .inr (.inr (.inr ⟨(m, j), h1, by rw [String.toList_injective h2.1, h2.2]⟩))

mutual
theorem ok_of_faults (p : Source) (pool) : ∀ v : Value, faults p.choices v = 0 → v.ok (p.program pool) = true
  | .nat _, _ => rfl
  | .tuple vs, h => by simp only [faults] at h; simp only [Value.ok]; exact allOk_of_faults p pool vs h
  | .case c j v, h => by
    simp only [faults, Nat.add_eq_zero_iff, ite_eq_left_iff, Nat.one_ne_zero, imp_false, Decidable.not_not] at h
    simp only [Value.ok, Program.tagOk, Bool.and_eq_true, decide_eq_true_eq]
    exact ⟨⟨choice_of h.1.1, h.1.2⟩, ok_of_faults p pool v h.2⟩
theorem allOk_of_faults (p : Source) (pool) : ∀ vs : List Value, allFaults p.choices vs = 0 → Value.allOk (p.program pool) vs = true
  | [], _ => rfl
  | v :: vs, h => by
    simp only [allFaults, Nat.add_eq_zero_iff] at h
    simp only [Value.allOk, Bool.and_eq_true]
    exact ⟨ok_of_faults p pool v h.1, allOk_of_faults p pool vs h.2⟩
end

/-- A row whose event the plan can name: one of the form's sites. -/
def Sited (d : String) (parts : List Expr) (r : Row) : Prop :=
  r.op.structural = true ∨ ∃ s : String, r.definition = d.toList ∧ r.occ = s.toList ∧ ∃ x ∈ parts, x.priced? = some ⟨d, s⟩

theorem Sited.mono {d parts parts'} {r : Row} (h : Sited d parts r) (sub : ∀ x ∈ parts, x ∈ parts') : Sited d parts' r := by
  rcases h with h | ⟨s, h1, h2, x, h3, h4⟩
  · exact .inl h
  · exact .inr ⟨s, h1, h2, x, sub x h3, h4⟩

theorem parts_self (e : Expr) : e ∈ e.parts := by unfold Expr.parts; exact List.mem_cons_self ..

theorem exprOf_priced (s : Site) (o : LoomE4.Op) (es : List Expr) : (exprOf s o es).priced? = some s := by
  unfold exprOf; split <;> rfl

theorem list_two {α} : ∀ {l : List α}, l.length = 2 → ∃ a b, l = [a, b]
  | [a, b], _ => ⟨a, b, rfl⟩
theorem list_one {α} : ∀ {l : List α}, l.length = 1 → ∃ a, l = [a]
  | [a], _ => ⟨a, rfl⟩

/-- With its number of children the form has all their parts. -/
theorem exprOf_parts (s : Site) (o : LoomE4.Op) (es : List Expr) (h : takes o es.length = true) : ∀ x ∈ Expr.allParts es, x ∈ (exprOf s o es).parts := by
  intro x hx
  cases o with
  | prim _ | get =>
    obtain ⟨a, b, rfl⟩ := list_two (by simpa [takes] using h)
    have : x ∈ a.parts ∨ x ∈ b.parts := by simpa [Expr.allParts] using hx
    rcases this with h | h <;> simp [exprOf, Expr.parts, h]
  | cas _ _ | len =>
    obtain ⟨a, rfl⟩ := list_one (by simpa [takes] using h)
    have : x ∈ a.parts := by simpa [Expr.allParts] using hx
    simp [exprOf, Expr.parts, this]
  | tup | call _ => rw [exprOf, Expr.parts]; exact List.mem_cons_of_mem _ hx

/-- What the rows of one body say of its literals and its sites. -/
def Known (d : String) (pool : String → Option Value) (has : Prop) (parts : List Expr) (rows : List Row) : Prop :=
  ((∀ r ∈ rows, r.op = .lit → ∀ l, r.label = some l → (pool (String.ofList l)).isSome = true) → has) ∧ ∀ r ∈ rows, Sited d parts r

theorem Known.none {d pool parts} : Known d pool True parts [] := ⟨fun _ => trivial, fun _ h => by simp at h⟩

theorem Known.append {d pool has has' parts parts' rows rows'} {all : List Expr} (h : Known d pool has parts rows) (h' : Known d pool has' parts' rows')
    (sub : ∀ x ∈ parts, x ∈ all) (sub' : ∀ x ∈ parts', x ∈ all) : Known d pool (has ∧ has') all (rows ++ rows') :=
  ⟨fun hr => ⟨h.1 fun r m => hr r (List.mem_append_left _ m), h'.1 fun r m => hr r (List.mem_append_right _ m)⟩, fun r m => by
    rcases List.mem_append.1 m with m | m
    · exact (h.2 r m).mono sub
    · exact (h'.2 r m).mono sub'⟩

theorem Known.last {d pool has parts rows} {r : Row} (h : Known d pool has parts rows) (hr : Sited d parts r) : Known d pool has parts (rows ++ [r]) :=
  ⟨fun a => h.1 fun q m => a q (List.mem_append_left _ m), fun q m => by
    rcases List.mem_append.1 m with m | m
    · exact h.2 q m
    · rw [List.mem_singleton.1 m]; exact hr⟩

theorem sited_event (d : String) (s : String) {parts : List Expr} {x : Expr} (label op up k arity binding dest args binder tag arms callee)
    (hx : x ∈ parts) (h : x.priced? = some ⟨d, s⟩) : Sited d parts (rowOf d s label op up k arity binding dest args binder tag arms callee) :=
  .inr ⟨s, rfl, rfl, x, hx, h⟩

mutual
theorem Form.known (d pool) (ch : List (Chars × Nat)) (fs : List Chars) (ar : List Nat) : ∀ (e : Form) (m : Nat), e.fits ch ar m = true → ∀ sc n v b w up k,
    Known d pool (e.Has pool) (e.expr d pool).parts (e.rows d ch fs sc n v b w up k)
  | .loc s i, _, _, _, _, _, _, _, _, _ => ⟨fun _ => trivial, fun r hr => by
      rw [Form.rows, List.mem_singleton] at hr; subst hr
      exact sited_event d s (x := .loc ⟨d, s⟩ i) _ _ _ _ _ _ _ _ _ _ _ _ (parts_self _) rfl⟩
  | .lit s l, _, _, _, _, _, _, _, _, _ => ⟨fun h => by
      have := h _ (by rw [Form.rows]; exact List.mem_singleton.2 rfl) rfl l.toList rfl
      rw [String.ofList_toList] at this
      exact Option.isSome_iff_exists.1 this, fun r hr => by
      rw [Form.rows, List.mem_singleton] at hr; subst hr
      exact sited_event d s (x := .lit ⟨d, s⟩ _) _ _ _ _ _ _ _ _ _ _ _ _ (parts_self _) rfl⟩
  | .letIn s a e, m, h, sc, n, v, b, w, up, k => by
    simp only [Form.fits, Bool.and_eq_true] at h
    rw [Form.rows, ← List.append_assoc]
    refine Known.last (Known.append (a.known d pool ch fs ar m h.1 ..) (e.known d pool ch fs ar (m + 1) h.2 ..) (fun x hx => ?_) (fun x hx => ?_)) (.inl rfl)
    all_goals rw [Form.expr, Expr.parts]; simp [hx]
  | .op s o es, m, h, sc, n, v, b, w, up, k => by
    simp only [Form.fits, Bool.and_eq_true] at h
    rw [Form.rows]
    refine Known.last ⟨(es.known d pool ch fs ar m h.1.2 ..).1, fun r hr => ((es.known d pool ch fs ar m h.1.2 ..).2 r hr).mono fun x hx => ?_⟩ ?_
    · exact exprOf_parts _ _ _ (by rw [Forms.exprs_length]; exact h.1.1) x hx
    · exact sited_event d s (x := exprOf ⟨d, s⟩ o (es.exprs d pool)) _ _ _ _ _ _ _ _ _ _ _ _ (parts_self _) (exprOf_priced ..)
  | .caseOf s e c ps, m, h, sc, n, v, b, w, up, k => by
    simp only [Form.fits, Bool.and_eq_true] at h
    rw [Form.rows, ← List.append_assoc]
    refine Known.last (Known.append (e.known d pool ch fs ar m h.1.2 ..) (ps.known d pool ch fs ar m h.2 ..) (fun x hx => ?_) (fun x hx => ?_)) (.inl rfl)
    · rw [Form.expr, Expr.parts]; simp [hx]
    · rw [Form.expr, Expr.parts]; rcases List.mem_append.1 hx with hx | hx <;> simp [hx]
theorem Forms.known (d pool) (ch : List (Chars × Nat)) (fs : List Chars) (ar : List Nat) : ∀ (es : Forms) (m : Nat), es.fits ch ar m = true → ∀ sc n v b up k,
    Known d pool (es.Has pool) (Expr.allParts (es.exprs d pool)) (es.rows d ch fs sc n v b up k)
  | .nil, _, _, _, _, _, _, _, _ => Known.none
  | .cons e es, m, h, sc, n, v, b, up, k => by
    simp only [Forms.fits, Bool.and_eq_true] at h
    rw [Forms.rows]
    refine Known.append (e.known d pool ch fs ar m h.1 ..) (es.known d pool ch fs ar m h.2 ..) (fun x hx => ?_) (fun x hx => ?_)
    all_goals rw [Forms.exprs, Expr.allParts]; simp [hx]
theorem Paths.known (d pool) (ch : List (Chars × Nat)) (fs : List Chars) (ar : List Nat) : ∀ (ps : Paths) (m : Nat), ps.fits ch ar m = true → ∀ i sc n v b w k,
    Known d pool (ps.Has pool) (Expr.armsParts (ps.arms d pool) ++ Expr.elseParts (ps.other d pool)) (ps.rows d ch fs i sc n v b w k)
  | .nil, _, _, _, _, _, _, _, _, _ => Known.none
  | .els e, m, h, i, sc, n, v, b, w, k => by
    have := e.known d pool ch fs ar m h sc n v b w i k
    refine ⟨this.1, fun r hr => (this.2 r hr).mono fun x hx => ?_⟩
    simpa [Paths.arms, Paths.other, Expr.armsParts, Expr.elseParts] using hx
  | .arm j e ps, m, h, i, sc, n, v, b, w, k => by
    simp only [Paths.fits, Bool.and_eq_true] at h
    rw [Paths.rows]
    refine Known.append (e.known d pool ch fs ar (m + 1) h.1 ..) (ps.known d pool ch fs ar m h.2 ..) (fun x hx => ?_) (fun x hx => ?_)
    · simp [Paths.arms, Expr.armsParts, hx]
    · simp only [List.mem_append] at hx; simp only [Paths.arms, Paths.other, Expr.armsParts, List.mem_append]; rcases hx with hx | hx <;> simp [hx]
end

/-- Its bodies: one, or one for each rule. -/
def Doing.exprs (d : String) (pool : String → Option Value) : Doing → List Expr
  | .plain e => [e.expr d pool]
  | .ruled rs => rs.map fun r => r.body.expr d pool

theorem Doing.bodies_exprs (d : String) (a : Nat) (pool) : ∀ D : Doing, Def.bodies ⟨d, a, D.body d pool⟩ = D.exprs d pool
  | .plain _ => rfl
  | .ruled rs => by simp [Def.bodies, Doing.body, Doing.exprs, Ruling.rule, Function.comp_def]

/-- The same for a definition, by one body or by rules. -/
theorem Doing.known (d pool) (ch : List (Chars × Nat)) (fs : List Chars) (ar : List Nat) (a : Nat) : ∀ (D : Doing), D.fits ch ar a = true → ∀ n b w,
    Known d pool (D.Has pool) ((D.exprs d pool).flatMap Expr.parts) (D.rows d ch fs a n b w)
  | .plain e, h, n, b, w => by
    simp only [Doing.exprs, List.flatMap_cons, List.flatMap_nil, List.append_nil]
    exact e.known d pool ch fs ar a h ..
  | .ruled rs, h, n, b, w => by
    simp only [Doing.fits, Bool.and_eq_true, List.all_eq_true] at h
    refine Known.last ⟨fun hr r hmem => ?_, fun q hq => ?_⟩ (.inl rfl)
    · obtain ⟨m, hm⟩ := List.mem_iff_getElem?.1 hmem
      exact (r.body.known d pool ch fs ar r.vars (h.2 r hmem).2 ..).1 fun q hq => hr q (ruleEach_mem hm q hq)
    · obtain ⟨m, r, hm, hq⟩ := ruleEach_from hq
      have hmem := List.mem_of_getElem? hm
      exact ((r.body.known d pool ch fs ar r.vars (h.2 r hmem).2 ..).2 q hq).mono fun x hx => List.mem_flatMap.2 ⟨_, List.mem_map.2 ⟨r, hmem, rfl⟩, hx⟩

/-- The rows of a definition are among those of the program. -/
theorem Source.row_mem {p : Source} {F n : Nat} {D : Defn} (hD : p.defs[F]? = some D) (hn : (firstRows p.defs 1)[F]? = some n) :
    ∀ r ∈ D.body.rows D.name p.choices (p.defs.map (·.name.toList)) D.parameters.length n (D.parameters.length + D.body.lets) D.root,
      r ∈ p.rows := by
  intro r hr
  exact List.mem_cons_of_mem _ (Source.each_mem (f := 0) (g := fun d _ n => d.body.rows d.name p.choices (p.defs.map (·.name.toList)) d.parameters.length n
    (d.parameters.length + d.body.lets) d.root) hD hn r hr)

/-- And there are no others, but for the entry's. -/
theorem Source.of_row {α} {g : Defn → Nat → Nat → List α} : ∀ {ds : List Defn} {f n : Nat}, ∀ q ∈ Source.each g ds f n, ∃ D ∈ ds, ∃ f' n', q ∈ g D f' n'
  | [], _, _, q, h => by simp [Source.each] at h
  | d :: ds, f, n, q, h => by
    rcases List.mem_append.1 h with h | h
    · exact ⟨d, by simp, f, n, h⟩
    · obtain ⟨D, hD, h⟩ := Source.of_row q h
      exact ⟨D, List.mem_cons_of_mem _ hD, h⟩

/-- If a run begins, the program has its literals, and input and plan are such as the language admits. So the runtime takes no start that the language
refuses, but for a fault of the program itself. -/
theorem begun_admitted {p : Source} {t : CText} {s : Start} {o : Offer} (tree : t = p.tree t.open) (fits : p.fits = true)
    (orderly : t.orderly s = true) (none : t.grounds s = 0) (offer : s.offer = some o) :
    p.Has o.pool ∧ o.input.ok (p.program o.pool) = true ∧ (p.program o.pool).scheduleOk o.schedule = true := by
  have hrows : t.rows = p.rows := by rw [tree]; rfl
  have hch : t.choices = p.choices := by rw [tree]; rfl
  simp only [Start.offer, Option.bind_eq_bind, Option.bind_eq_some_iff, Option.pure_def, Option.some.injEq] at offer
  obtain ⟨l, hl, x, hx, w, -, c, -, rfl⟩ := offer
  simp only [CText.orderly, Bool.and_eq_true, List.all_eq_true, List.mem_append] at orderly
  simp only [Source.fits, Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq] at fits
  refine ⟨fun D hD => ?_, ?_, ?_⟩
  · obtain ⟨F, hF⟩ := List.mem_iff_getElem?.1 hD
    obtain ⟨n, hn⟩ := firstRows_some (n := 1) hF
    refine (D.body.known D.name s.pool p.choices (p.defs.map (·.name.toList)) _ _ (fits.2 D hD).2 n
      (D.parameters.length + D.body.lets) D.root).1 fun r hr lit l hlab => orderly.2 _ (.inl (.inl ?_))
    exact List.mem_filterMap.2 ⟨r, by rw [hrows]; exact Source.row_mem hF hn r hr, by simp [lit, hlab]⟩
  · simp only [CText.grounds, hl, Option.map_some, Option.getD_some, hx, Nat.add_eq_zero_iff] at none
    exact ok_of_faults p _ x (by rw [← hch]; exact none.2.1.1)
  · show (p.program s.pool).scheduleOk s.schedule = true
    have plan := orderly.1.2
    unfold CText.plans at plan
    unfold Program.scheduleOk
    split at plan
    · next h => rw [h]
    · next i h =>
      rw [h]
      simp only [Bool.and_eq_true, List.any_eq_true, decide_eq_true_eq, Bool.not_eq_true'] at plan ⊢
      refine ⟨plan.1, ?_⟩
      obtain ⟨r, hr, ⟨h1, h2⟩, h3⟩ := plan.2
      rw [hrows] at hr
      rw [List.contains_iff_mem]
      rcases List.mem_cons.1 hr with rfl | hr
      · refine List.mem_cons.2 (.inl ?_)
        cases hi : i.site with
        | mk a b =>
          simp only [rowOf, hi] at h2 h3
          simp only [Program.entrySite, Source.program, String.toList_injective h2.symm, String.toList_injective h3.symm, List.getElem?_map, List.head?_eq_getElem?, Option.map_map, Function.comp_def]
      · obtain ⟨D, hD, f', n', hq⟩ := Source.of_row r hr
        rcases (D.body.known D.name s.pool p.choices _ _ _ (fits.2 D hD).2 _ _ _).2 r hq with h | ⟨a, h4, h5, e, he, hp⟩
        · rw [h] at h1; cases h1
        · refine List.mem_cons_of_mem _ (List.mem_flatMap.2 ⟨_, List.mem_map.2 ⟨D, hD, rfl⟩, ?_⟩)
          rw [Doing.bodies_exprs]
          obtain ⟨y, hy, he⟩ := List.mem_flatMap.1 he
          refine List.mem_flatMap.2 ⟨y, hy, List.mem_filterMap.2 ⟨e, he, ?_⟩⟩
          rw [hp]
          cases hi : i.site with
          | mk a' b' =>
            simp only [hi] at h2 h3
            rw [String.toList_injective (h4.symm.trans h2), String.toList_injective (h5.symm.trans h3)]

/-! ## The theorem for whole starts -/

/-- **How one knows a run, and what it says then.** An accepted text of a program that the language admits, on any start whatever: if the exit is 0, the last line
is a report, or it closes a run; and in the second case the record is the one that the language prescribes, for the start's own input, allowance and plan. -/
theorem start_right (text : String) (p : Source) (ok : accepts text p = true) (C : Computer) (A : Starts C) (s : Start)
    (program : ((p.program s.pool).admitted && (p.program s.pool).screened) = true) (done : C.exit text s = 0) :
    C.last text s = some .report ∨ C.last text s = some .projection ∧
      ∃ o, s.offer = some o ∧ C.record text s = some (outcome (p.program s.pool) s.schedule o.input o.allowance) := by
  obtain ⟨t, ht, laid⟩ := accepts_iff ok
  refine (A.s_last ht ⟨p, laid⟩ done).imp id fun last => ⟨last, ?_⟩
  obtain ⟨orderly, none, o, offer, taken, exit⟩ := A.s_run ht ⟨p, laid⟩ done last
  simp only [Source.laid, Bool.and_eq_true, decide_eq_true_eq] at laid
  obtain ⟨has, input, plan⟩ := begun_admitted laid.1.1.1.1.1 laid.1.1.1.1.2 orderly none offer
  have own : o.pool = s.pool ∧ o.schedule = s.schedule := by
    simp only [Start.offer, Option.bind_eq_bind, Option.bind_eq_some_iff, Option.pure_def, Option.some.injEq] at offer
    obtain ⟨_, _, _, _, _, _, _, _, rfl⟩ := offer; exact ⟨rfl, rfl⟩
  rw [own.1] at has input plan
  rw [own.2] at plan
  simp only [Bool.and_eq_true] at program
  have := (text_right text p ok (C.on s.rest) (A.machine _) o (by rw [own.1]; exact has)
    (by rw [own.1, own.2]; simp only [Program.enters, program.1, program.2, input, plan, Bool.and_self]) taken).1 exit
  exact ⟨o, offer, by unfold Computer.record; rw [offer, Option.bind_some, this, own.1, own.2]⟩

/-- Which of the two it is can be said beforehand: a start without a ground isn't reported. -/
theorem start_runs (text : String) (p : Source) (ok : accepts text p = true) (C : Computer) (A : Starts C) (s : Start)
    (program : ((p.program s.pool).admitted && (p.program s.pool).screened) = true) (done : C.exit text s = 0)
    {t : CText} (ht : read text = some t) (none : t.grounds s = 0) :
    C.last text s = some .projection ∧
      ∃ o, s.offer = some o ∧ C.record text s = some (outcome (p.program s.pool) s.schedule o.input o.allowance) := by
  obtain ⟨t', ht', laid⟩ := accepts_iff ok
  rw [ht] at ht'; cases ht'
  refine (start_right text p ok C A s program done).resolve_left fun h => ?_
  exact A.s_report ht ⟨p, laid⟩ done h none

/-! ## Such a computer exists, and it gives both answers -/

/-- The machine that meets no limit, behind the checks of `m1_program_run`. -/
noncomputable def whole : Computer where
  on := fun _ => strong
  exit := fun text s => match read text with
    | none => 2
    | some t => if t.orderly s = false then 2 else match t.grounds s, s.offer with
      | 0, some o => strong.exit text o
      | 1, _ => 0
      | _, _ => 2
  last := fun text s => match read text with
    | none => none
    | some t => if t.grounds s = 1 then some .report else some .projection

theorem whole_starts : Starts whole where
  machine := fun _ => model_assumed {}
  s_last := by
    intro text t s ht _ _
    simp only [whole, ht]
    split <;> simp
  s_run := by
    intro text t s ht _ done last
    simp only [whole, ht] at done last
    split at last
    · cases last
    · next h1 =>
      split at done
      · cases done
      · next h2 =>
        split at done
        · next h3 h4 => exact ⟨by simpa using h2, h3, _, h4, trivial, done⟩
        · next h3 => exact absurd h3 h1
        · cases done
  s_report := by
    intro text t s ht _ _ last
    simp only [whole, ht] at last
    split at last
    · next h => rw [h]; decide
    · cases last

/-- It runs each start without a ground of a program that the language admits, -/
theorem whole_runs {text : String} {p : Source} {t : CText} {s : Start} {o : Offer} (ok : accepts text p = true) (ht : read text = some t)
    (orderly : t.orderly s = true) (none : t.grounds s = 0) (offer : s.offer = some o)
    (program : ((p.program o.pool).admitted && (p.program o.pool).screened) = true) :
    whole.exit text s = 0 ∧ whole.last text s = some .projection := by
  obtain ⟨t', ht', laid⟩ := accepts_iff ok
  rw [ht] at ht'; cases ht'
  simp only [Source.laid, Bool.and_eq_true, decide_eq_true_eq] at laid program
  obtain ⟨has, input, plan⟩ := begun_admitted laid.1.1.1.1.1 laid.1.1.1.1.2 orderly none offer
  have := (text_right text p ok strong (model_assumed {}) o has (by simp only [Program.enters, program.1, program.2, input, plan, Bool.and_self]) trivial).2 strong_limit
  replace this : strong.exit text o = 0 := model_done this.1 strong_limit
  simp [whole, ht, orderly, none, offer, this]

/-- and reports each with one. -/
theorem whole_reports {text : String} {t : CText} {s : Start} (ht : read text = some t) (orderly : t.orderly s = true) (one : t.grounds s = 1) :
    whole.exit text s = 0 ∧ whole.last text s = some .report := by
  simp [whole, ht, orderly, one]

end LoomText4
