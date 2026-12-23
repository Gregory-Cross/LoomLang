import LoomE3.Names.Translate
/-
The theorem on the two ways of naming values.
-/
namespace LoomE3.Names

/-- THE TRANSLATION. For every document and every allowance the translation of the record is the earlier
record: names, events, prices, balances, end. No hypothesis on the document is needed. -/
theorem translation_gives_old_record (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    translate D (newRun D P σ x k).record = (oldRun D P σ x k).record := by
  have h := run_toOld (D := D) (P := P) (σ := σ) (fresh_start D x k 1)
  rw [start_toOld] at h
  rw [oldRun, h]; rfl

/-- The translation also gives what the earlier rule holds at the end: its counter, its table, and the member
`interned` of each formation. -/
theorem translation_gives_old_table (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    (back D (newRun D P σ x k).trace).table = (oldRun D P σ x k).names := by
  have h := run_toOld (D := D) (P := P) (σ := σ) (fresh_start D x k 1)
  rw [start_toOld] at h
  rw [oldRun, h]; rfl

/-- The old name of each value of a run. -/
def oldName (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) : Name → Name :=
  (back D (newRun D P σ x k).trace).name

/-- THE THEOREM ON NAMES. For every document (program, input, schedule, names of its values) and every
allowance, the run of the earlier rule and the run of the edition have

1. the same events in the same order, with the same sites, visits, rows and prices;
2. the same balances after each event, and at the end;
3. the same end up to names: one map of names, which leaves the names of the document alone, takes the
   new end to the old one, with every value in it and with the operands of a refusal;
4. the same end when the names are dropped, and it is the end of the evaluator without names. -/
theorem two_ways_one_run (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    let o := oldRun D P σ x k
    let n := newRun D P σ x k
    o.trace.map NEvent.base = n.trace.map NEvent.base ∧
    ledger k o.trace.reverse = ledger k n.trace.reverse ∧
    o.bal = n.bal ∧
    o.result = n.result.rename (oldName D P σ x k) ∧
    (∀ d, oldName D P σ x k (.doc d) = .doc d) ∧
    o.erase = n.erase ∧ n.erase = outcome P σ x k := by
  have h := translation_gives_old_record D P σ x k
  have hr : _ = (oldRun D P σ x k).result := congrArg Record.result h
  have hb : _ = (oldRun D P σ x k).bal := congrArg Record.bal h
  have ht : _ = (oldRun D P σ x k).trace := congrArg Record.trace h
  have hbase : (oldRun D P σ x k).trace.map NEvent.base = (newRun D P σ x k).trace.map NEvent.base := by
    rw [← ht]; exact back_base D _
  exact ⟨hbase, ledger_congr (by simp [List.map_reverse, hbase]), hb.symm, hr.symm, fun _ => rfl,
    by rw [oldRun_erase, newRun_erase], newRun_erase D P σ x k⟩

/-- The same, step for step: after any number of steps both runs have ended, or both are in states that
differ in names only. So a run and its record agree at every moment, not just at the end. -/
theorem same_state_after (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (n : Nat) :
    after oldRule D P σ n (nstart D D.table x k) =
      (after newRule D P σ n (nstart D 1 x k)).map (NConfig.toOld D) := by
  rw [← start_toOld D x k 1]; exact after_toOld n (fresh_start D x k 1)

/-- Two naming rules never differ in anything but names, whatever they are. -/
theorem any_two_rules {S T : Type} (R : Rule S) (Q : Rule T) (D E : Catalogue) (m : S) (m' : T) (P : Program)
    (σ : Schedule) (x : Value) (k : Pair) :
    (nrun R D P σ (nstart D m x k)).erase = (nrun Q E P σ (nstart E m' x k)).erase := by
  rw [run_erase, run_erase, nstart_erase, nstart_erase]

end LoomE3.Names
