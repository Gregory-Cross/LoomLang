"""edit.py FOLDER : the changes in FOLDER/Text (E4-text as built). Each old piece must be there exactly once."""
import sys
from pathlib import Path
L=Path(sys.argv[1])/"Text"
def ed(f,*pairs):
    p=L/f; s=p.read_text()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    p.write_text(s)
ed("Assumed.lean",
("  /-- the end that the line of an unpaid event says -/\n","  /-- the end that the line of an unpaid event says, or that of a search in which no rule fits -/\n"),
("/-! ## The suppositions -/\n\n/-- Cell i holds v","""/-- The values of n cells one after another, from cell j on, if all are full. -/
def valuesFrom (cells : Nat → Option Value) : (n j : Nat) → Option (List Value)
  | 0, _ => some []
  | n + 1, j => match cells j, valuesFrom cells n (j + 1) with
    | some v, some vs => some (v :: vs)
    | _, _ => none
/-- `a1_match(r,&f,i)` finds no rule: the end is the failure of the definition of row i, with the values of its parameters in their order. Nothing, if a rule fits
or if row i isn't one of rules with its heads and with every parameter full. -/
def CText.unfit (t : CText) (cells : Nat → Option Value) (i : Nat) : Option End := do
  let r ← t.rows[i]?
  if r.op ≠ .rules then none else
  match t.firstHead cells (← t.heads.lookup (← r.heads)) 0 with
  | some _ => none
  | none => return .failed (← t.numberOf r.definition) (← valuesFrom cells r.choice 0)

/-! ## The suppositions -/

/-- Cell i holds v"""),
("/-- A refused event has sent its line, which says this end. What","/-- A refused event has sent its line, which says this end; or a search in which no rule fits has sent its own. What"),
("a line and pays nothing. Or a limit is met: then it gives a number below 0. (Of parameters that fit no head this says nothing.) -/","a line and pays nothing. Or a limit is met: then it gives a number below 0. (Of parameters that fit no head `r_unmatched` speaks.) -/"),
("  /-- `a1_release(r,&f,i,false)` on a full cell empties it","""  /-- `a1_match(r,&f,i)` on the row of the rules, with every parameter full, if the head of no rule fits them: it sends its one line, which says that and names
  the definition of the row, and gives a number below 0. It pays nothing. From then on the run has this end: the failure of that definition with these values,
  which the runtime keeps for the last line. No other variable that is looked at here is set. Or a limit is met: then it gives a number below 0 too. -/
  r_unmatched : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .matching i :: l) :: S) s → ∀ e, (M.view s).Ready →
    t.unfit (M.view s).cells i = some e →
    (M.matching text o i s).2 = none ∧ ((M.view (M.matching text o i s).1).limit = true ∨
      (M.view (M.matching text o i s).1).Stopped ⟨e, (M.view s).bal, (M.view s).trace⟩)
  /-- `a1_release(r,&f,i,false)` on a full cell empties it"""),
("  /-- `a1_project(r)` after a refused event: the last line says the stop, and it gives true. Or","  /-- `a1_project(r)` after a refused event: the last line says the stop, and it gives true. After a search in which no rule fits the last line says the\n  failure instead: the name of the definition and the values of its arguments. Or"),
)
ed("Source.lean",
("/-- A head of variables only: every call fits it. -/\ndef Ruling.free (r : Ruling) : Bool := r.head.all fun | .var _ => true | _ => false\n",""),
("/-- Each head has a pattern for each parameter, and one of them fits every call: a definition without such a rule has no text. -/","/-- There is a rule, and each head has a pattern for each parameter. (Perhaps none fits a call: then the run ends with a failure.) -/"),
("rs.any Ruling.free && rs.all","!rs.isEmpty && rs.all"),
("/-- `t` is the tree of the text of p. Whether","""/-- The names of the definitions, in the order of their rows. -/
def CText.definitions (t : CText) : List Chars := (t.rows.map Row.definition).eraseDups
/-- The number of the definition with this name: its place in that order, which is the N of its `definition_N`. So a reader of a line that names a definition
finds its number. -/
def CText.numberOf (t : CText) (name : Chars) : Option Nat := t.definitions.idxOf? name

/-- The table gives each definition its own number, by its name: no two have the same. -/
def Source.numbered (p : Source) (t : CText) : Bool := p.defs.zipIdx.all fun (d, f) => t.numberOf d.name.toList = some f

/-- `t` is the tree of the text of p. Whether"""),
("t.sound && p.driven t\n","t.sound && p.driven t && p.numbered t\n"),
)

ed("Rules.lean",
("""theorem free_fits : ∀ {ps : List Shape} {ws : List Value}, (ps.all fun | .var _ => true | _ => false) = true → ws.length = ps.length →
    (fitHead (ps.map Shape.pattern) ws).isSome = true
  | [], [], _, _ => rfl
  | [], _ :: _, _, h | _ :: _, [], _, h => by simp at h
  | p :: ps, w :: ws, h, hl => by
    simp only [List.all_cons, Bool.and_eq_true] at h
    cases p with
    | var x =>
      obtain ⟨bs, hb⟩ := Option.isSome_iff_exists.1 (free_fits (ws := ws) h.2 (by simpa using hl))
      simp [Shape.pattern, fitHead, Pattern.fit, hb]
    | _ => simp at h

/-- The first head that fits is that of the first rule that matches. -/""","/-- The first head that fits is that of the first rule that matches; and if there is none, no rule matches. -/"),
("""    rs.any Ruling.free = true →
    ∃ m r bs, rs[m]? = some r ∧ firstMatch (rs.map (·.rule d pool)) ws = some (bs, r.body.expr d pool) ∧ bs.length = r.vars ∧
      t.firstHead cells ((rs.zipIdx k).map fun (r, k) => placesOf ch d k a r.head) k = some (k + m, (List.range' a bs.length).zip bs)
  | [], _, _, h => by simp at h
  | r :: rs, k, hr, hany => by""","""    (∃ m r bs, rs[m]? = some r ∧ firstMatch (rs.map (·.rule d pool)) ws = some (bs, r.body.expr d pool) ∧ bs.length = r.vars ∧
      t.firstHead cells ((rs.zipIdx k).map fun (r, k) => placesOf ch d k a r.head) k = some (k + m, (List.range' a bs.length).zip bs)) ∨
    (firstMatch (rs.map (·.rule d pool)) ws = none ∧ t.firstHead cells ((rs.zipIdx k).map fun (r, k) => placesOf ch d k a r.head) k = none)
  | [], _, _ => .inr ⟨rfl, rfl⟩
  | r :: rs, k, hr => by"""),
("    | some bs => exact ⟨0, r, bs, rfl, rfl, fit.2 bs h, rfl⟩","    | some bs => exact .inl ⟨0, r, bs, rfl, rfl, fit.2 bs h, rfl⟩"),
("""      have hany : rs.any Ruling.free = true := by
        simp only [List.any_cons, Bool.or_eq_true] at hany
        rcases hany with hf | hf
        · have := free_fits (ws := ws) hf hr0.1
          rw [h] at this; cases this
        · exact hf
      obtain ⟨m, r', bs, h1, h2, h3, h4⟩ := found_first hch cells d pool a ws hc rs (k + 1) (fun r hr' => hr r (by simp [hr'])) hany
      exact ⟨m""","""      rcases found_first hch cells d pool a ws hc rs (k + 1) (fun r hr' => hr r (by simp [hr'])) with ⟨m, r', bs, h1, h2, h3, h4⟩ | h
      case inr => exact .inr h
      exact .inl ⟨m"""),
("/-! ## The chain of the bodies -/","""/-- The values of full cells. -/
theorem valuesFrom_full {cells : Nat → Option Value} : ∀ (ws : List Value) (j : Nat), (∀ i, i < ws.length → cells (j + i) = ws[i]?) →
    valuesFrom cells ws.length j = some ws
  | [], _, _ => rfl
  | w :: ws, j, h => by
    have h0 : cells j = some w := by simpa using h 0 (by simp)
    have ih := valuesFrom_full (cells := cells) ws (j + 1) fun i hi => by
      have := h (i + 1) (by simp; omega)
      rw [show j + 1 + i = j + (i + 1) by omega, this]; rfl
    simp only [List.length_cons, valuesFrom, h0, ih]

/-! ## The chain of the bodies -/"""),
("(hvb : z.arity + D.lets ≤ b) (hbw","(num : t.numberOf d.toList = some z.self) (hvb : z.arity + D.lets ≤ b) (hbw"),
("""    obtain ⟨m, r, bs, hr, hmatch, hlen, hfound⟩ := found_first""","""    have hh := heads (n + ruleSize rs, rs.zipIdx.map fun (r, k) => placesOf t.choices d k z.arity r.head) (by simp [Doing.headsOf])
    simp only at hh
    rcases found_first"""),
("""(fun i _ => by rw [cells]) rs 0
      (fun r hr => ⟨by rw [len, (fits.2 r hr).1.1], (fits.2 r hr).1.2⟩) fits.1
""","""(fun i _ => by rw [cells]) rs 0
      (fun r hr => ⟨by rw [len, (fits.2 r hr).1.1], (fits.2 r hr).1.2⟩) with ⟨m, r, bs, hr, hmatch, hlen, hfound⟩ | ⟨hmatch, hfound⟩
    case inr =>
      -- no rule fits: the run of the language ends here, and the search says the same end
      have stop : run P o.schedule ⟨.transfer z.self ws, k, (M.view s).bal, (M.view s).trace⟩ = ⟨.failed z.self ws, (M.view s).bal, (M.view s).trace⟩ :=
        run_stop (by simp [LoomE4.step, plan, hP, Doing.body, hmatch])
      have unfit : t.unfit (M.view s).cells (n + ruleSize rs) = some (.failed z.self ws) := by
        have hv := valuesFrom_full (cells := (M.view s).cells) ws 0 (fun i _ => by rw [cells, Nat.zero_add])
        rw [len] at hv
        simp [CText.unfit, rowI, rulesRow, rowOf, hh, hfound, num, hv]
      simp only [Doing.code, List.cons_append] at here
      obtain ⟨h, h'⟩ := A.r_unmatched T here _ ready unfit
      rw [stop]
      exact .inr (.inl ⟨_, here.next (by simp only [Machine.line, h]), h'⟩)
"""),
("""      have hh := heads (n + ruleSize rs, rs.zipIdx.map fun (r, k) => placesOf t.choices d k z.arity r.head) (by simp [Doing.headsOf])
      simp only at hh
      simp only [CText.found""","""      simp only [CText.found"""),
)
ed("Right.lean",
("  one : 0 < D.parameters.length\n","  one : 0 < D.parameters.length\n  number : t.numberOf D.name.toList = some F\n"),
("len rfl (by simp [st.here])\n","len rfl (by simp [st.here]) st.number\n"),
("(driven : p.driven t = true) : Stood p","(driven : p.driven t = true) (numbered : p.numbered t = true) : Stood p"),
("  refine ⟨hD, st.2, (fits.2 D hmem).1, has D hmem,","""  have number : t.numberOf D.name.toList = some F := by
    simp only [Source.numbered, List.all_eq_true, decide_eq_true_eq] at numbered
    exact numbered (D, F) (by rw [List.mem_zipIdx_iff_getElem?]; exact hD)
  refine ⟨hD, st.2, (fits.2 D hmem).1, number, has D hmem,"""),
("  obtain ⟨⟨⟨⟨⟨tree, fits⟩, ord⟩, -⟩, -⟩, driven⟩ := laid","  obtain ⟨⟨⟨⟨⟨⟨tree, fits⟩, ord⟩, -⟩, -⟩, driven⟩, numbered⟩ := laid"),
("have st := Source.stood tree has fits ord hE hn driven\n","have st := Source.stood tree has fits ord hE hn driven numbered\n"),
("Source.stood tree has fits ord hD hn driven⟩","Source.stood tree has fits ord hD hn driven numbered⟩"),
)
ed("Begins.lean",("the 26 properties for each rest","the 28 properties for each rest"))
p=L/"Begins.lean"; s=p.read_text(); assert s.count("laid.1.1.1.1.1 laid.1.1.1.1.2")==2
p.write_text(s.replace("laid.1.1.1.1.1 laid.1.1.1.1.2","laid.1.1.1.1.1.1 laid.1.1.1.1.1.2"))
ed("Model.lean",
("  | some (k, xs) => ({ m with cells := fill m.cells (xs.map (·.1)) (xs.map (·.2)) }, some k)\n  | none => ({ m with fault := true }, none)","""  | some (k, xs) => ({ m with cells := fill m.cells (xs.map (·.1)) (xs.map (·.2)) }, some k)
  | none => match (read text).bind fun t => t.unfit m.cells i with
    | some e => ({ m with stop := some e }, none)
    | none => ({ m with fault := true }, none)"""),
("  r_release := by intros; exact ⟨rfl, rfl⟩\n","""  r_unmatched := by
    intro text o t T g i l S s _ e ready unfit
    replace unfit : t.unfit s.m.cells i = some e := unfit
    replace ready : s.m.Ready := ready
    have h1 : ((read text).bind fun t => t.unfit s.m.cells i) = some e := by rw [T.tree]; exact unfit
    have h2 : ((read text).bind fun t => t.found s.m.cells i) = none := by rw [T.tree]; exact unfit_found unfit
    show (modelMatching w text i s.m).2 = none ∧ ((modelMatching w text i s.m).1.limit = true ∨
      (modelMatching w text i s.m).1.Stopped ⟨e, s.m.bal, s.m.trace⟩)
    simp only [modelMatching, h1, h2]
    split
    · exact ⟨rfl, .inl rfl⟩
    · obtain ⟨⟨h1, h2, h3, h4, h5⟩, _⟩ := ready
      exact ⟨rfl, .inr (by simp [Memory.Stopped, h2, h3, h4, h5])⟩
  r_release := by intros; exact ⟨rfl, rfl⟩
"""),
("/-- All suppositions hold for each of them. -/","""/-- Where no rule fits, none is found. -/
theorem unfit_found {t : CText} {cells : Nat → Option Value} {i : Nat} {e : End} (h : t.unfit cells i = some e) : t.found cells i = none := by
  unfold CText.unfit at h
  unfold CText.found
  cases hr : t.rows[i]? with
  | none => rfl
  | some r =>
    simp only [hr, Option.bind_eq_bind, Option.bind_some] at h ⊢
    split at h
    · contradiction
    · next hop =>
      rw [ite_eq_right hop]
      cases hk : r.heads with
      | none => rfl
      | some k =>
        simp only [hk, Option.bind_some] at h ⊢
        cases hl : t.heads.lookup k with
        | none => rfl
        | some hs =>
          simp only [hl, Option.bind_some] at h ⊢
          split at h
          · contradiction
          · assumption

/-- All suppositions hold for each of them. -/"""),
)
# the new text, the audit and the planted faults. HERE: gap.json and gap.c.txt beside this script
import shutil
HERE=Path(__file__).resolve().parent; T=L.parent/"texts"
for n in ("gap.json","gap.c.txt"): shutil.copyfile(HERE/n,T/n)
ed("Ruled.lean",
("Two texts with definitions by rules, as the emitter wrote them, and what the theorem says of each. Both programs are made for the test.","Three texts with definitions by rules, as the emitter wrote them, and what the theorem says of each. The programs are made for the test.\nIn the third a call may fit no rule."),
('text_file Count.text "../texts/count.c.txt"\n','text_file Count.text "../texts/count.c.txt"\ntext_file Gap.text "../texts/gap.c.txt"\n'),
("theorem Two.accepted","""/-- Two rules, and none for a value that isn't of this choice: the run ends there, inside a tuple and perhaps after jumps, with a failure. -/
def Gap.source : Source :=
  ⟨[("peano", 2)], [⟨"main", ["x"], .plain (.op "t" .tup (.cons (.lit "n" "one") (.cons (.op "c" (.call 1) (.cons (.loc "x1" 0) (.cons (.lit "n1" "one") .nil))) .nil)))⟩,
    ⟨"f", ["a", "b"], .ruled [⟨[.con0 ⟨"peano", 2⟩ 0, .var "q"], .loc "q1" 0⟩,
      ⟨[.con1 ⟨"peano", 2⟩ 1 (.var "p"), .var "w"], .op "again" (.call 1) (.cons (.loc "p1" 0) (.cons (.op "s" (.prim .add) (.cons (.loc "w1" 1) (.cons (.lit "o" "one") .nil))) .nil))⟩]⟩]⟩

theorem Two.accepted"""),
("\ntheorem Two.right","theorem Gap.accepted : accepts Gap.text Gap.source = true := by rw [accepts_chars Gap.text.toList_eq]; decide +kernel\n\ntheorem Two.right"),
("text_right _ _ Count.accepted\n","text_right _ _ Count.accepted\ntheorem Gap.right : Right Gap.text Gap.source := text_right _ _ Gap.accepted\n"),
)
ed("../checks/Audit.lean",
("The eighteen programs are those","The nineteen programs are those"),
('("count", Count.source, [("zero", .nat 0), ("one", one)])]','("count", Count.source, [("zero", .nat 0), ("one", one)]), ("gap", Gap.source, [("one", one)])]'),
("programs: the eighteen are","programs: the nineteen are"),
("Count.source ⟨calls, x, ⟨1000, 1000⟩, none⟩ []\n","""Count.source ⟨calls, x, ⟨1000, 1000⟩, none⟩ []
  -- and one in which no rule fits: a failure with the arguments of the last call, unless a stop comes first
  for (x, vs) in [(Value.nat 5, [Value.nat 5, .nat 1]), (.case ⟨"peano", 2⟩ 1 (.case ⟨"peano", 2⟩ 1 (.case option 1 (.nat 1))), [.case option 1 (.nat 1), .nat 3]), (.case ⟨"peano", 2⟩ 0 (.nat 1), [.case ⟨"peano", 2⟩ 0 (.nat 1), .nat 1])] do
    trial Gap.text Gap.source ⟨calls, x, ⟨1000, 1000⟩, none⟩ [({ matching := some 12, fault := true }, .invalid, false), ({ matching := some 12, short := true }, .incomplete, false), ({ matching := some 12 }, .done, true)]
    let all := outcome (Gap.source.program calls) none x ⟨1000, 1000⟩
    unless (repr all.result).pretty == (repr (End.failed 1 vs)).pretty do throwError "another end than a failure"
    for W in List.range 30 do trial Gap.text Gap.source ⟨calls, x, ⟨W, 1000⟩, none⟩ []
    for e in all.trace do for a in [After.beforeQuote, .hold, .commit] do trial Gap.text Gap.source ⟨calls, x, ⟨1000, 1000⟩, some ⟨e.site, e.visit, a, "plan"⟩⟩ []
  for n in [0, 3] do trial Gap.text Gap.source ⟨calls, peano n, ⟨1000, 1000⟩, none⟩ []
"""),
("  -- rules: a head for each parameter, a rule that fits every call, and the arrays","  -- rules: at least one, a head for each parameter, and the arrays"),
("accepts (ownText (rules [last])) (rules [last]) do","accepts (ownText (rules [last])) (rules [last]) && accepts (ownText (rules [first])) (rules [first]) do"),
("for rs in [[], [first], [some1, last]","for rs in [[], [some1, last]"),
("  let own := ownText (rules [first, last])\n","""  -- two definitions of one name: the last line of a failure couldn't tell which of them failed
  let same (n : String) : Source := ⟨[], [⟨"d", ["x"], .plain (.op "c" (.call 1) (.cons (.op "e" (.call 2) one) .nil))⟩, ⟨"f", ["y"], .ruled [first]⟩, ⟨n, ["y"], .ruled [last]⟩]⟩
  unless accepts (ownText (same "g")) (same "g") do throwError "three definitions are refused"
  if accepts (ownText (same "f")) (same "f") then throwError "accepted with two definitions of one name"
  let own := ownText (rules [first, last])
"""),
("rules: eight programs that don't fit","rules: seven programs that don't fit"),
)
ed("../checks/check.py",
("""    ("rules, layout: a definition that may not match passes", SOURCE, "rs.any Ruling.free && rs.all fun r =>", "rs.all fun r =>", RULES, ""),
""","""    ("no rule, layout: a definition without rules passes", SOURCE, "!rs.isEmpty && rs.all fun r =>", "rs.all fun r =>", RULES, ""),
    ("no rule, layout: two definitions may have one name", SOURCE, " && p.driven t && p.numbered t", " && p.driven t", RIGHT, ""),
    ("no rule, supposition: the failure of another definition", ASSUMED, "return .failed (← t.numberOf r.definition)", "return .failed ((← t.numberOf r.definition) + 1)", RULES, ""),
    ("no rule, supposition: the arguments from the second on", ASSUMED, "(← valuesFrom cells r.choice 0)", "(← valuesFrom cells r.choice 1)", RULES, ""),
    ("no rule, supposition: the search is paid", ASSUMED, "Stopped ⟨e, (M.view s).bal, (M.view s).trace⟩)", "Stopped ⟨e, ⟨(M.view s).bal.W - 1, (M.view s).bal.C⟩, (M.view s).trace⟩)", RULES, ""),
    ("no rule, supposition: it isn't there", ASSUMED, "    t.unfit (M.view s).cells i = some e →", "    t.unfit (M.view s).cells i = some e → False →", RULES, ""),
    ("no rule, supposition: it never meets a limit, which is more than is needed", ASSUMED, "(M.matching text o i s).2 = none ∧ ((M.view (M.matching text o i s).1).limit = true ∨\\n      (M", "(M.matching text o i s).2 = none ∧ (False ∨\\n      (M", RULES, ""),
    ("no rule, text: another tag is asked for", "texts/gap.c.txt", "{{3,0},{3,1},{0,0}}", "{{3,0},{3,0},{0,0}}", RULED, "decide"),
"""),
)
