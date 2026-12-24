import Borrow
import LoomE4.Names.Named
borrow "E3/LoomE3/Names/Run.lean" until Act

/-- What a paid event did to names: it formed a value (key and name) or the three of a division, it selected a value that
was there, or it moved on into a body. -/
inductive Act where
  | formed (key : Key) (name : Name)
  /-- a division by a positive number: quotient, remainder and their tuple, with their three names in this order -/
  | divided (q r : Nat) (a b c : Name)
  | chose (name : Name)
  | entered
deriving DecidableEq, Repr

/-- The values that an event formed, each with its key and its name, in the order in which they take their numbers. This is the one
place that says how many values an event makes.
SOURCE compiler/m2/editions/E4/EDITION.md: "`divmod.short` and `divmod.funded` form them in one Commit: the quotient takes the next number, the remainder the one after it, the tuple the third." -/
def Act.made : Act → List (Key × Name)
  | .formed k a => [(k, a)]
  | .divided q r a b c => [(.nat q, a), (.nat r, b), (.tuple [a, b], c)]
  | .chose _ | .entered => []

borrow "E3/LoomE3/Names/Run.lean" from NEvent until Effect

/-- What the payment of an event leads to: on with a control, or a formation, which needs a name, or a division, which needs three. -/
inductive Effect where
  | go (act : Act) (c : NControl)
  | form (w : Shape)
  /-- the numbers q and r, and then the tuple of the two -/
  | divide (q r : Nat)
deriving Repr

borrow "E3/LoomE3/Names/Run.lean" from NPlan until primEffect

/-- The standing zero, which a division by zero selects. A program with a division has it among its literals (`lits`), so a document
in order installs it.
SOURCE compiler/m2/editions/E4/EDITION.md: "In ⟨0, x⟩ of a division by zero the first slot is the standing zero, also if the pool has no zero, and the second slot is the name of x. Neither takes a number." -/
def Catalogue.zero (D : Catalogue) : NValue := D.dress (.nat 0)

/-- The `prim` operations. On naturals each of them forms a value, and a division by a positive number three. Divided by zero, x
stays itself, name included, beside the standing zero; the answer of `compare` holds the
admitted empty tuple. On a wrong kind the admitted none is selected.
SOURCE compiler/m2/editions/E3/EDITION.md: "Compare uses R=3 and T=4p, pays construction 2 once and produces order.0, .1 or .2 over admitted empty for less, equal or greater."
SOURCE compiler/m2/editions/E3/EDITION.md: "Wrong kind returns the admitted none on payment." -/
def primEffect (D : Catalogue) : PrimOp → NValue → NValue → Effect
  | .add, .nat _ x, .nat _ y => .form (.nat (x + y))
  | .sub, .nat _ x, .nat _ y => .form (.nat (x - y))
  | .band, .nat _ x, .nat _ y => .form (.nat (x &&& y))
  | .bor, .nat _ x, .nat _ y => .form (.nat (x ||| y))
  | .bxor, .nat _ x, .nat _ y => .form (.nat (x ^^^ y))
  | .shl, .nat _ x, .nat _ y => .form (.nat (x <<< y))
  | .shr, .nat _ x, .nat _ y => .form (.nat (x >>> y))
  | .mul, .nat _ x, .nat _ y => .form (.nat (x * y))
  | .divmod, .nat a x, .nat _ y => if y = 0 then .form (.tuple [D.zero, .nat a x]) else .divide (x / y) (x % y)
  | .compare, .nat _ x, .nat _ y =>
    .form (.case order (if x < y then 0 else if x = y then 1 else 2) (D.dress .empty))
  | _, _, _ => .choose (D.dress .none)

borrow "E3/LoomE3/Names/Run.lean" from lengthEffect until Effect.commit

/-- The committed effect: only a formation asks the rule, and so only a formation changes what it keeps. -/
def Effect.commit {S : Type} (R : Rule S) (m : S) : Effect → Act × NControl × S
  | .go a c => (a, c, m)
  | .form w => let r := R.form m w.key; (.formed w.key r.1, .ret (w.named r.1), r.2)
  | .divide q r =>
    let a := R.form m (.nat q)
    let b := R.form a.2 (.nat r)
    let c := R.form b.2 (.tuple [a.1, b.1])
    (.divided q r a.1 b.1 c.1, .ret (.tuple c.1 [.nat a.1 q, .nat b.1 r]), c.2)

borrow "E3/LoomE3/Names/Run.lean" from npay until nstart

/-- The same step for the computer: a left shift that is stopped or refused, at whatever instant before its commit, ends the run before
its result is written, which could have more digits than the machine has room for. -/
def nstepLazy {S : Type} (R : Rule S) (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig S) : NNext S :=
  match c.control with
  | .obtain _ s (.prim .shl) [.nat a x, .nat b y] [] =>
    let v := visitOf s (c.trace.map NEvent.base)
    let q := shlQuote x y
    if σ.hits s v .beforeQuote then
      match σ with
      | some i => .stop ⟨.interrupted { i with after := .beforeQuote } ⟨0, 0⟩, c.bal, c.trace, c.names⟩
      | none => nstep R D P σ c
    else if c.bal.W < q.work then
      .stop ⟨.cut ⟨s, v, q.row.ifRefused, .work, q.work, q.lo, q.hi, c.bal, [.nat x, .nat y]⟩ [a, b], c.bal, c.trace, c.names⟩
    else if c.bal.C < q.cons then
      .stop ⟨.cut ⟨s, v, q.row.ifRefused, .construction, q.work, q.cons, q.cons, c.bal, [.nat x, .nat y]⟩ [a, b], c.bal, c.trace, c.names⟩
    else if σ.hits s v .hold then
      match σ with
      | some i => .stop ⟨.interrupted { i with after := .hold } ⟨q.work, q.cons⟩, c.bal, c.trace, c.names⟩
      | none => nstep R D P σ c
    else nstep R D P σ c
  | _ => nstep R D P σ c

/-- It is the same step, so Lean's compiler may put one for the other (`csimp`); no theorem speaks of it. -/
@[csimp] theorem nstep_eq_lazy : @nstep = @nstepLazy := by
  funext S R D P σ c
  unfold nstepLazy
  split
  · rename_i env s a x b y hc
    simp only
    split
    · next h =>
      split
      · simp only [nstep, hc, nplan, event, Op.event, Op.priced, effect, primEvent, List.map_cons, List.map_nil, NValue.erase,
          Option.map_some, npay, h, ite_true]
      · rfl
    · split
      · next h h' =>
        simp only [nstep, hc, nplan, event, Op.event, Op.priced, effect, primEvent, List.map_cons, List.map_nil, NValue.erase,
          Option.map_some, npay, h, Bool.false_eq_true, ite_false, h', ite_true, NValue.name]
      · split
        · next h h' h'' =>
          simp only [nstep, hc, nplan, event, Op.event, Op.priced, effect, primEvent, List.map_cons, List.map_nil, NValue.erase,
            Option.map_some, npay, h, Bool.false_eq_true, ite_false, h', h'', ite_true, NValue.name]
        · split
          · next h h' h'' h₃ =>
            split
            · simp only [nstep, hc, nplan, event, Op.event, Op.priced, effect, primEvent, List.map_cons, List.map_nil, NValue.erase,
                Option.map_some, npay, h, Bool.false_eq_true, ite_false, h', h'', h₃, ite_true]
            · rfl
          · rfl
  · rfl

borrow "E3/LoomE3/Names/Run.lean" from nstart until Effect.erase

def Effect.erase : Effect → Control
  | .go _ c => c.erase
  | .form w => .ret w.erase
  | .divide q r => .ret (.tuple [.nat q, .nat r])

borrow "E3/LoomE3/Names/Run.lean" from NPlan.erase until primEffect_erase

theorem division_erase (D : Catalogue) (a b : Name) (x y : Nat) :
    (primEffect D .divmod (.nat a x) (.nat b y)).erase = .ret (divmodOf x y) := by
  simp only [primEffect]
  split
  · next h => subst h; simp [Effect.erase, Shape.erase, Catalogue.zero, NValue.erase, divmodOf]
  · rfl

theorem primEffect_erase (D : Catalogue) (op : PrimOp) (x y : NValue) :
    (primEffect D op x y).erase = .ret (primEvent op x.erase y.erase).2 := by
  cases op <;> cases x <;> cases y <;>
    first
    | exact division_erase ..
    | simp [primEffect, Effect.erase, Effect.choose, Shape.erase, NControl.erase, NValue.erase, primEvent, orderOf]

borrow "E3/LoomE3/Names/Run.lean" from lengthEffect_erase until commit_erase

theorem commit_erase {S : Type} (R : Rule S) (m : S) (e : Effect) : (e.commit R m).2.1.erase = e.erase := by
  cases e <;> simp [Effect.commit, Effect.erase, NControl.erase, NValue.erase, eraseAll]

borrow "E3/LoomE3/Names/Run.lean" from pay_erase
