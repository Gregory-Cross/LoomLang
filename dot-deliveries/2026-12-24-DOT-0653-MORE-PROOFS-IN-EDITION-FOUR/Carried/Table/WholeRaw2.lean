import Carried.Table.WholeRaw
namespace LoomE4.TableShelf
set_option maxRecDepth 10000
set_option linter.unusedSimpArgs false

theorem noList_nat (n : Nat) (t a : Value) :
    program.value 2 [t,.nat n]=none ∧ program.value 3 [t,.nat n,a]=none := by apply noListFit <;> rfl
theorem noList_tuple (xs : List Value) (t a : Value) :
    program.value 2 [t,.tuple xs]=none ∧ program.value 3 [t,.tuple xs,a]=none := by apply noListFit <;> rfl

theorem empty_eq (r : Value) (h : isEmpty r=true) : r=.empty := by
  cases r with
  | nat n=>simp [isEmpty] at h
  | case c j p=>simp [isEmpty] at h
  | tuple xs=>cases xs <;> simp_all [isEmpty,Value.empty]

theorem writes_raw (t ls : Value) : program.value 2 [t,ls]=rawWrites t ls := by
  cases ls with
  | nat n=>simpa [rawWrites] using (noList_nat n t .empty).1
  | tuple xs=>simpa [rawWrites] using (noList_tuple xs t .empty).1
  | case c j r =>
    by_cases hc:c=⟨"list",2⟩
    · subst c
      cases j with
      | zero =>
        cases h:isEmpty r with
        | true =>
          rw [empty_eq r h];exact writes_end t
        | false =>
          have hh:program.value 2 [t,.case ⟨"list",2⟩ 0 r]=none :=
            (noListFit _ t .empty (noCon0_nonempty h) (by simp [Pattern.fit])).1
          simpa [rawWrites,h] using hh
      | succ j =>
        cases j with
        | zero =>
          cases r with
          | nat n=>exact writes_short t (.nat n) rfl
          | case c j r=>exact writes_short t (.case c j r) rfl
          | tuple xs=>
            cases xs with
            | nil=>exact writes_short t (.tuple []) rfl
            | cons k xs =>
              cases xs with
              | nil=>exact writes_short t (.tuple [k]) rfl
              | cons v xs =>
                cases xs with
                | nil=>exact writes_short t (.tuple [k,v]) rfl
                | cons tail rest=>
                  rw [show Value.case ⟨"list",2⟩ 1 (.tuple (k::v::tail::rest)) =
                    cell 1 (.tuple (k::v::tail::rest)) from rfl,writes_cell]
                  simp only [get,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,
                    cell,rawWrites,ite_true]
                  cases hh:rawChange t k v with
                  | none=>rfl
                  | some w=>exact writes_raw w tail
        | succ j =>
          have hh:= (noListFit (.case ⟨"list",2⟩ (j+2) r) t .empty
            (noCon0 (by omega) r) (by simp [Pattern.fit])).1
          simpa [rawWrites] using hh
    · have hh:program.value 2 [t,.case c j r]=none :=
        (noListFit _ t .empty (noCon0_other (Ne.symm hc) r) (by simp [Pattern.fit,Ne.symm hc])).1
      cases j with
      | zero=>simpa [rawWrites,hc] using hh
      | succ j=>cases j with
        | zero=>cases r with
          | nat n=>simpa [rawWrites] using hh
          | case c j r=>simpa [rawWrites] using hh
          | tuple xs=>cases xs with
            | nil=>simpa [rawWrites] using hh
            | cons k xs=>cases xs with
              | nil=>simpa [rawWrites] using hh
              | cons v xs=>cases xs <;> simpa [rawWrites,hc] using hh
        | succ j=>simpa [rawWrites] using hh
termination_by sizeOf ls

theorem reads_raw (t ls a : Value) : program.value 3 [t,ls,a]=rawReads t a ls := by
  cases ls with
  | nat n=>simpa [rawReads] using (noList_nat n t a).2
  | tuple xs=>simpa [rawReads] using (noList_tuple xs t a).2
  | case c j r =>
    by_cases hc:c=⟨"list",2⟩
    · subst c
      cases j with
      | zero =>
        cases h:isEmpty r with
        | true =>
          rw [empty_eq r h];exact reads_end t a
        | false =>
          have hh:program.value 3 [t,.case ⟨"list",2⟩ 0 r,a]=none :=
            (noListFit _ t a (noCon0_nonempty h) (by simp [Pattern.fit])).2
          simpa [rawReads,h] using hh
      | succ j =>
        cases j with
        | zero =>
          cases r with
          | nat n=>exact reads_short t (.nat n) a rfl
          | case c j r=>exact reads_short t (.case c j r) a rfl
          | tuple xs=>
            cases xs with
            | nil=>exact reads_short t (.tuple []) a rfl
            | cons k xs =>
              cases xs with
              | nil=>exact reads_short t (.tuple [k]) a rfl
              | cons tail rest =>
                rw [show Value.case ⟨"list",2⟩ 1 (.tuple (k::tail::rest)) =
                    cell 1 (.tuple (k::tail::rest)) from rfl,reads_cell]
                simp only [get,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,
                    cell,rawReads,ite_true]
                cases hh:rawRead t k with
                | none=>rfl
                | some v=>exact reads_raw t tail ((primEvent .add a v).2)
        | succ j =>
          have hh := (noListFit (.case ⟨"list",2⟩ (j+2) r) t a
            (noCon0 (by omega) r) (by simp [Pattern.fit])).2
          simpa [rawReads] using hh
    · have hh : program.value 3 [t,.case c j r,a]=none :=
        (noListFit _ t a (noCon0_other (Ne.symm hc) r) (by simp [Pattern.fit,Ne.symm hc])).2
      cases j with
      | zero=>simpa [rawReads,hc] using hh
      | succ j=>cases j with
        | zero=>cases r with
          | nat n=>simpa [rawReads] using hh
          | case c j r=>simpa [rawReads] using hh
          | tuple xs=>cases xs with
            | nil=>simpa [rawReads] using hh
            | cons k xs=>cases xs <;> simpa [rawReads,hc] using hh
        | succ j=>simpa [rawReads] using hh
termination_by sizeOf ls

def initial (n : Value) : Value :=
  match n with
  | .nat d => rawZeros d (leaf (.nat 0))
  | _ => .none
def rawMain (x : Value) : Option Value :=
  (rawWrites (initial (get x 0)) (get x 1)).bind fun t => rawReads t (.nat 0) (get x 2)

theorem main_raw (x : Value) : program.value 0 [x]=rawMain x := by
  rw [main_raw_step,rawMain]
  cases h:get x 0 with
  | nat n => rw [zeros_nat];simp [initial,writes_raw,reads_raw]
  | case c j p => rw [zeros_not_nat _ _ (by simp)];simp [initial,writes_raw,reads_raw]
  | tuple xs => rw [zeros_not_nat _ _ (by simp)];simp [initial,writes_raw,reads_raw]

theorem ordinaryReturned {x v σ k o} (h : Runs program σ x k o) (hr : o.result=.returned v) :
    rawMain x=some v := by
  rw [← main_raw];exact value_of_run h hr

theorem returned_iff (x v : Value) :
    rawMain x=some v ↔ ∃ p, Returns program x v p ∧ ∀ q,Returns program x v q → q=p := by
  rw [← main_raw]
  constructor
  · intro h
    obtain ⟨p,hp⟩:=returns_of_value (P:=program) h
    exact ⟨p,hp,fun q hq=>(Returns.unique hq hp).2⟩
  · rintro ⟨p,hp,_⟩
    obtain ⟨o,ho,_,hr,_⟩ := hp p
    exact value_of_run ho (hr ⟨Nat.le_refl _,Nat.le_refl _⟩).1

end LoomE4.TableShelf
