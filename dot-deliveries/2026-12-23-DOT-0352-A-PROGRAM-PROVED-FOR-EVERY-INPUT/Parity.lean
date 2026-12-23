import LoomE3.Admission
import LoomE3.Rules
/- New standalone program. The imported peer files are unchanged. -/
namespace LoomE3.Parity
def at_ (o : String) : Site := ⟨"parity",o⟩
def branch : Expr :=
  .call (at_ "rec") 0 [.prim (at_ "sub") .sub
    (.loc (at_ "n2") 0) (.lit (at_ "two") (.nat 2))]
def body : Expr :=
  .caseOf (at_ "test")
    (.prim (at_ "cmp") .compare (.loc (at_ "n1") 0) (.lit (at_ "one") (.nat 1)))
    order [(0,.lit (at_ "zero") (.nat 0)),(1,.lit (at_ "oneBase") (.nat 1))]
    (some branch)
def program : Program := ⟨[], [⟨"parity",1,.plain body⟩],0⟩
theorem admitted : program.admitted = true := by decide

def testPrice (n : Nat) : Pair := localQuote.price + literalQuote.price + (compareQuote n 1).price
def stepPrice (n : Nat) : Pair := localQuote.price + literalQuote.price + (subQuote n 2).price + callQuote.price
def price : Nat → Pair
  | 0 => testPrice 0 + literalQuote.price
  | 1 => testPrice 1 + literalQuote.price
  | n+2 => testPrice (n+2) + (stepPrice (n+2) + price n)
def fullPrice (n : Nat) : Pair := entryQuote.price + price n

theorem mod_step (n : Nat) : (n+2) % 2 = n % 2 := by omega

theorem computes (n : Nat) : Computes program [.nat n] body (.nat (n % 2)) (price n) := by
  match n with
  | 0 => exact computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl computes_lit
  | 1 => exact computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl computes_lit
  | n+2 =>
    rw [mod_step n]
    exact computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl
      (computes_call (obtains_one (computes_sub (computes_loc rfl) computes_lit)) rfl rfl (computes n))
termination_by n

theorem correct (n : Nat) :
    Price program none (.nat n) (fullPrice n) ∧
    ∀ k o, Runs program none (.nat n) k o → fullPrice n ≤ k →
      o.result = .returned (.nat (n % 2)) ∧ total o.trace = fullPrice n :=
  program_returns rfl rfl (computes n)

theorem testPrice_C (n : Nat) : (testPrice n).C = 2 := by
  unfold testPrice compareQuote
  split <;> rfl

theorem bodyPrice_posC (n : Nat) : 0 < (price n).C := by
  match n with
  | 0 => simp [price,testPrice_C, literalQuote, Quote.price, Quote.known]
  | 1 => simp [price,testPrice_C, literalQuote, Quote.price, Quote.known]
  | n+2 => simp only [price, Pair.add_C, testPrice_C]; omega

theorem fullPrice_posW (n : Nat) : 0 < (fullPrice n).W := by
  simp only [fullPrice,Pair.add_W]
  change 0 < 1 + (price n).W
  omega
theorem fullPrice_posC (n : Nat) : 0 < (fullPrice n).C := by
  simp only [fullPrice,Pair.add_C]
  have h := bodyPrice_posC n
  omega

/-- Useful generic lemma absent as a named result: an insufficient smaller grant
that is componentwise below a sufficient grant must cut. -/
theorem insufficient_cuts {P : Program} {x : Value} {p k : Pair} {o : Outcome}
    (hp : Price P none x p) (h : Runs P none x k o)
    (hk : k ≤ p) (hn : ¬ p ≤ k) : o.result.isCut = true := by
  by_cases hc : o.result.isCut = true
  · exact hc
  · have hfalse : o.result.isCut = false := by cases e : o.result.isCut <;> simp_all
    obtain ⟨o', hr, he, _⟩ := larger_allowance h hfalse hk
    have hfinish : Finishes P none x p :=
      (finishes_iff_covers hp p).2 ⟨Nat.le_refl _, Nat.le_refl _⟩
    obtain ⟨o'', hr', hf⟩ := hfinish
    have eq : o' = o'' := runs_unique hr hr'
    have hfo : o.result.finished = true := by rw [← he,eq]; exact hf
    exact False.elim (hn ((finishes_iff_covers hp k).1 ⟨o,h,hfo⟩))

theorem workShort (n : Nat) (o : Outcome) :
    Runs program none (.nat n) ⟨(fullPrice n).W-1,(fullPrice n).C⟩ o →
      o.result.isCut = true := by
  intro h
  apply insufficient_cuts (correct n).1 h
  · constructor <;> simp <;> omega
  · intro hn
    have hw := hn.1
    have hpos := fullPrice_posW n
    omega

theorem constructionShort (n : Nat) (o : Outcome) :
    Runs program none (.nat n) ⟨(fullPrice n).W,(fullPrice n).C-1⟩ o →
      o.result.isCut = true := by
  intro h
  apply insufficient_cuts (correct n).1 h
  · constructor <;> simp <;> omega
  · intro hn
    have hc := hn.2
    have hpos := fullPrice_posC n
    omega

#print axioms admitted
#print axioms mod_step
#print axioms computes
#print axioms correct
#print axioms testPrice_C
#print axioms bodyPrice_posC
#print axioms fullPrice_posW
#print axioms fullPrice_posC
#print axioms insufficient_cuts
#print axioms workShort
#print axioms constructionShort
end LoomE3.Parity
