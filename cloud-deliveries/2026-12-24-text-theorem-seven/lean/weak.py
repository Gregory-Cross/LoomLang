import sys
from pathlib import Path
R=Path(sys.argv[1])/"Text"
def sub(f,*prs):
    p=R/f; s=p.read_text()
    for a,b in prs:
        assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    p.write_text(s)
sub("Assumed.lean",
("""  /-- the balances left, as the member `settled` of the last line says them -/""","""  /-- the balances left, as the member `settled` of the last line of an event says them. (The last line of the record has no such member. Its
  `available`, for the observer `linked-exact`, gives those behind the selected payment, not those at the end.) -/"""),
("""function returns just this. Or the run breaks off at a limit of the computer. (Of lines that never lead to a return this says nothing.) -/""","""function returns this status and leaves the memory so. Or the run breaks off at a limit of the computer. (Of lines that never lead to a return this says nothing.) -/"""),
("(M.view (M.run text o).1).limit = true ∨ M.run text o = r\n","(M.view (M.run text o).1).limit = true ∨\n    M.view (M.run text o).1 = M.view r.1 ∧ (M.run text o).2 = r.2\n"),
("its own. `pass` still has what `a1_hand` put there. Nothing else changes. -/","its own. The values that `a1_hand` put into `pass` are still there. Nothing else changes. -/"),
("{ M.view s' with cells := fun _ => none } ∧ M.pass (M.follow text o s') = M.pass s'","{ M.view s' with cells := fun _ => none } ∧\n    ∀ j v, M.pass s' j = some v → M.pass (M.follow text o s') j = some v"),
("""the value goes into the parameter, and it gives true. With the
  first one the call that was handed over, if one was, is taken. -/""","""the value goes into the parameter, and it gives true. The values
  in the later places of `pass` stay. With the first one the call that was handed over, if one was, is taken. -/"""),
("M.pass (M.call text o (.receive j) s).1 = M.pass s ∧","(∀ k w, k ≠ j → M.pass s k = some w → M.pass (M.call text o (.receive j) s).1 k = some w) ∧"),
("""  /-- And it does so if `root` gave M1_DONE and no limit was met. -/
  r_done : ∀ {text o t}, M.Taken text o t → (M.run text o).2 = .done → (M.view (M.run text o).1).limit = false → M.exit text o = 0
""",""),
("the build the exit is 0. -/","the build `root` comes to its end and gives M1_DONE, so that the record is there. (That the image then ends with exit 0 isn't supposed, and not said.) -/"),
("    ((M.view (M.run text o).1).limit = false → M.exit text o = 0)","    ((M.view (M.run text o).1).limit = false → (M.run text o).2 = .done ∧\n      M.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance))"))
sub("Right.lean",
("""      · rcases A.c_run T h1 with h | h
        · exact .inl h
        · rw [h]; exact .inl h2
      · rcases A.c_run T h1 with h | h
        · exact .inl h
        · rw [h]; exact .inr ⟨rfl, h2⟩""","""      · rcases A.c_run T h1 with h | h
        · exact .inl h
        · rw [h.1]; exact .inl h2
      · rcases A.c_run T h1 with h | h
        · exact .inl h
        · rw [h.1, h.2]; exact .inr ⟨rfl, h2⟩"""),
("    · exact ⟨fun _ => h2, fun h => A.r_done T h1 h⟩","    · exact ⟨fun _ => h2, fun _ => ⟨h1, h2⟩⟩"),
("      (by rw [fol.2]; exact p4) (by","      (fun j v h => fol.2 j v (p4 j v h)) (by"))
s=(R/"Right.lean").read_text()
a=s.index("/-- The arguments go into the parameters, one after another. -/"); b=s.index("/-- A definition begins, called by the block of row i or by its driver")
s=s[:a]+"""/-- The arguments go into the parameters, one after another: the values that `pass` had in these places at the start. -/
theorem receives_beside (A : Assumed M) (T : M.Taken text o t) (vs : Nat → Option Value) : ∀ (js : List Nat) (l : List Stmt) (s : M.State), js.Nodup →
    M.At text o t ((g, js.map (fun j => .orInvalid (.receive j)) ++ l) :: S) s → (M.view s).Calm →
    (∀ j ∈ js, (∃ v, vs j = some v ∧ M.pass s j = some v) ∧ (M.view s).cells j = none) →
    ∃ s', M.At text o t ((g, l) :: S) s' ∧ M.view s' = { M.view s with
      cells := fun j => if j ∈ js then vs j else (M.view s).cells j, next := if 0 ∈ js then 0 else (M.view s).next }
  | [], l, s, _, here, _, _ => ⟨s, here, by simp⟩
  | d :: js, l, s, hn, here, calm, full => by
    rw [List.nodup_cons] at hn
    obtain ⟨⟨v, hd, hv⟩, he⟩ := full d (by simp)
    have rel := A.r_receive T here v calm hv he
    obtain ⟨s', h1, h2⟩ := receives_beside A T vs js l _ hn.2 (at_orInvalid here rel.1) (by rw [rel.2.2]; exact calm) (fun j hj => by
      have hne : j ≠ d := by rintro rfl; exact hn.1 hj
      obtain ⟨⟨w, hw, hp⟩, hc⟩ := full j (by simp [hj])
      refine ⟨⟨w, hw, rel.2.1 j w hne hp⟩, ?_⟩
      rw [rel.2.2]; simp only [put]; rw [ite_eq_right hne]; exact hc)
    refine ⟨s', h1, ?_⟩
    rw [h2, rel.2.2]
    simp only [Memory.mk.injEq, and_true, true_and]
    refine ⟨?_, ?_⟩
    · funext j
      by_cases h : j = d
      · subst h; simp [put, hn.1, hd]
      · by_cases h' : j ∈ js <;> simp [put, h, h']
    · by_cases h : (0 : Nat) = d
      · subst h; simp
      · by_cases h' : 0 ∈ js <;> simp [h, h', Ne.symm h]

"""+s[b:]; (R/"Right.lean").write_text(s)
sub("Model.lean",("c_run := by intro text o t T r h; exact .inr (model_run T h)","c_run := by intro text o t T r h; rw [show (model w).run text o = r from model_run T h]; exact .inr ⟨rfl, rfl⟩"),
("  c_follow := by intros; exact ⟨rfl, rfl⟩","  c_follow := by intros; exact ⟨rfl, fun _ _ h => h⟩"),
("    refine ⟨rfl, rfl, ?_⟩\n    show (modelCall w text o (.receive j)","    refine ⟨rfl, fun _ _ _ h => h, ?_⟩\n    show (modelCall w text o (.receive j)"),
("""  r_done := by
    intro text o t T h1 h2
    show (if (modelRun w text o).2 = .done ∧ (modelRun w text o).1.m.limit = false then 0 else 3) = 0
    exact ite_eq_left ⟨h1, h2⟩
""",""),
("/-! ## One never meets a limit","""/-- And these machines end with exit 0 if `root` gave M1_DONE without a limit. -/
theorem model_done {w text o} (h1 : ((model w).run text o).2 = .done) (h2 : ((model w).view ((model w).run text o).1).limit = false) : (model w).exit text o = 0 :=
  ite_eq_left ⟨h1, h2⟩

/-! ## One never meets a limit"""))
sub("Begins.lean",("→ C.last text s = some .report → t.grounds s = 1\n","→ C.last text s = some .report → t.grounds s ≠ 0\n"),
("a report says a ground. (There is just one, since `if (grounds>1)` ends with exit 2.) -/","a report says that there is a ground. (There is just one, since `if (grounds>1)` ends with exit 2; nobody needs that here.) -/"),
("  rw [A.s_report ht ⟨p, laid⟩ done h] at none; cases none","  exact A.s_report ht ⟨p, laid⟩ done h none"),
("    split at last\n    · assumption\n    · cases last","    split at last\n    · next h => rw [h]; decide\n    · cases last"),
("Bool.and_self]) trivial).2 strong_limit","Bool.and_self]) trivial).2 strong_limit\n  replace this : strong.exit text o = 0 := model_done this.1 strong_limit"),
("the 26 properties for each rest","the properties of `Assumed` for each rest"))
p=R.parent/"checks/Audit.lean"; s=p.read_text(); a="  exact ⟨r.2 strong_limit, r.1 (r.2 strong_limit)⟩"; assert s.count(a)==1; p.write_text(s.replace(a,"  have e : strong.exit text o = 0 := model_done (r.2 strong_limit).1 strong_limit\n  exact ⟨e, r.1 e⟩"))
