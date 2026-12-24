import Carried.Table.Raw
import Carried.Table.Price
/-
For whoever copies `read` and `change` of program 14 into a program P of their own. Two facts must be shown about P,
both by `rfl`: `P.defs[f]? = some (readDef n f)` and `P.defs[g]? = some (changeDef m g)`; n and m are the names of the
two definitions in P, and f and g their places in its list, from 0. The declarations `leaf` (one case) and `way` (five)
must be those of program 14. What is stored may be any value, not only a number.

All this is about tables: values `encTree t` with `Full d t`, that is, d levels everywhere. On other values the two
definitions check only what lies on the way: see the last examples here.
-/
namespace LoomE4.TableShelf
open Table14
set_option maxRecDepth 10000
set_option linter.unusedSimpArgs false

theorem rawRead_none (k : Key) : rawRead .none (encWay k)=none := by
  induction k with
  | nil=>rfl
  | cons i ks ih=>
    simp [Value.none,option] at ih
    rcases digits i with rfl|rfl|rfl|rfl <;> simp (disch:=decide) [encWay,rawRead,get,getEvent,Value.none,option,show (3:Fin 4).val=3 by decide,ih]

theorem rawChange_none (k : Key) (v : Value) : rawChange .none (encWay k) v=none := by
  induction k with
  | nil=>rfl
  | cons i ks ih=>
    simp [Value.none,option] at ih
    rcases digits i with rfl|rfl|rfl|rfl <;> simp (disch:=decide) [encWay,rawChange,get,getEvent,Value.none,option,show (3:Fin 4).val=3 by decide,ih]

/-- On any tree, right for the way or not, a lookup returns what `Table14.read` says, and nothing where that is `none`. -/
theorem read_typed_any {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) (t : Tree Value) (k : Key) :
    P.value f [encTree t,encWay k] = Table14.read t k := by
  rw [read_raw_any hP]
  induction k generalizing t with
  | nil=>cases t <;> simp [encTree,encWay,rawRead,rawChange,isEmpty,Value.empty,Table14.read,Table14.change,leaf]
  | cons i ks ih=>
    rcases digits i with rfl|rfl|rfl|rfl <;> cases t <;>
      simp (disch:=decide) [encTree,encWay,Table14.read,select,rawRead,get,getEvent,Value.none,option,List.getElem?_cons_zero,List.getElem?_cons_succ,show (3:Fin 4).val=3 by decide,ih] <;>
      first | exact rawRead_none ks | rw [Table14.read];exact rawRead_none ks
    all_goals simp

/-- The same for a store. -/
theorem change_typed_any {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) (t : Tree Value) (k : Key) (v : Value) :
    P.value g [encTree t,encWay k,v] = (Table14.change t k v).map encTree := by
  rw [change_raw_any hP]
  induction k generalizing t with
  | nil=>cases t <;> simp [encTree,encWay,rawRead,rawChange,isEmpty,Value.empty,Table14.read,Table14.change,leaf]
  | cons i ks ih=>
    rcases digits i with rfl|rfl|rfl|rfl <;> cases t <;>
      simp (disch:=decide) [encTree,encWay,Table14.change,select,replace,rawChange,get,getEvent,rawChange_none,Value.none,option,List.getElem?_cons_zero,List.getElem?_cons_succ,show (3:Fin 4).val=3 by decide,ih] <;>
      first | rfl | rw [show rawChange (Value.case ⟨"option",2⟩ 0 .empty) (encWay ks) v=none from rawChange_none ks v,Table14.change] <;> simp

/-! ## Outside the table -/

theorem read_outside {α : Type u} {t : Tree α} {d : Nat} {k : Key} (hf : Full d t) (hk : k.length ≠ d) : Table14.read t k = none := by
  induction hf generalizing k with
  | leaf v => cases k with
    | nil => simp at hk
    | cons i is => rw [Table14.read] <;> simp
  | fork ha hb hc he ia ib ic ie => cases k with
    | nil => rw [Table14.read] <;> simp
    | cons i is =>
      have hh : is.length ≠ _ := fun h => hk (by rw [List.length_cons, h])
      rw [Table14.read]
      rcases digits i with rfl|rfl|rfl|rfl
      · exact ia hh
      · exact ib hh
      · exact ic hh
      · exact ie hh

theorem change_outside {α : Type u} {t : Tree α} {d : Nat} {k : Key} (hf : Full d t) (hk : k.length ≠ d) (v : α) : Table14.change t k v = none := by
  induction hf generalizing k with
  | leaf v => cases k with
    | nil => simp at hk
    | cons i is => rw [Table14.change] <;> simp
  | fork ha hb hc he ia ib ic ie => cases k with
    | nil => rw [Table14.change] <;> simp
    | cons i is =>
      have hh : is.length ≠ _ := fun h => hk (by rw [List.length_cons, h])
      rw [Table14.change]
      rcases digits i with rfl|rfl|rfl|rfl
      · simp [select, ia hh]
      · simp [select, ib hh]
      · simp [select, ic hh]
      · simp [select, ie hh]

/-! ## The three statements to use -/

section
variable {P : Program} {n m : String} {f g : Nat} (hr : P.defs[f]? = some (readDef n f)) (hc : P.defs[g]? = some (changeDef m g))
include hr hc

/-- **Store, then look up.** A store at a way of the table's depth returns a table of the same depth. In it a lookup at
that way returns the value stored, and a lookup at any other way does what it did before. -/
theorem store_then_look {t : Tree Value} {d : Nat} {k : Key} (hf : Full d t) (hk : k.length = d) (v : Value) :
    ∃ u, Full d u ∧ P.value g [encTree t, encWay k, v] = some (encTree u) ∧
      ∀ j, P.value f [encTree u, encWay j] = if j = k then some v else P.value f [encTree t, encWay j] := by
  obtain ⟨u, hu, hfu⟩ := change_full hf hk v
  refine ⟨u, hfu, by rw [change_typed_any hc, hu]; rfl, fun j => ?_⟩
  rw [read_typed_any hr, read_typed_any hr]
  by_cases hj : j.length = d
  · exact change_read hf hk hj hu
  · rw [read_outside hfu hj, read_outside hf hj, ite_eq_right (fun h : j = k => hj (by rw [h, hk]))]

/-- **Outside the table.** A way that is too short or too long gives nothing, neither at a lookup nor at a store. -/
theorem outside {t : Tree Value} {d : Nat} {k : Key} (hf : Full d t) (hk : k.length ≠ d) (v : Value) :
    P.value f [encTree t, encWay k] = none ∧ P.value g [encTree t, encWay k, v] = none := by
  rw [read_typed_any hr, change_typed_any hc, read_outside hf hk, change_outside hf hk]; exact ⟨rfl, rfl⟩

/-- **The price of a call** of each, on a table of d levels, on top of p, the price of its arguments. -/
theorem prices {t : Tree Value} {d : Nat} {k : Key} (hf : Full d t) (hk : k.length = d) (v : Value) {env : List Value} {es es' : List Expr}
    {s s' : Site} {p p' : Pair} (ha : Obtains P env es [encTree t, encWay k] p) (ha' : Obtains P env es' [encTree t, encWay k, v] p') :
    (∃ w, Computes P env (.call s f es) w (p + ⟨2 + 6 * d + (k.map fun i => bits i.val).sum, 0⟩)) ∧
    ∃ u, Full d u ∧ Computes P env (.call s' g es') (encTree u) (p' + ⟨34 * d + v.h + 4, 5 * d + 2⟩) := by
  subst hk
  obtain ⟨w, hw⟩ := read_full hf rfl
  obtain ⟨u, hu, hfu⟩ := change_full hf rfl v
  refine ⟨⟨w, (invoke_read_any hr ha (read_rule_any hr t k w hw)).cast ?_⟩, u, hfu, (invoke_change_any hc ha' (change_rule_any hc t k v u hu)).cast ?_⟩
  · apply Pair.ext' <;> simp [readPrice, callQuote, Quote.price, Quote.known, Pair.add_W, Pair.add_C] <;> omega
  · apply Pair.ext' <;> simp [changePrice, callQuote, Quote.price, Quote.known, Pair.add_W, Pair.add_C] <;> omega
end

/-- With d levels a lookup costs at most 8d + 2 with its call, whatever the way. -/
theorem read_price_bound (k:Key) : (readPrice k).W ≤ 1+8*k.length := by
  induction k with
  | nil=>decide
  | cons i ks ih =>
    have hh:bits i.val≤2 := by
      rcases digits i with rfl|rfl|rfl|rfl <;> decide
    simp [readPrice] at ih ⊢
    omega

/-! ## What the two definitions do not check

A value that is no table can be read without a failure, if the way through it is good. So a wrong shape shows late or never. -/

/-- A fork of five: the fifth field is never read, and a store drops it without a word. -/
example (a b c e x : Value) : rawRead (.tuple [leaf a, b, c, e, x]) (encWay [0]) = some a ∧
    rawChange (.tuple [leaf a, b, c, e, x]) (encWay [0]) a = some (.tuple [leaf a, b, c, e]) := ⟨rfl, rfl⟩
/-- A fork of one: the branches that aren't there become none at the first store. -/
example (a : Value) : rawChange (.tuple [leaf a]) (encWay [0]) a = some (.tuple [leaf a, .none, .none, .none]) := rfl
end LoomE4.TableShelf
