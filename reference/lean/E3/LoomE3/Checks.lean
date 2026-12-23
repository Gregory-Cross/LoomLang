import LoomE3.Programs.Sum
import LoomE3.Programs.Gcd
import LoomE3.Programs.Search
import LoomE3.Programs.ParityWrong
import LoomE3.Programs.TupleSumWrong
import LoomE3.Decode
/-
Small cases, decided by Lean at build time: programs that the checks before entry must accept or refuse,
the clauses of matching and case analysis, and the claims on the five programs, two of them in full.
-/
namespace LoomE3.Checks

def s : Site := ⟨"d", "n"⟩
def one (e : Expr) : Program := ⟨[], [⟨"d", 1, .plain e⟩], 0⟩
def lit0 : Expr := .lit s (.nat 0)
def analysis : Expr := .caseOf s (.loc s 0) option [] (some lit0)

example : Sum.program.enters none (.nat 3) = true := by decide
example : Gcd.program.enters none (.tuple [.nat 3, .nat 0]) = true := by decide
example : Search.program.enters none (.tuple [.nat 3, Search.encode [1, 3]]) = true := by decide
example : Search.program.inA3a = false := by decide
example : Sum.program.inA3a = false := by decide
example : (one (.len s lit0)).inA3a = true := by decide

-- an analysis as operand of a primitive, bare and through a let; not through a tuple
example : (one analysis).screened = true := by decide
example : (one (.len s analysis)).screened = false := by decide
example : (one (.prim s .add lit0 (.letIn s lit0 analysis))).screened = false := by decide
example : (one (.len s (.tup s [analysis]))).screened = true := by decide
-- `enters` asks for each of its parts: program, input, operands, schedule
example : (one lit0).enters none (.nat 3) = true := by decide
example : (one (.loc s 1)).enters none (.nat 3) = false := by decide
example : (one lit0).enters none (.case ⟨"colour", 3⟩ 1 .empty) = false := by decide
example : (one lit0).enters none (.tuple [.nat 1, .case option 5 .empty]) = false := by decide
example : (one (.len s analysis)).enters none (.nat 3) = false := by decide
example : (one lit0).enters (some ⟨s, 0, .hold, "x"⟩) (.nat 3) = false := by decide
-- the same in a definition that is not reached, and in one that is
example : (Program.mk [] [⟨"d", 1, .plain lit0⟩, ⟨"e", 1, .plain (.len s analysis)⟩] 0).screened = true := by decide
example : (Program.mk [] [⟨"d", 1, .plain (.call s 1 [lit0])⟩, ⟨"e", 1, .plain (.len s analysis)⟩] 0).screened
    = false := by decide

-- refused programs
example : (one (.loc s 1)).admitted = false := by decide
example : (one (.call s 0 [])).admitted = false := by decide
example : (one (.call s 0 [lit0, lit0])).admitted = false := by decide
example : (one (.cas s ⟨"a", 1⟩ 0 lit0)).admitted = false := by decide
example : (one (.cas s option 2 lit0)).admitted = false := by decide
example : (one (.caseOf s lit0 option [(1, lit0)] none)).admitted = false := by decide
example : (one (.caseOf s lit0 option [(1, lit0), (1, lit0)] (some lit0))).admitted = false := by decide
example : (one (.caseOf s lit0 option [(1, lit0), (0, lit0)] none)).admitted = true := by decide
example : (Program.mk [⟨"option", 2⟩] [⟨"d", 1, .plain lit0⟩] 0).admitted = false := by decide
example : (Program.mk [] [⟨"d", 1, .ruled [⟨[.var], lit0⟩]⟩] 0).admitted = false := by decide
example : (Value.case option 5 .empty).ok (one lit0) = false := by decide

-- schedules
example : (one lit0).scheduleOk (some ⟨s, 0, .hold, "x"⟩) = false := by decide
example : (one lit0).scheduleOk (some ⟨s, 1, .hold, "x"⟩) = true := by decide
example : (one lit0).scheduleOk (some ⟨⟨"d", "entry"⟩, 1, .hold, "x"⟩) = true := by decide
example : (one lit0).scheduleOk (some ⟨⟨"d", "m"⟩, 1, .hold, "x"⟩) = false := by decide

/-! Matching and analysis. Each clause of the pages has a case of its own here, since a comparison of runs
can miss a clause that its starts do not reach. Expected answers are from MATCH.md and ANALYSIS.md. -/

def a3 : Choice := ⟨"a", 3⟩
def n (k : Nat) : Value := .nat k

-- a variable takes any value; a constructor needs the same name, count and number
example : Pattern.var.fit (n 5) = some [n 5] := rfl
example : (Pattern.con1 a3 1 .var).fit (.case a3 1 (n 5)) = some [n 5] := rfl
example : (Pattern.con1 a3 1 .var).fit (.case a3 2 (n 5)) = none := rfl
example : (Pattern.con1 a3 1 .var).fit (.case ⟨"b", 3⟩ 1 (n 5)) = none := rfl
example : (Pattern.con1 a3 1 .var).fit (.case ⟨"a", 2⟩ 1 (n 5)) = none := rfl
example : (Pattern.con1 a3 1 .var).fit (n 1) = none := rfl
example : (Pattern.con1 a3 1 .var).fit (.tuple [n 1]) = none := rfl
-- without a child it needs the empty tuple
example : (Pattern.con0 a3 1).fit (.case a3 1 .empty) = some [] := rfl
example : (Pattern.con0 a3 1).fit (.case a3 1 (n 0)) = none := rfl
example : (Pattern.con0 a3 1).fit (.case a3 1 (.tuple [n 0])) = none := rfl
example : (Pattern.con0 a3 1).fit (.case a3 0 .empty) = none := rfl
example : (Pattern.con0 a3 1).fit (.case ⟨"a", 2⟩ 1 .empty) = none := rfl
example : (Pattern.con0 a3 1).fit .empty = none := rfl
-- depth two, and the whole head in order of the parameters
example : (Pattern.con1 a3 0 (.con1 option 1 .var)).fit (.case a3 0 (.case option 1 (n 7))) = some [n 7] := rfl
example : (Pattern.con1 a3 0 (.con1 option 1 .var)).fit (.case a3 0 (.case option 0 (n 7))) = none := rfl
example : fitHead [.var, .con0 a3 1, .var] [n 1, .case a3 1 .empty, n 2] = some [n 1, n 2] := rfl
example : fitHead [.var, .con0 a3 1, .var] [n 1, .case a3 2 .empty, n 2] = none := rfl
-- the first rule that matches, not a later one; none if none matches
example : (firstMatch [⟨[.con0 a3 1], .loc s 0⟩, ⟨[.var], .loc s 1⟩, ⟨[.var], .loc s 2⟩] [n 1]).map Prod.snd
    = some (.loc s 1) := rfl
example : firstMatch [⟨[.con0 a3 1], .loc s 0⟩, ⟨[.con0 a3 2], .loc s 1⟩] [n 1] = none := rfl

-- analysis: branch with the payload bound innermost, else in the old environment, outside none
def arms : List (Nat × Expr) := [(2, .loc s 0), (0, .loc s 1)]
example : analyse [n 9] a3 arms (some lit0) (.case a3 0 (n 4)) = some (.eval [n 4, n 9] (.loc s 1)) := rfl
example : analyse [n 9] a3 arms (some lit0) (.case a3 2 (n 4)) = some (.eval [n 4, n 9] (.loc s 0)) := rfl
example : analyse [n 9] a3 arms (some lit0) (.case a3 1 (n 4)) = some (.eval [n 9] lit0) := rfl
example : analyse [n 9] a3 arms (some lit0) (.case ⟨"a", 2⟩ 0 (n 4)) = some (.ret .none) := rfl
example : analyse [n 9] a3 arms (some lit0) (.case ⟨"b", 3⟩ 0 (n 4)) = some (.ret .none) := rfl
example : analyse [n 9] a3 arms (some lit0) (n 0) = some (.ret .none) := rfl
example : analyse [n 9] a3 arms (some lit0) (.tuple [n 0]) = some (.ret .none) := rfl

/-! The claims on two programs, written out for two numbers W and C of allowance, without the words `Behaves`, `Returns`
and `Solves`. So a weaker meaning of one of these words is noticed here. -/

example (n W C : Nat) :
    let F := Parity.fullPrice n
    let o := outcome Parity.program none (.nat n) ⟨W, C⟩
    Parity.program.enters none (.nat n) = true ∧
    (F.W ≤ W ∧ F.C ≤ C → o.result = .returned (.nat (n % 2)) ∧ total o.trace = F ∧ W = F.W + o.bal.W ∧ C = F.C + o.bal.C) ∧
    (W < F.W ∨ C < F.C → o.result.isCut = true) := by
  obtain ⟨h₀, h⟩ := Parity.solves.2 n
  obtain ⟨h₁, h₂⟩ := behaves_iff.1 h ⟨W, C⟩
  refine ⟨h₀, fun hk => ?_, fun hk => ?_⟩
  · obtain ⟨a, b, c⟩ := h₁ hk
    exact ⟨a, b, congrArg Pair.W c, congrArg Pair.C c⟩
  · obtain ⟨r, hr, _⟩ := h₂ (fun hc => by have h₃ := hc.1; have h₄ := hc.2; simp only at h₃ h₄; omega)
    rw [hr]; rfl

example (l : List Nat) (W C : Nat) :
    let G := TupleSum.fullPrice (l.map .nat)
    let o := outcome TupleSum.program none (.tuple (l.map .nat)) ⟨W, C⟩
    TupleSum.program.enters none (.tuple (l.map .nat)) = true ∧
    (G.W ≤ W ∧ G.C ≤ C → o.result = .returned (.nat l.sum) ∧ total o.trace = G ∧ W = G.W + o.bal.W ∧ C = G.C + o.bal.C) ∧
    (W < G.W ∨ C < G.C → o.result.isCut = true) := by
  obtain ⟨h₀, h⟩ := TupleSum.solves.2 l
  obtain ⟨h₁, h₂⟩ := behaves_iff.1 h ⟨W, C⟩
  refine ⟨h₀, fun hk => ?_, fun hk => ?_⟩
  · obtain ⟨a, b, c⟩ := h₁ hk
    exact ⟨a, b, congrArg Pair.W c, congrArg Pair.C c⟩
  · obtain ⟨r, hr, _⟩ := h₂ (fun hc => by have h₃ := hc.1; have h₄ := hc.2; simp only at h₃ h₄; omega)
    rw [hr]; rfl

-- the other claims, word for word: a claim that is weakened in its own file no longer fits here
example (n : Nat) : Returns Sum.program (.nat n) (.nat (Sum.sumTo n)) (entryQuote.price + Sum.price n) := (Sum.solves.2 n).2
example (a b : Nat) : Returns Gcd.program (.tuple [.nat a, .nat b]) (.nat (Nat.gcd a b))
    (entryQuote.price + Gcd.entryPrice a b) := (Gcd.solves.2 (a, b)).2
example (x : Nat) (l : List Nat) : Returns Search.program (.tuple [.nat x, Search.encode l])
    (Search.answer (l.idxOf? x)) (entryQuote.price + Search.entryPrice x l) := (Search.solves.2 (x, l)).2
example (x : Value) (hx : ∀ n, x ≠ .nat n) : Returns Parity.program x .none ⟨6, 0⟩ := Parity.not_a_number hx
example (x : Value) (hx : ∀ vs, x ≠ .tuple vs) : Returns TupleSum.program x .none ⟨11 + x.h, 0⟩ := TupleSum.not_a_tuple hx
example (vs : List Value) (hx : ∃ v ∈ vs, ∀ n, v ≠ .nat n) :
    Returns TupleSum.program (.tuple vs) .none (TupleSum.fullPrice vs) := TupleSum.not_all_numbers vs hx
example (l : List Nat) :
    let m := l.length; let L := bits m; let B := bits l.sum
    (TupleSum.fullPrice (l.map .nat)).W ≤ m * (23 + 10 * L + 5 * B + 4 * (bits (4 * L + 4) + bits (2 * L + 6) + bits (4 * B + 4))) +
      (13 + 5 * L + 4 * bits (4 * L + 4)) ∧
    (TupleSum.fullPrice (l.map .nat)).C ≤ m * (2 * L + B + 2) + (L + 2) := TupleSum.price_bound l
example (n : Nat) : Parity.fullPrice n = ⟨28 + sumFrom1 (fun j => 5 * (bits j + 1) + 14 +
    4 * (bits (2 * (bits j + 1) + 6) + bits (2 * (bits j + 1) + 8))) (n / 2), 2 + sumFrom1 Parity.visitCons (n / 2)⟩ :=
  Parity.fullPrice_sum n
example (n : Nat) (hn : 2 ≤ n) : (Parity.fullPrice n).C + 2 ^ bits (n / 2) = n / 2 * bits (n / 2) + 3 * (n / 2) + 3 :=
  Parity.construction_closed n hn

example (x n : Nat) : Behaves Search.program none (.tuple [.nat x, .nat n]) (.failed 1 [.nat x, .nat n, .nat 0])
    (entryQuote.price + (Search.field 0 + (Search.field 1 + Search.lit) + callQuote.price)) := Search.fails_whole x n

-- the theorems behind `Behaves`, for every schedule
example (P : Program) (σ : Schedule) (x : Value) (k p : Pair) (o : Outcome) (hp : Price P σ x p) (h : Runs P σ x k o) :
    o.result.isCut = true ↔ ¬ p ≤ k := cut_iff_short hp h
example (P : Program) (σ : Schedule) (x : Value) (k p : Pair) (o : Outcome) (r : Refusal) (hp : Price P σ x p)
    (h : Runs P σ x k o) (hr : o.result = .cut r) :
    (r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C) := cut_axis hp h hr
example (P : Program) (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (h : Runs P σ x k o)
    (hf : o.result.finished = true) : Behaves P σ x o.result (total o.trace) := behaves_of_finished h hf

-- the checks before entry, for the three programs whose claims stand above without them
example (n : Nat) : Sum.program.enters none (.nat n) = true := (Sum.solves.2 n).1
example (a b : Nat) : Gcd.program.enters none (.tuple [.nat a, .nat b]) = true := (Gcd.solves.2 (a, b)).1
example (x : Nat) (l : List Nat) : Search.program.enters none (.tuple [.nat x, Search.encode l]) = true :=
  (Search.solves.2 (x, l)).1

-- what "computes the greatest common divisor" means, without one word of `Refused.lean` or `Rules.lean`: some allowance is
-- enough, and with any allowance, under any schedule, no other value and no other end of its own comes out
example (a b : Nat) : ∃ W C, (outcome Gcd.program none (.tuple [.nat a, .nat b]) ⟨W, C⟩).result = .returned (.nat (Nat.gcd a b)) := by
  obtain ⟨k, o, ho, hr⟩ := ((exists_solves_iff.1 ⟨_, Gcd.solves⟩).2 (a, b)).2
  exact ⟨k.W, k.C, by rw [runs_iff.1 ho]; exact hr⟩
example (a b W C : Nat) (σ : Schedule) : match (outcome Gcd.program σ (.tuple [.nat a, .nat b]) ⟨W, C⟩).result with
    | .returned v => v = .nat (Nat.gcd a b)
    | .cut _ | .interrupted _ _ => True
    | .failed _ _ | .malformed => False := by
  rcases Gcd.solves.any_run (a, b) (σ := σ) (k := ⟨W, C⟩) (runs_iff.2 rfl) with ⟨_, h, _⟩ | ⟨_, _, h⟩ | ⟨_, _, h⟩ <;> simp only [h]

-- the theorems that nothing above uses in full, word for word
example {A : Type} (P : Program) (enc f : A → Value) (p : A → Pair) (h : Solves P enc f p) (a : A) (σ : Schedule) (k : Pair) (o : Outcome)
    (ho : Runs P σ (enc a) k o) : (p a ≤ k ∧ o.result = .returned (f a) ∧ total o.trace = p a) ∨
      (¬ p a ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out := h.any_run a ho
example {A : Type} (P : Program) (enc f : A → Value) : (∃ p, Solves P enc f p) ↔ Nonempty A ∧ ∀ a, P.enters none (enc a) = true ∧
    ∃ k o, Runs P none (enc a) k o ∧ o.result = .returned (f a) := exists_solves_iff
example (P : Program) (x : Value) (d : Def) (e : Expr) (k : Pair) (o : Outcome) (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e)
    (hk : 1 ≤ k.W) : Runs P none x k o ↔
      Ends P none ⟨.eval [x] e, [], ⟨k.W - 1, k.C⟩, [⟨P.entrySite, 1, .topEntry, 1, 0⟩]⟩ o := runs_iff_body hd hb hk
example (P : Program) (x : Value) (d : Def) (e : Expr) (k : Pair) (o : Outcome) (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e)
    (h : Runs P none x k o) (hf : o.result.finished = true) : 1 ≤ k.W ∧ Ends P none (bodyStart P x e k) o := finished_enters_body hd hb h hf
example (bytes : ByteArray) (d : Decode.Document) (h : Decode.documentOfBytes bytes = .ok d) :
    ∃ text : String, text.toUTF8 = bytes ∧ Decode.document text = .ok d := Decode.documentOfBytes_ok h

-- without an input there is no claim
example (P : Program) (enc f : Empty → Value) (p : Empty → Pair) : ¬ Solves P enc f p := fun h => h.1.elim (nomatch ·)

-- prices as numbers, reckoned by hand from the table of the edition
example : Parity.fullPrice 0 = ⟨28, 2⟩ := by decide
example : Parity.fullPrice 2 = ⟨84, 5⟩ := by decide
example : TupleSum.fullPrice [] = ⟨34, 3⟩ := by decide
example : TupleSum.fullPrice [.nat 7] = ⟨128, 10⟩ := by decide

-- `Behaves` also fits two ends that have no price: a local that nothing binds, and a stop before the quote of the entry
example : Behaves (one (.loc s 1)) none (n 1) .malformed ⟨1, 0⟩ := behaves_iff.2 fun ⟨W, C⟩ => by
  cases W with
  | zero =>
    rw [show outcome (one (.loc s 1)) none (n 1) ⟨0, C⟩ = _ from run_stop rfl]
    exact ⟨fun h => absurd (show 1 ≤ 0 from h.1) (by decide), fun _ => ⟨_, rfl, .inl ⟨rfl, Nat.zero_lt_one⟩⟩⟩
  | succ W =>
    rw [show outcome (one (.loc s 1)) none (n 1) ⟨W + 1, C⟩ = _ from (run_go rfl).trans ((run_go rfl).trans (run_stop rfl))]
    exact ⟨fun _ => ⟨rfl, rfl, Pair.ext' (Nat.add_comm W 1) (Nat.zero_add C).symm⟩,
      fun h => absurd ⟨Nat.le_add_left 1 W, Nat.zero_le C⟩ h⟩
example : Behaves (one (.loc s 0)) (some ⟨⟨"d", "entry"⟩, 1, .beforeQuote, "x"⟩) (n 1)
    (.interrupted ⟨⟨"d", "entry"⟩, 1, .beforeQuote, "x"⟩ ⟨0, 0⟩) ⟨0, 0⟩ := behaves_iff.2 fun k => by
  rw [show outcome (one (.loc s 0)) (some ⟨⟨"d", "entry"⟩, 1, .beforeQuote, "x"⟩) (n 1) k = _ from run_stop rfl]
  exact ⟨fun _ => ⟨rfl, rfl, Pair.ext' (Nat.zero_add _).symm (Nat.zero_add _).symm⟩,
    fun h => absurd ⟨Nat.zero_le _, Nat.zero_le _⟩ h⟩

-- an interruption under the hold of the entry: with no e and p does the program behave so
example : ¬ ∃ e p, Behaves (one (.loc s 0)) (some ⟨⟨"d", "entry"⟩, 1, .hold, "x"⟩) (n 1) e p := by
  rintro ⟨e, p, h⟩
  have hs : ∀ k : Pair, 1 ≤ k.W → outcome (one (.loc s 0)) (some ⟨⟨"d", "entry"⟩, 1, .hold, "x"⟩) (n 1) k =
      ⟨.interrupted ⟨⟨"d", "entry"⟩, 1, .hold, "x"⟩ ⟨1, 0⟩, k, []⟩ := by
    intro ⟨W, C⟩ hk
    obtain ⟨w, rfl⟩ : ∃ w, W = w + 1 := ⟨W - 1, by simp only at hk; omega⟩
    exact run_stop rfl
  -- with enough allowance nothing is paid, so p would be (0,0); but without allowance the run is refused
  have h₁ := (behaves_iff.1 h ⟨p.W + 1, p.C⟩).1 ⟨Nat.le_succ _, Nat.le_refl _⟩
  rw [hs _ (Nat.le_add_left ..)] at h₁
  obtain ⟨he, hp, _⟩ := h₁
  simp only [total] at hp
  subst hp he
  have h₂ := (behaves_iff.1 h ⟨0, 0⟩).1 ⟨Nat.le_refl _, Nat.le_refl _⟩
  have h₃ : (outcome (one (.loc s 0)) (some ⟨⟨"d", "entry"⟩, 1, .hold, "x"⟩) (n 1) ⟨0, 0⟩).result.isCut = true := by
    rw [show outcome (one (.loc s 0)) (some ⟨⟨"d", "entry"⟩, 1, .hold, "x"⟩) (n 1) ⟨0, 0⟩ = _ from run_stop rfl]
    rfl
  rw [h₂.1] at h₃; cases h₃

end LoomE3.Checks
