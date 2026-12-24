# What the proofs of B say

Every Lean text below is cut from the staged files by `tools/statements.py`. Words of `Net600` (mathematics) and `LoomE4.Net600` (program) are B's; the words of a run come from the base tree. In the theorems about the program, `Cmp`, `valid`, `run`, `SortedN`, `inputBits` and `binary` are the ones of `Net600`.

## 1. A run that says yes or no is right

`NetMain.lean`. Take any run of the program with any input value, any allowance and any planned interruption. If it returned `yes` or `no j`, then the input was the question of a valid network, and the answer is right.

```lean
theorem check_run_sound (σ:Schedule) (v:Value) (k:Pair) (out:Outcome)
 (hr:Runs program σ v k out) (o:Value) (ho:out.result=.returned o) (ht:o=yes∨∃ j,o=no j):
 ∃ n cs, v=question n cs∧_root_.Net600.valid n cs∧
  ((o=yes ∧ (∀ xs:List Nat,xs.length=n→List.Perm (_root_.Net600.run cs xs) xs∧List.Pairwise (fun a b=>a≤b) (_root_.Net600.run cs xs))) ∨
   (∃ j,o=no j∧j<2^n∧(inputBits n j).length=n∧binary (inputBits n j)∧¬ SortedN (_root_.Net600.run cs (inputBits n j))))
```

- **A yes means**: for every list of n natural numbers, not only of zeros and ones, the network returns a rearrangement of that list, and it is in ascending order.
- **A no means**: j < 2^n, and the network does not sort the list whose place i is binary digit i of j.
- **Assumed**: only that the run exists and returned one of the two values. No bound on n (0 and 1 included), none on the allowance, no assumption on the input's shape: shape and validity are concluded.

## 2. Every valid network gets one of the two answers

`NetComplete.lean`. For every valid network there is a price p; with every allowance of at least p an uninterrupted run returns the right answer, and with every smaller one it is cut.

```lean
theorem typed_returns (n:Nat) (cs:List Cmp) (hv:_root_.Net600.valid n cs):
 ∃ o p, Returns program (question n cs) o p ∧
 ((o=yes ∧ (∀ xs:List Nat,xs.length=n→List.Perm (_root_.Net600.run cs xs) xs∧List.Pairwise (fun a b=>a≤b) (_root_.Net600.run cs xs))) ∨
  (∃ j,o=no j∧j<2^n∧(inputBits n j).length=n∧binary (inputBits n j)∧¬ SortedN (_root_.Net600.run cs (inputBits n j))))
```

- **Assumed**: the network is valid. **Not said**: how large p is; no formula or bound for it is proved.

## 3. Nothing else gets an answer about sorting

`NetComplete.lean`. If the input is not the question of a valid network, no run returns yes or no. It does not say what is returned instead.

```lean
theorem malformed_no_claim (σ:Schedule) (v:Value) (k:Pair) (out:Outcome)
 (hr:Runs program σ v k out) (hbad:∀ n cs,v=question n cs→¬_root_.Net600.valid n cs):
 ¬∃ o,out.result=.returned o∧(o=yes∨∃ j,o=no j)
```

## 4. The zero-one theorem

`Network.lean`. A network leaves every list of n naturals in order exactly if it does so for the lists of zeros and ones. It asks for no validity: `step` is defined for all pairs, also for i > j and for places outside the list.

```lean
theorem zeroOne (n : Nat) (cs : List Cmp) :
  sorts n cs ↔ ∀ xs : List Nat, xs.length=n → binary xs → SortedN (run cs xs)
```

## 5. Rearrangement and order

`Permutation.lean`. A valid network only rearranges its input; "each neighbour pair in order" is the same as "every pair in order".

```lean
theorem run_perm (n : Nat) (cs : List Cmp) (xs : List Nat) (hx : xs.length=n) (hv : valid n cs) :
    List.Perm (run cs xs) xs
theorem sorted_pairwise (xs : List Nat) : SortedN xs ↔ List.Pairwise (fun a b => a≤b) xs
```

The packed calculation: if the columns hold all inputs, the mask is 0 exactly if the network sorts every list of naturals; each digit 1 of the mask names a list of zeros and ones that is not sorted.

```lean
theorem badAll_zero_iff_sorting (n : Nat) (cs : List Cmp) (columns : List Nat)
    (hv : valid n cs) (hinit : initial n columns) (hb : bounded (2^n) columns) :
    badAll (2^n) (runPacked cs columns)=0 ↔
      ∀ xs : List Nat, xs.length=n → List.Perm (run cs xs) xs ∧ List.Pairwise (fun a b => a≤b) (run cs xs)
theorem badAll_setbit_witness (n : Nat) (cs : List Cmp) (columns : List Nat)
    (hinit : initial n columns) (hb : bounded (2^n) columns) (j : Nat)
    (hs : (badAll (2^n) (runPacked cs columns)).testBit j = true) :
    j < 2^n ∧ (inputBits n j).length=n ∧ binary (inputBits n j) ∧ ¬ SortedN (run cs (inputBits n j))
```

## 6. The program passes the entry checks

`NetMain.lean`: `program.admitted = true` and `program.screened = true`, so with admitted inputs no run ends `malformed` (base tree).

## Both directions

**Does a sorting network always get its yes with enough allowance? Yes**, but B does not write it as a theorem. It follows from 2: the answer returned is right, and for a sorting network a no would be wrong. I proved it in `Pins.lean`, with the same for no, that a question has only one reading, and that a run on a valid question returns nothing but these two:

```lean
theorem yes_iff (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) :
    (∃ p, Returns Net600.program (Net600.question n cs) Net600.yes p) ↔
      ∀ xs : List Nat, xs.length = n → Sorted (after cs xs)
theorem no_iff (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) :
    (∃ j p, Returns Net600.program (Net600.question n cs) (Net600.no j) p) ↔
      ¬ ∀ xs : List Nat, xs.length = n → Sorted (after cs xs)
theorem question_inj {n m : Nat} {cs ds : Net} (h : Net600.question n cs = Net600.question m ds) : n = m ∧ cs = ds
theorem only_two (n : Nat) (cs : Net) (hc : ∀ c ∈ cs, c.1 < c.2 ∧ c.2 < n) (σ : Schedule) (k : Pair) (out : Outcome)
    (h : Runs Net600.program σ (Net600.question n cs) k out) (o : Value) (ho : out.result = .returned o) :
    o = Net600.yes ∨ ∃ j, o = Net600.no j
```

(`after` is this file's copy of `run`.)

## Price

**No theorem.** Only "some price exists" (2). The allowance in n and the number of comparators in B's `measurement/ALLOWANCE-HAND.md` is an argument by hand; I did not check it.

## Other endings

- Returned `truth.0(<>)` (`invalid`), or any other value: by `only_two`, only inputs that are not a valid question can end so. No theorem says that they do get `truth.0`; five such inputs did when I ran the model.
- `cut` (allowance too small), `interrupted`: no answer about the network.
- `failed`, `malformed`: never at a sufficient price on a valid question, by 2.
- A real machine that runs out of time or memory lies outside the model: again no answer.

## The words of the mathematics

A comparator is a pair of wire numbers.

```lean
abbrev Cmp := Nat × Nat
```

**Valid**: each pair (i,j) has i < j < n. So the orientation is fixed: a pair (j,i) that would put the larger number first is not valid and gets no answer.

```lean
def valid (n : Nat) (net : List Cmp) : Prop :=
  ∀ c ∈ net, c.1 < c.2 ∧ c.2 < n
```

Place i of a list; 0 outside it.

```lean
def read (xs : List Nat) (i : Nat) : Nat := xs.getD i 0
```

One comparator: the smaller of the two numbers goes to place i, the larger to place j; both are read before either is written.

```lean
def step (c : Cmp) (xs : List Nat) : List Nat :=
  (xs.set c.1 (min (read xs c.1) (read xs c.2))).set c.2 (max (read xs c.1) (read xs c.2))
```

The comparators one after another in written order.

```lean
def run : List Cmp → List Nat → List Nat
  | [], xs => xs
  | c::cs, xs => run cs (step c xs)
```

No number is larger than its right neighbour.

```lean
def SortedN (xs : List Nat) : Prop :=
  ∀ i, i+1 < xs.length → read xs i ≤ read xs (i+1)
```

Every number is 0 or 1.

```lean
def binary (xs : List Nat) : Prop := ∀ x ∈ xs, x ≤ 1
```

The network leaves every list of n naturals in order. (Rearrangement is not part of this word; `run_perm` adds it.)

```lean
def sorts (n : Nat) (net : List Cmp) : Prop :=
  ∀ xs : List Nat, xs.length = n → SortedN (run net xs)
```

Binary digit j of x, as 0 or 1.

```lean
def bit (j x : Nat) : Nat := if x.testBit j then 1 else 0
```

The input with number j: wire i gets binary digit i of j.

```lean
def inputBits (n j : Nat) : List Nat := (List.range n).map (fun i => bit i j)
```

The same network on whole numbers digit by digit (and for the smaller, or for the larger), what the first columns must hold, the size bound, and the mask of violations.

```lean
def stepPacked (c : Cmp) (xs : List Nat) : List Nat :=
  (xs.set c.1 (read xs c.1 &&& read xs c.2)).set c.2 (read xs c.1 ||| read xs c.2)
def runPacked : List Cmp → List Nat → List Nat
  | [], xs => xs
  | c::cs, xs => runPacked cs (stepPacked c xs)
def bitAt (j : Nat) (columns : List Nat) : List Nat := columns.map (bit j)
def initial (n : Nat) (columns : List Nat) : Prop :=
  columns.length=n ∧ ∀ j, j<2^n → bitAt j columns = inputBits n j
def bounded (m : Nat) (xs : List Nat) : Prop := ∀ i, read xs i < 2^m
def badAll (m : Nat) : List Nat → Nat
  | [] | [_] => 0
  | a::b::xs => (a &&& ((2^m-1) ^^^ b)) ||| badAll m (b::xs)
```

`List.Perm` and `List.Pairwise` are those of Lean's own library.

## The words of the program's side

The question is the pair (n, tuple of comparators); each comparator is a pair of naturals. Yes is `sorting.0(<>)`, no is `sorting.1(j)`, invalid is `truth.0(<>)`.

```lean
def cmpVal (c:_root_.Net600.Cmp):Value:=.tuple [.nat c.1,.nat c.2]
def netVal (cs:List _root_.Net600.Cmp):Value:=.tuple (cs.map cmpVal)
def question (n:Nat) (cs:List _root_.Net600.Cmp):Value:=.tuple [.nat n,netVal cs]
def yes:Value:=.case ⟨"sorting",2⟩ 0 (.tuple [])
def no (j:Nat):Value:=.case ⟨"sorting",2⟩ 1 (.nat j)
def invalid:Value:=.case ⟨"truth",2⟩ 0 (.tuple [])
```

`program` (`NetProgram.lean`) is the delivered `measurement/program.json`: see RESULT.md.

## The words of a run (base tree, edition 3 text taken over by edition 4)

The run starts at the entry with the input and the allowance, goes on step by step, and ends with an outcome. `step` pays each event from the two balances, in the prices of edition 4.

```lean
structure Pair where
  W : Nat
  C : Nat
deriving DecidableEq, Repr
inductive End where
  | returned (v : Value)
  | failed (f : Nat) (args : List Value)
  | cut (r : Refusal)
  | interrupted (i : Interrupt) (outstanding : Pair)
  | malformed
deriving Repr
structure Outcome where
  result : End
  bal : Pair
  trace : List Event
deriving Repr
def step (P : Program) (σ : Schedule) (c : Config) : Next :=
  match plan P c.control c.stack with
  | .move c' k => .go ⟨c', k, c.bal, c.trace⟩
  | .pay s q c' k => pay σ s q c' k c.bal c.trace
  | .halt e => .stop ⟨e, c.bal, c.trace⟩
inductive Reach (P : Program) (σ : Schedule) : Config → Config → Prop where
  | refl (c) : Reach P σ c c
  | step {c c₁ c₂} : step P σ c = .go c₁ → Reach P σ c₁ c₂ → Reach P σ c c₂
def Ends (P : Program) (σ : Schedule) (c : Config) (o : Outcome) : Prop :=
  ∃ c', Reach P σ c c' ∧ step P σ c' = .stop o
def start (input : Value) (allowance : Pair) : Config := ⟨.enter input, [], allowance, []⟩
def Runs (P : Program) (σ : Schedule) (input : Value) (k : Pair) (o : Outcome) : Prop :=
  Ends P σ (start input k) o
```

`Returns P x v p`: with an allowance that covers p every uninterrupted run returns v and pays exactly p; with a smaller one it is cut.

```lean
def Behaves (P : Program) (σ : Schedule) (x : Value) (e : End) (p : Pair) : Prop :=
  ∀ k, ∃ o, Runs P σ x k o ∧ (∀ o', Runs P σ x k o' → o' = o) ∧
    (p ≤ k → o.result = e ∧ total o.trace = p ∧ k = p + o.bal) ∧
    (¬ p ≤ k → ∃ r, o.result = .cut r ∧
      ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C)))
abbrev Returns (P : Program) (x v : Value) (p : Pair) : Prop := Behaves P none x (.returned v) p
```

`plan`, `pay` and the prices (`Run.lean`, `Price.lean` of the base) are the edition's own text and are not repeated here.
