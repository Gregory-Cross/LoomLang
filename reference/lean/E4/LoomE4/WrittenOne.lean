import LoomE4.WrittenStart
import LoomE4.Run
/-
No file says two starts (`one`). With `right`: if the reader hands over a start for a file, the file says this one and no other (`exactly`).
-/
namespace LoomE4.Written
open Decode (J)

theorem Has.one {t : J} {k : String} {v w : J} (h : Has t k v) (h' : Has t k w) : v = w := by
  obtain ⟨l, rfl, h⟩ := h
  exact Option.some.inj (h.symm.trans (has_obj.1 h'))

theorem Names.Choice.one {N : Names} {name : String} {c d : LoomE4.Choice} (h : N.Choice name c) (h' : N.Choice name d) : c = d :=
  (List.cons.inj (h.symm.trans h')).1

theorem Binds.one {scope b i j} (h : Binds scope b i) (h' : Binds scope b j) : i = j := (h' i).1 ((h i).2 rfl)

theorem arr_ne {a b : String} {l m : List J} (h : a ≠ b) : J.arr (.str a :: l) ≠ J.arr (.str b :: m) := by
  intro e; injection e with e; injection e with e; injection e with e; exact h e

theorem strs_inj {l m : List String} (h : l.map J.str = m.map J.str) : l = m :=
  List.map_inj_right (fun _ _ e => by injection e) |>.1 h

theorem Stands.one {pool r x} (h : Stands pool r x) : ∀ y, Stands pool r y → x = y := by
  induction h with
  | number h =>
    intro y h'; cases h' with
    | number h2 => cases h.one h2; rfl
    | digits h2 | tuple h2 | case h2 => cases h.one h2
  | digits h _ hs =>
    intro y h'; cases h' with
    | digits h2 _ hs2 =>
      cases h.one h2
      rw [toDigits_inj (by decide) (by decide) (List.reverse_inj.1 (hs.symm.trans hs2))]
    | number h2 => cases h.one h2
    | tuple h2 | case h2 => exact absurd (h.one h2) (arr_ne (by decide))
  | @tuple r part h each ih =>
    intro y h'; cases h' with
    | @tuple _ part' h2 each2 =>
      have e := h.one h2
      simp only [J.arr.injEq, List.cons.injEq, and_true, true_and] at e
      have : ∀ (p q : List (String × Value)), (p.map fun p => J.str p.1) = (q.map fun p => J.str p.1) → (∀ a ∈ p, ∀ y, Stands pool a.1 y → a.2 = y) → (∀ a ∈ q, Stands pool a.1 a.2) → p = q := by
        intro p
        induction p with
        | nil => intro q e _ _; cases q with | nil => rfl | cons => cases e
        | cons a p ihp =>
          intro q e h1 h2
          cases q with
          | nil => cases e
          | cons b q =>
            simp only [List.map_cons, List.cons.injEq, J.str.injEq] at e
            obtain ⟨e1, e2⟩ := e
            rw [ihp q e2 (fun a m => h1 a (.tail _ m)) fun a m => h2 a (.tail _ m)]
            have := h1 a (.head _) b.2 (e1 ▸ h2 b (.head _))
            rw [show a = b from Prod.ext e1 this]
      rw [this part part' e ih each2]
    | number h2 => cases h.one h2
    | digits h2 | case h2 => exact absurd (h.one h2) (arr_ne (by decide))
  | case h hx ih =>
    intro y h'; cases h' with
    | case h2 hx2 => cases h.one h2; rw [ih _ hx2]
    | number h2 => cases h.one h2
    | digits h2 | tuple h2 => exact absurd (h.one h2) (arr_ne (by decide))

theorem Says.name {N f sites scope t e} (h : Says N f sites scope t e) : ∃ o, t = .str o := by cases h <;> exact ⟨_, rfl⟩

/-- Two rules for one site would need two contents of it. -/
macro "other " h:ident : tactic => `(tactic| (rename Has _ _ _ => h2; exact absurd (($h).one h2) (arr_ne (by decide))))

mutual
theorem Says.one {N f sites scope t e} (h : Says N f sites scope t e) : ∀ e', Says N f sites scope t e' → e = e' := by
  intro e' h'
  match h with
  | .loc h hb =>
    cases h' with
    | loc h2 hb2 => cases h.one h2; rw [hb.one hb2]
    | _ => other h
  | .lit h hx =>
    cases h' with
    | lit h2 hx2 => cases h.one h2; rw [hx.one _ hx2]
    | _ => other h
  | .letIn h ha hb =>
    cases h' with
    | letIn h2 ha2 hb2 => cases h.one h2; rw [ha.one _ ha2, hb.one _ hb2]
    | _ => other h
  | .call h hg hs =>
    cases h' with
    | call h2 hg2 hs2 => cases h.one h2; cases hg.symm.trans hg2; rw [hs.one _ hs2]
    | _ => other h
  | .tup h hs =>
    cases h' with
    | tup h2 hs2 => cases h.one h2; rw [hs.one _ hs2]
    | _ => other h
  | .cas h hc ha =>
    cases h' with
    | cas h2 hc2 ha2 => cases h.one h2; rw [hc.one hc2, ha.one _ ha2]
    | _ => other h
  | .caseOf h hc ha hs =>
    cases h' with
    | caseOf h2 hc2 ha2 hs2 => cases h.one h2; rw [hc.one hc2, ha.one _ ha2, hs.one _ hs2]
    | caseElse h2 hc2 ha2 hs2 he2 => cases h.one h2; obtain ⟨_, e⟩ := he2.name; cases e
    | _ => other h
  | .caseElse h hc ha hs he =>
    cases h' with
    | caseOf h2 hc2 ha2 hs2 => cases h.one h2; obtain ⟨_, e⟩ := he.name; cases e
    | caseElse h2 hc2 ha2 hs2 he2 => cases h.one h2; rw [hc.one hc2, ha.one _ ha2, hs.one _ hs2, he.one _ he2]
    | _ => other h
  | .prim h ho hl hr =>
    cases h' with
    | prim h2 ho2 hl2 hr2 => cases h.one h2; cases ho.symm.trans ho2; rw [hl.one _ hl2, hr.one _ hr2]
    | _ => other h
  | .len h ha =>
    cases h' with
    | len h2 ha2 => cases h.one h2; rw [ha.one _ ha2]
    | _ => other h
  | .get h ha hb =>
    cases h' with
    | get h2 ha2 hb2 => cases h.one h2; rw [ha.one _ ha2, hb.one _ hb2]
    | _ => other h
theorem SaysAll.one {N f sites scope ts es} (h : SaysAll N f sites scope ts es) : ∀ es', SaysAll N f sites scope ts es' → es = es' := by
  intro es' h'
  match h with
  | .nil => cases h'; rfl
  | .cons h hs => cases h' with | cons h2 hs2 => rw [h.one _ h2, hs.one _ hs2]
theorem SaysArms.one {N f sites scope own i ts es} (h : SaysArms N f sites scope own i ts es) : ∀ es', SaysArms N f sites scope own i ts es' → es = es' := by
  intro es' h'
  match h with
  | .nil => cases h'; rfl
  | .cons h hs => cases h' with | cons h2 hs2 => rw [h.one _ h2, hs.one _ hs2]
end

theorem SaysPattern.one {N t p xs} (h : SaysPattern N t p xs) : ∀ p' xs', SaysPattern N t p' xs' → p = p' ∧ xs = xs' := by
  induction h with
  | var =>
    intro _ _ h
    generalize e : J.arr _ = u at h
    cases h <;> simp at e
    subst e; exact ⟨rfl, rfl⟩
  | con0 hc =>
    intro _ _ h
    generalize e : J.arr _ = u at h
    cases h <;> simp at e
    rename_i hc2; obtain ⟨rfl, rfl⟩ := e; exact ⟨by rw [hc.one hc2], rfl⟩
  | con1 hc h ih =>
    intro _ _ h
    generalize e : J.arr _ = u at h
    cases h <;> simp at e
    rename_i hc2 h2; obtain ⟨rfl, rfl, rfl⟩ := e; obtain ⟨rfl, rfl⟩ := ih _ _ h2; exact ⟨by rw [hc.one hc2], rfl⟩

theorem SaysPatterns.one {N ts ps xs} (h : SaysPatterns N ts ps xs) : ∀ ps' xs', SaysPatterns N ts ps' xs' → ps = ps' ∧ xs = xs' := by
  induction h with
  | nil => intro _ _ h; cases h; exact ⟨rfl, rfl⟩
  | cons h _ ih => intro _ _ h'; cases h' with | cons h2 hs2 => obtain ⟨rfl, rfl⟩ := h.one _ _ h2; obtain ⟨rfl, rfl⟩ := ih _ _ hs2; exact ⟨rfl, rfl⟩

theorem SaysRule.one {N f sites i t r r'} (h : SaysRule N f sites i t r) (h' : SaysRule N f sites i t r') : r = r' := by
  obtain ⟨ps, xs, b, h1, h2, h3, _, h4⟩ := h
  obtain ⟨ps', xs', b', k1, k2, k3, _, k4⟩ := h'
  cases h1.one k1; cases h2.one k2
  obtain ⟨e, rfl⟩ := h3.one _ _ k3
  cases r; cases r'; cases e; cases h4.one _ k4; rfl

theorem SaysRules.one {N f sites i ts rs} (h : SaysRules N f sites i ts rs) : ∀ rs', SaysRules N f sites i ts rs' → rs = rs' := by
  induction h with
  | nil => intro _ h; cases h; rfl
  | cons h _ ih => intro _ h'; cases h' with | cons h2 hs2 => rw [h.one h2, ih _ hs2]

theorem SaysDefinition.one {N f t D D'} (h : SaysDefinition N f t D) (h' : SaysDefinition N f t D') : D = D' := by
  cases h with
  | plain hp hs hr h =>
    cases h' with
    | plain hp2 hs2 hr2 h2 =>
      have := hp.one hp2
      simp only [J.arr.injEq] at this
      cases strs_inj this; cases hs.one hs2; cases hr.one hr2; rw [h.one _ h2]
    | ruled _ _ _ no => exact absurd hr (no _)
  | ruled hp hs hr no h =>
    cases h' with
    | plain _ _ hr2 => exact absurd hr2 (no _)
    | ruled hp2 hs2 hr2 _ h2 =>
      have := hp.one hp2
      simp only [J.arr.injEq] at this
      cases strs_inj this; cases hs.one hs2; cases hr.one hr2; rw [h.one _ h2]

theorem SaysDefinitions.one {N ts Ds} (h : SaysDefinitions N ts Ds) : ∀ Ds', SaysDefinitions N ts Ds' → Ds = Ds' := by
  induction h with
  | nil => intro _ h; cases h; rfl
  | cons h _ ih => intro _ h'; cases h' with | cons h2 hs2 => rw [h.one h2, ih _ hs2]

theorem SaysChoices.one {t cs ds} (h : SaysChoices t cs) (h' : SaysChoices t ds) : cs = ds := by
  cases h with
  | object =>
    generalize e : J.obj _ = u at h'
    cases h' with
    | object => exact List.map_inj_right (fun a b e => by cases a; cases b; cases e; rfl) |>.1 (J.obj.inj e)
    | list => cases e
  | list =>
    generalize e : J.arr _ = u at h'
    cases h' with
    | list => exact List.map_inj_right (fun a b e => by cases a; cases b; cases e; rfl) |>.1 (J.arr.inj e)
    | object => cases e

theorem SaysSchedule.one {t σ τ} (h : SaysSchedule t σ) (h' : SaysSchedule t τ) : σ = τ := by
  cases h with
  | never => cases h' with | never => rfl | «at» h => obtain ⟨_, e, _⟩ := h; cases e
  | «at» h1 h2 h3 h4 =>
    cases h' with
    | never => obtain ⟨_, e, _⟩ := h1; cases e
    | «at» k1 k2 k3 k4 => cases h1.one k1; cases h2.one k2; cases h4.one k4; cases h3.symm.trans k3; rfl

theorem SaysStart.one {t s s'} (h : SaysStart t s) (h' : SaysStart t s') : s = s' := by
  obtain ⟨⟨N, prog, decl, main, ctx, ds, pr, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11, a12, a13⟩, ⟨p, hd, ad, r, b1, b2, b3, b4, b5⟩, ⟨g, c1, c2, c3⟩, ⟨x, sc, d1, d2, d3⟩⟩ := h
  obtain ⟨⟨N', prog', decl', main', ctx', ds', pr', a1', a2', a3', a4', a5', a6', a7', a8', a9', a10', a11', a12', a13'⟩, ⟨p', hd', ad', r', b1', b2', b3', b4', b5'⟩, ⟨g', c1', c2', c3'⟩, ⟨x', sc', d1', d2', d3'⟩⟩ := h'
  obtain ⟨⟨declared, defs, entry⟩, input, ⟨W, C⟩, σ⟩ := s
  obtain ⟨⟨declared', defs', entry'⟩, input', ⟨W', C'⟩, σ'⟩ := s'
  obtain ⟨ch, po, de, la⟩ := N
  obtain ⟨ch', po', de', la'⟩ := N'
  dsimp only at *
  cases a1.one a1'; cases a2.one a2'; cases a4.one a4'; cases a6.one a6'; cases a7.one a7'
  cases a9.one a9'; cases a10.one a10'; cases a11.one a11'; cases a12.one a12'
  subst a8 a8' a13 a13'
  cases a3.one _ a3'; cases a5.symm.trans a5'
  cases b1.one b1'; cases b2.one b2'; cases b3.one b3'; cases b4.one b4'; cases b5.one _ b5'
  cases c1.one c1'; cases c2.one c2'; cases c3.one c3'
  cases d1.one d1'; cases d2.one d2'; cases d3.one d3'
  rfl

/-- THEOREM. No file says two starts. -/
theorem one {bytes : ByteArray} {s s' : Start} (h : FileSays bytes s) (h' : FileSays bytes s') : s = s' := by
  obtain ⟨t, h1, h2⟩ := h
  obtain ⟨t', h1', h2'⟩ := h'
  cases h1.one h1'
  exact h2.one h2'

/-- THEOREM. If the reader hands over a start for a file, then this start is what the file says, and the file says no other. -/
theorem exactly {bytes : ByteArray} {a : Decode.Start} (h : Admits bytes a) (s : Start) : FileSays bytes s ↔ s = start a :=
  ⟨fun hs => one hs (right h), fun e => e ▸ right h⟩

/-- A run of what the reader hands over for these bytes. -/
def FileRuns (bytes : ByteArray) (o : Outcome) : Prop := ∃ a, Admits bytes a ∧ Runs a.program a.schedule a.input a.allowance o

/-- THEOREM. A run of a file is a run of the program that the file says, on its input, with its allowance and under its schedule. -/
theorem run_of_file {bytes : ByteArray} {s : Start} (hs : FileSays bytes s) {o : Outcome} (h : FileRuns bytes o) :
    Runs s.program s.schedule s.input s.allowance o := by
  obtain ⟨a, ha, hr⟩ := h
  rw [(exactly ha s).1 hs]; exact hr

end LoomE4.Written
