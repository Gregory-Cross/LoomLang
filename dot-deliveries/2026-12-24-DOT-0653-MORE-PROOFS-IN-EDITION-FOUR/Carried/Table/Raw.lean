import Carried.Table.Copy
namespace LoomE4.TableShelf
open LoomE4
set_option maxRecDepth 10000
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 1000000
def leaf (v : Value) : Value := .case ⟨"leaf",1⟩ 0 v
def way (j : Nat) (v : Value) : Value := .case ⟨"way",5⟩ j v
def cell (j : Nat) (v : Value) : Value := .case ⟨"list",2⟩ j v
def get (t : Value) (i : Nat) := (getEvent t (.nat i)).2

def isEmpty : Value → Bool
  | .tuple [] => true
  | _ => false

def rawRead (t : Value) : Value → Option Value
  | .case c j payload =>
    if c = ⟨"way",5⟩ then
      if j=0 then
        if isEmpty payload then
          match t with
          | .case c' 0 v => if c'=⟨"leaf",1⟩ then some v else none
          | _ => none
        else none
      else if j≤4 then rawRead (get t (j-1)) payload else none
    else none
  | _ => none
def rawChange (t : Value) (k : Value) (v : Value) : Option Value :=
  match k with
  | .case c j payload =>
    if c = ⟨"way",5⟩ then
      if j=0 then
        if isEmpty payload then
          match t with
          | .case c' 0 _ => if c'=⟨"leaf",1⟩ then some (leaf v) else none
          | _ => none
        else none
      else if j≤4 then
        (rawChange (get t (j-1)) payload v).map fun t' =>
          .tuple (([0,1,2,3] : List Nat).map fun i=>if i=j-1 then t' else get t i)
      else none
    else none
  | _ => none

theorem read_end {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) (t : Value) : P.value f [t, way 0 .empty] = rawRead t (way 0 .empty) := by
  rw [readDef_value hP,readBody]
  cases t with
  | nat n => simp [way,rawRead,isEmpty,firstMatch,fitHead,Pattern.fit,Value.empty]
  | tuple vs => simp [way,rawRead,isEmpty,firstMatch,fitHead,Pattern.fit,Value.empty]
  | case c j v =>
    by_cases hc:c=⟨"leaf",1⟩
    · subst c; cases j <;> simp [way,rawRead,isEmpty,firstMatch,fitHead,Pattern.fit,ev,Value.empty]
    · cases j <;> simp [way,rawRead,isEmpty,Pattern.fit,fitHead,firstMatch,hc,Ne.symm hc,Value.empty]

theorem noCon0 {c c' : Choice} {j j' : Nat} (hne : j ≠ j') (v : Value) :
    Pattern.fit (.con0 c j) (.case c' j' v) = none := by
  cases v with
  | nat n => rfl
  | case c j v => rfl
  | tuple vs => cases vs <;> simp [Pattern.fit,hne]

theorem fitHead_badSecond (p q : Pattern) (ps : List Pattern) (x y : Value) (vs : List Value)
    (h : q.fit y = none) : fitHead (p::q::ps) (x::y::vs) = none := by
  simp [fitHead,h]

theorem read0 {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) (t k : Value) : P.value f [t,way 1 k] = P.value f [get t 0,k] := by
  rw [readDef_value hP,readBody]
  have h : Pattern.fit (.con0 ⟨"way",5⟩ 0) (way 1 k) = none := noCon0 (by decide) k
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h]
  simp [way,firstMatch,fitHead,Pattern.fit,ev,evs,get]
theorem read1 {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) (t k : Value) : P.value f [t,way 2 k] = P.value f [get t 1,k] := by
  rw [readDef_value hP,readBody]
  have h : Pattern.fit (.con0 ⟨"way",5⟩ 0) (way 2 k) = none := noCon0 (by decide) k
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h]
  simp [way,firstMatch,fitHead,Pattern.fit,ev,evs,get]
theorem read2 {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) (t k : Value) : P.value f [t,way 3 k] = P.value f [get t 2,k] := by
  rw [readDef_value hP,readBody]
  have h : Pattern.fit (.con0 ⟨"way",5⟩ 0) (way 3 k) = none := noCon0 (by decide) k
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h]
  simp [way,firstMatch,fitHead,Pattern.fit,ev,evs,get]
theorem read3 {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) (t k : Value) : P.value f [t,way 4 k] = P.value f [get t 3,k] := by
  rw [readDef_value hP,readBody]
  have h : Pattern.fit (.con0 ⟨"way",5⟩ 0) (way 4 k) = none := noCon0 (by decide) k
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h]
  simp [way,firstMatch,fitHead,Pattern.fit,ev,evs,get]

theorem change_end {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) (t v : Value) : P.value g [t, way 0 .empty,v] = rawChange t (way 0 .empty) v := by
  rw [changeDef_value hP,changeBody]
  cases t with
  | nat n => simp [way,rawChange,isEmpty,firstMatch,fitHead,Pattern.fit,Value.empty]
  | tuple vs => simp [way,rawChange,isEmpty,firstMatch,fitHead,Pattern.fit,Value.empty]
  | case c j w =>
    by_cases hc:c=⟨"leaf",1⟩
    · subst c; cases j <;> simp [way,rawChange,isEmpty,firstMatch,fitHead,Pattern.fit,ev,Value.empty,leaf]
    · cases j <;> simp [way,rawChange,isEmpty,Pattern.fit,fitHead,firstMatch,hc,Ne.symm hc,Value.empty]

theorem change0 {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) (t k v : Value) :
    P.value g [t,way 1 k,v] = (P.value g [get t 0,k,v]).map (fun w => .tuple [w, get t 1, get t 2, get t 3]) := by
  rw [changeDef_value hP,changeBody]
  have h : Pattern.fit (.con0 ⟨"way",5⟩ 0) (way 1 k) = none := noCon0 (by decide) k
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h]
  simp [way,firstMatch,fitHead,Pattern.fit,ev,evs,get]
  cases P.value g [(getEvent t (.nat 0)).2,k,v] <;> rfl

theorem change1 {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) (t k v : Value) :
    P.value g [t,way 2 k,v] = (P.value g [get t 1,k,v]).map (fun w => .tuple [get t 0, w, get t 2, get t 3]) := by
  rw [changeDef_value hP,changeBody]
  have h : Pattern.fit (.con0 ⟨"way",5⟩ 0) (way 2 k) = none := noCon0 (by decide) k
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h]
  simp [way,firstMatch,fitHead,Pattern.fit,ev,evs,get]
  cases P.value g [(getEvent t (.nat 1)).2,k,v] <;> rfl

theorem change2 {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) (t k v : Value) :
    P.value g [t,way 3 k,v] = (P.value g [get t 2,k,v]).map (fun w => .tuple [get t 0, get t 1, w, get t 3]) := by
  rw [changeDef_value hP,changeBody]
  have h : Pattern.fit (.con0 ⟨"way",5⟩ 0) (way 3 k) = none := noCon0 (by decide) k
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h]
  simp [way,firstMatch,fitHead,Pattern.fit,ev,evs,get]
  cases P.value g [(getEvent t (.nat 2)).2,k,v] <;> rfl

theorem change3 {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) (t k v : Value) :
    P.value g [t,way 4 k,v] = (P.value g [get t 3,k,v]).map (fun w => .tuple [get t 0, get t 1, get t 2, w]) := by
  rw [changeDef_value hP,changeBody]
  have h : Pattern.fit (.con0 ⟨"way",5⟩ 0) (way 4 k) = none := noCon0 (by decide) k
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h]
  simp [way,firstMatch,fitHead,Pattern.fit,ev,evs,get]
  cases P.value g [(getEvent t (.nat 3)).2,k,v] <;> rfl


theorem noCon0_other {c c' : Choice} {j j' : Nat} (hne : c ≠ c') (v : Value) :
    Pattern.fit (.con0 c j) (.case c' j' v) = none := by
  cases v with
  | nat n => rfl
  | case c j v => rfl
  | tuple vs => cases vs <;> simp [Pattern.fit,hne]
theorem noCon0_nonempty {c c' : Choice} {j j' : Nat} {v : Value} (h : isEmpty v = false) :
    Pattern.fit (.con0 c j) (.case c' j' v) = none := by
  cases v with
  | nat n => rfl
  | case c j v => rfl
  | tuple vs => cases vs <;> simp [isEmpty,Pattern.fit] at h ⊢

theorem noKeyFit {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) (k : Value)
    (h0 : Pattern.fit (.con0 ⟨"way",5⟩ 0) k = none)
    (h1 : ∀ j, 1≤j → j≤4 → Pattern.fit (.con1 ⟨"way",5⟩ j .var) k=none) (t : Value) :
    P.value f [t,k] = none := by
  rw [readDef_value hP,readBody]
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h0,fitHead_badSecond _ _ _ _ _ _ (h1 1 (by decide) (by decide)),
    fitHead_badSecond _ _ _ _ _ _ (h1 2 (by decide) (by decide)),fitHead_badSecond _ _ _ _ _ _ (h1 3 (by decide) (by decide)),
    fitHead_badSecond _ _ _ _ _ _ (h1 4 (by decide) (by decide)),Option.bind_none]
theorem noKeyFit' {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) (k : Value)
    (h0 : Pattern.fit (.con0 ⟨"way",5⟩ 0) k = none)
    (h1 : ∀ j, 1≤j → j≤4 → Pattern.fit (.con1 ⟨"way",5⟩ j .var) k=none) (t v : Value) :
    P.value g [t,k,v] = none := by
  rw [changeDef_value hP,changeBody]
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h0,fitHead_badSecond _ _ _ _ _ _ (h1 1 (by decide) (by decide)),
    fitHead_badSecond _ _ _ _ _ _ (h1 2 (by decide) (by decide)),fitHead_badSecond _ _ _ _ _ _ (h1 3 (by decide) (by decide)),
    fitHead_badSecond _ _ _ _ _ _ (h1 4 (by decide) (by decide)),Option.bind_none]

theorem read_raw_any {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) (t k : Value) : P.value f [t,k] = rawRead t k := by
  cases k with
  | nat x => simpa [rawRead] using noKeyFit hP (.nat x) rfl (fun _ _ _ => rfl) t
  | tuple xs => simpa [rawRead] using noKeyFit hP (.tuple xs) rfl (fun _ _ _ => rfl) t
  | case c j r =>
    by_cases hc:c=⟨"way",5⟩
    · subst c
      by_cases hz:j=0
      · subst j
        cases h:isEmpty r with
        | true =>
          have hr:r=.empty := by cases r with
            | nat n => simp [isEmpty] at h
            | case c j v => simp [isEmpty] at h
            | tuple vs => cases vs <;> simp_all [isEmpty,Value.empty]
          rw [hr];exact read_end hP t
        | false =>
          have hh := noKeyFit hP (.case ⟨"way",5⟩ 0 r) (noCon0_nonempty h)
            (by intro j hj hle; simp [Pattern.fit,show j≠0 by omega]) t
          simpa [rawRead,h] using hh
      · by_cases hl:j≤4
        · have hn:j=1∨j=2∨j=3∨j=4 := by omega
          rcases hn with rfl|rfl|rfl|rfl
          · rw [show Value.case ⟨"way",5⟩ 1 r = way 1 r from rfl,read0 hP,read_raw_any hP (get t 0) r];rfl
          · rw [show Value.case ⟨"way",5⟩ 2 r = way 2 r from rfl,read1 hP,read_raw_any hP (get t 1) r];rfl
          · rw [show Value.case ⟨"way",5⟩ 3 r = way 3 r from rfl,read2 hP,read_raw_any hP (get t 2) r];rfl
          · rw [show Value.case ⟨"way",5⟩ 4 r = way 4 r from rfl,read3 hP,read_raw_any hP (get t 3) r];rfl
        · have hh := noKeyFit hP (.case ⟨"way",5⟩ j r) (noCon0 (by omega) r)
            (by intro i hi hle; simp [Pattern.fit,show i≠j by omega]) t
          simpa [rawRead,hz,hl] using hh
    · have hh := noKeyFit hP (.case c j r) (noCon0_other (Ne.symm hc) r)
        (by intro i hi hle; simp [Pattern.fit,Ne.symm hc]) t
      simpa [rawRead,hc] using hh
termination_by sizeOf k

theorem change_raw_any {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) (t k v : Value) : P.value g [t,k,v] = rawChange t k v := by
  cases k with
  | nat n => simpa [rawChange] using noKeyFit' hP (.nat n) rfl (fun _ _ _ => rfl) t v
  | tuple xs => simpa [rawChange] using noKeyFit' hP (.tuple xs) rfl (fun _ _ _ => rfl) t v
  | case c j r =>
    by_cases hc:c=⟨"way",5⟩
    · subst c
      by_cases hz:j=0
      · subst j
        cases h:isEmpty r with
        | true =>
          have hr:r=.empty := by cases r with
            | nat n => simp [isEmpty] at h
            | case c j v => simp [isEmpty] at h
            | tuple vs => cases vs <;> simp_all [isEmpty,Value.empty]
          rw [hr];exact change_end hP t v
        | false =>
          have hh := noKeyFit' hP (.case ⟨"way",5⟩ 0 r) (noCon0_nonempty h)
            (by intro j hj hle; simp [Pattern.fit,show j≠0 by omega]) t v
          simpa [rawChange,h] using hh
      · by_cases hl:j≤4
        · have hn:j=1∨j=2∨j=3∨j=4 := by omega
          rcases hn with rfl|rfl|rfl|rfl
          · rw [show Value.case ⟨"way",5⟩ 1 r = way 1 r from rfl,change0 hP,change_raw_any hP (get t 0) r v];rfl
          · rw [show Value.case ⟨"way",5⟩ 2 r = way 2 r from rfl,change1 hP,change_raw_any hP (get t 1) r v];rfl
          · rw [show Value.case ⟨"way",5⟩ 3 r = way 3 r from rfl,change2 hP,change_raw_any hP (get t 2) r v];rfl
          · rw [show Value.case ⟨"way",5⟩ 4 r = way 4 r from rfl,change3 hP,change_raw_any hP (get t 3) r v];rfl
        · have hh := noKeyFit' hP (.case ⟨"way",5⟩ j r) (noCon0 (by omega) r)
            (by intro i hi hle; simp [Pattern.fit,show i≠j by omega]) t v
          simpa [rawChange,hz,hl] using hh
    · have hh := noKeyFit' hP (.case c j r) (noCon0_other (Ne.symm hc) r)
        (by intro i hi hle; simp [Pattern.fit,Ne.symm hc]) t v
      simpa [rawChange,hc] using hh
termination_by sizeOf k

end LoomE4.TableShelf
