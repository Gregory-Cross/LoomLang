import LoomE3.Total
/-
Values with names, and the two rules that give the names.

The evaluator of `LoomE3/Run.lean` is taken over unchanged. There a value is its content. Here every
node of a value carries its name as well, and a committed formation asks a naming rule for the name.
The words SOURCE, INFERENCE and PROPOSED are used as in the reports.
-/
namespace LoomE3.Names

mutual
/-- Equality of contents is decidable. -/
def decValue : (v w : Value) → Decidable (v = w)
  | .nat n, .nat m => if h : n = m then isTrue (by rw [h]) else isFalse (by simp [h])
  | .tuple vs, .tuple ws =>
    match decValues vs ws with
    | isTrue h => isTrue (by rw [h])
    | isFalse h => isFalse (by simp [h])
  | .case c j v, .case d i w =>
    match decValue v w with
    | isTrue h => if g : c = d ∧ j = i then isTrue (by rw [h, g.1, g.2]) else isFalse (by simp; intro a b; exact absurd ⟨a, b⟩ g)
    | isFalse h => isFalse (by simp [h])
  | .nat _, .tuple _ | .nat _, .case .. | .tuple _, .nat _ | .tuple _, .case .. | .case .., .nat _
  | .case .., .tuple _ => isFalse (by simp)
def decValues : (vs ws : List Value) → Decidable (vs = ws)
  | [], [] => isTrue rfl
  | v :: vs, w :: ws =>
    match decValue v w, decValues vs ws with
    | isTrue h, isTrue g => isTrue (by rw [h, g])
    | isFalse h, _ => isFalse (by simp [h])
    | _, isFalse g => isFalse (by simp [g])
  | [], _ :: _ | _ :: _, [] => isFalse (by simp)
end
instance : DecidableEq Value := decValue

/-! ## Names -/

/-- Names that come with the document.
SOURCE compiler/m2/editions/E3/EDITION.md: "Name other installed constants ["builtin","empty-tuple"] and ["builtin","none"]. Use pool labels except that any catalogue zero has only ["canonical","natural-zero"], including inside compound keys." -/
inductive DocName where
  | label (s : String)
  | zero
  | builtinEmpty
  | builtinNone
deriving DecidableEq, Repr

/-- A name of the document, or the name `["formed",k]` of a value that the run formed. -/
inductive Name where
  | doc (d : DocName)
  | formed (k : Nat)
deriving DecidableEq, Repr

/-- A value whose every node carries its name. This is the graph of the references, written out as a
tree; `Faithful.lean` proves that nothing is lost by that: one name never stands on two different nodes. -/
inductive NValue where
  | nat (a : Name) (n : Nat)
  | tuple (a : Name) (fields : List NValue)
  | case (a : Name) (c : Choice) (j : Nat) (payload : NValue)
deriving Repr

/-- The name of the top node, which is what a record writes for a reference. -/
def NValue.name : NValue → Name
  | .nat a _ => a
  | .tuple a _ => a
  | .case a _ _ _ => a

mutual
/-- The content: all names are dropped. -/
def NValue.erase : NValue → Value
  | .nat _ n => .nat n
  | .tuple _ vs => .tuple (eraseAll vs)
  | .case _ c j v => .case c j v.erase
def eraseAll : List NValue → List Value
  | [] => []
  | v :: vs => v.erase :: eraseAll vs
end

mutual
/-- Every name is replaced by its image under `f`. -/
def NValue.rename (f : Name → Name) : NValue → NValue
  | .nat a n => .nat (f a) n
  | .tuple a vs => .tuple (f a) (renameAll f vs)
  | .case a c j v => .case (f a) c j (v.rename f)
def renameAll (f : Name → Name) : List NValue → List NValue
  | [] => []
  | v :: vs => v.rename f :: renameAll f vs
end

mutual
/-- All names in a value, at every depth. -/
def NValue.names : NValue → List Name
  | .nat a _ => [a]
  | .tuple a vs => a :: namesAll vs
  | .case a _ _ v => a :: v.names
def namesAll : List NValue → List Name
  | [] => []
  | v :: vs => v.names ++ namesAll vs
end

theorem eraseAll_eq (vs : List NValue) : eraseAll vs = vs.map NValue.erase := by
  induction vs with
  | nil => rfl
  | cons v vs ih => simp [eraseAll, ih]

theorem renameAll_eq (f : Name → Name) (vs : List NValue) : renameAll f vs = vs.map (NValue.rename f) := by
  induction vs with
  | nil => rfl
  | cons v vs ih => simp [renameAll, ih]

theorem mem_namesAll {a : Name} {vs : List NValue} : a ∈ namesAll vs ↔ ∃ v ∈ vs, a ∈ v.names := by
  induction vs with
  | nil => simp [namesAll]
  | cons v vs ih => simp [namesAll, ih]

@[simp] theorem NValue.name_rename (f : Name → Name) (v : NValue) : (v.rename f).name = f v.name := by
  cases v <;> rfl

mutual
@[simp] theorem NValue.erase_rename (f : Name → Name) : (v : NValue) → (v.rename f).erase = v.erase
  | .nat _ _ => rfl
  | .tuple _ vs => by simp [NValue.rename, NValue.erase, eraseAll_rename f vs]
  | .case _ _ _ v => by simp [NValue.rename, NValue.erase, NValue.erase_rename f v]
theorem eraseAll_rename (f : Name → Name) : (vs : List NValue) → eraseAll (renameAll f vs) = eraseAll vs
  | [] => rfl
  | v :: vs => by simp [renameAll, eraseAll, NValue.erase_rename f v, eraseAll_rename f vs]
end

mutual
/-- Two renamings that agree on the names of a value rename it alike. -/
theorem NValue.rename_congr {f g : Name → Name} : (v : NValue) → (∀ a ∈ v.names, f a = g a) → v.rename f = v.rename g
  | .nat a _, h => by simp [NValue.rename, h a (by simp [NValue.names])]
  | .tuple a vs, h => by
      simp only [NValue.rename, h a (by simp [NValue.names])]
      rw [renameAll_congr vs fun b hb => h b (by simp [NValue.names, hb])]
  | .case a _ _ v, h => by
      simp only [NValue.rename, h a (by simp [NValue.names])]
      rw [NValue.rename_congr v fun b hb => h b (by simp [NValue.names, hb])]
theorem renameAll_congr {f g : Name → Name} : (vs : List NValue) → (∀ a ∈ namesAll vs, f a = g a) → renameAll f vs = renameAll g vs
  | [], _ => rfl
  | v :: vs, h => by
      simp only [renameAll]
      rw [NValue.rename_congr v fun b hb => h b (by simp [namesAll, hb]),
        renameAll_congr vs fun b hb => h b (by simp [namesAll, hb])]
end

/-! ## What the document names -/

/-- The installed values of a document with their names.
SOURCE compiler/m2/editions/E3/EDITION.md: "Seed every catalogue natural and the rooted compound closure. Reuse equal rooted constants first." -/
structure Catalogue where
  entries : List (Value × DocName)
deriving Repr

/-- The name of a value that comes with the document. The two constants have their reserved names if no
root holds them. The last case never occurs when `Catalogue.good` holds. -/
def Catalogue.nameOf (D : Catalogue) (v : Value) : DocName :=
  match D.entries.lookup v with
  | some d => d
  | none => if v = .empty then .builtinEmpty else if v = .none then .builtinNone else .label ""

mutual
/-- A value of the document with its names. -/
def Catalogue.dress (D : Catalogue) : Value → NValue
  | .nat n => .nat (.doc (D.nameOf (.nat n))) n
  | .tuple vs => .tuple (.doc (D.nameOf (.tuple vs))) (D.dressAll vs)
  | .case c j v => .case (.doc (D.nameOf (.case c j v))) c j (D.dress v)
def Catalogue.dressAll (D : Catalogue) : List Value → List NValue
  | [] => []
  | v :: vs => D.dress v :: D.dressAll vs
end

mutual
@[simp] theorem Catalogue.erase_dress (D : Catalogue) : (v : Value) → (D.dress v).erase = v
  | .nat _ => rfl
  | .tuple vs => by simp [Catalogue.dress, NValue.erase, D.eraseAll_dressAll vs]
  | .case _ _ v => by simp [Catalogue.dress, NValue.erase, D.erase_dress v]
theorem Catalogue.eraseAll_dressAll (D : Catalogue) : (vs : List Value) → eraseAll (D.dressAll vs) = vs
  | [] => rfl
  | v :: vs => by simp [Catalogue.dressAll, eraseAll, D.erase_dress v, D.eraseAll_dressAll vs]
end

mutual
theorem Catalogue.names_dress (D : Catalogue) : (v : Value) → ∀ a ∈ (D.dress v).names, ∃ d, a = .doc d
  | .nat _ => by simp [Catalogue.dress, NValue.names]
  | .tuple vs => by
      intro a ha; simp only [Catalogue.dress, NValue.names, List.mem_cons] at ha
      rcases ha with rfl | ha
      · exact ⟨_, rfl⟩
      · exact D.names_dressAll vs a ha
  | .case _ _ v => by
      intro a ha; simp only [Catalogue.dress, NValue.names, List.mem_cons] at ha
      rcases ha with rfl | ha
      · exact ⟨_, rfl⟩
      · exact D.names_dress v a ha
theorem Catalogue.names_dressAll (D : Catalogue) : (vs : List Value) → ∀ a ∈ namesAll (D.dressAll vs), ∃ d, a = .doc d
  | [] => by simp [Catalogue.dressAll, namesAll]
  | v :: vs => by
      intro a ha; simp only [Catalogue.dressAll, namesAll, List.mem_append] at ha
      rcases ha with ha | ha
      · exact D.names_dress v a ha
      · exact D.names_dressAll vs a ha
end

/-! ## Formations and the two rules -/

/-- What a formation makes, before it has a name. -/
inductive Shape where
  | nat (n : Nat)
  | tuple (fields : List NValue)
  | case (c : Choice) (j : Nat) (payload : NValue)
deriving Repr

/-- The content of one node: a natural by its digits, children by their names.
SOURCE compiler/m2/editions/E3/EDITION.md: "Keep exact natural digits, ordered child names and resolved case tag plus payload name as disjoint durable keys." -/
inductive Key where
  | nat (n : Nat)
  | tuple (fields : List Name)
  | case (c : Choice) (j : Nat) (payload : Name)
deriving DecidableEq, Repr

def Shape.key : Shape → Key
  | .nat n => .nat n
  | .tuple vs => .tuple (vs.map NValue.name)
  | .case c j v => .case c j v.name

def Shape.erase : Shape → Value
  | .nat n => .nat n
  | .tuple vs => .tuple (vs.map NValue.erase)
  | .case c j v => .case c j v.erase

def Shape.rename (f : Name → Name) : Shape → Shape
  | .nat n => .nat n
  | .tuple vs => .tuple (vs.map (NValue.rename f))
  | .case c j v => .case c j (v.rename f)

def Shape.children : Shape → List NValue
  | .nat _ => []
  | .tuple vs => vs
  | .case _ _ v => [v]

/-- The formed value under the name `a`. -/
def Shape.named (a : Name) : Shape → NValue
  | .nat n => .nat a n
  | .tuple vs => .tuple a vs
  | .case c j v => .case a c j v

def Key.rename (f : Name → Name) : Key → Key
  | .nat n => .nat n
  | .tuple as => .tuple (as.map f)
  | .case c j a => .case c j (f a)

@[simp] theorem Shape.erase_named (a : Name) (w : Shape) : (w.named a).erase = w.erase := by
  cases w <;> simp [Shape.named, Shape.erase, NValue.erase, eraseAll_eq]

@[simp] theorem Shape.erase_rename (f : Name → Name) (w : Shape) : (w.rename f).erase = w.erase := by
  cases w <;> simp [Shape.rename, Shape.erase, Function.comp_def]

@[simp] theorem Shape.name_named (a : Name) (w : Shape) : (w.named a).name = a := by cases w <;> rfl

theorem Shape.key_rename (f : Name → Name) (w : Shape) : (w.rename f).key = w.key.rename f := by
  cases w <;> simp [Shape.rename, Shape.key, Key.rename, Function.comp_def]

theorem Shape.named_rename (f : Name → Name) (a : Name) (w : Shape) :
    (w.named a).rename f = (w.rename f).named (f a) := by
  cases w <;> simp [Shape.named, Shape.rename, NValue.rename, renameAll_eq]

/-- A naming rule: what it keeps, and what it answers at a committed formation. The answer is the name,
and whether the record says `interned`; `none` stands for a record without that member. -/
structure Rule (S : Type) where
  form : S → Key → Name × Option Bool × S

/-- What the rule of today keeps: the number of the next new name, and every key that was ever named. -/
structure Table where
  next : Nat
  keys : List (Key × Name)
deriving Repr

/-- The rule of today.
SOURCE compiler/m2/editions/E3/EDITION.md: "One counter from 1 advances only on committed misses."
SOURCE compiler/m2/editions/E3/EDITION.md: "A hit keeps the name and records interned true." -/
def oldRule : Rule Table where
  form T k :=
    match T.keys.lookup k with
    | some a => (a, some true, T)
    | none => (.formed T.next, some false, ⟨T.next + 1, (k, .formed T.next) :: T.keys⟩)

/-- The decided rule: the k-th value formed is value k. It looks at no key and keeps only the counter. -/
def newRule : Rule Nat where
  form n _ := (.formed n, none, n + 1)

/-- The key of a value of the document. -/
def Catalogue.keyOf (D : Catalogue) : Value → Key
  | .nat n => .nat n
  | .tuple vs => .tuple (vs.map fun v => .doc (D.nameOf v))
  | .case c j v => .case c j (.doc (D.nameOf v))

/-- All installed values: the entries, and the two constants if they are not among them. -/
def Catalogue.installed (D : Catalogue) : List Value :=
  let vs := D.entries.map (·.1)
  let vs := if Value.empty ∈ vs then vs else .empty :: vs
  if Value.none ∈ vs then vs else .none :: vs

/-- What the rule of today holds at entry: the counter 1 and the keys of the installed values. -/
def Catalogue.table (D : Catalogue) : Table :=
  ⟨1, D.installed.map fun v => (D.keyOf v, .doc (D.nameOf v))⟩

end LoomE3.Names
