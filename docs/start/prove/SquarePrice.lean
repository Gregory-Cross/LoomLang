import SquareProof
open LoomE3 Generated
namespace Square
set_option linter.unusedSimpArgs false

-- One price for each written event. The recursion is in the argument n.
def bodyPrice : Nat → Pair
  | 0 => ⟨3,0⟩ + (compareQuote 0 0).price
  | n+1 => ⟨8,0⟩ + (compareQuote (n+1) 0).price +
      (subQuote (n+1) 1).price + bodyPrice n +
      (addQuote (n+1) (n+1)).price + (subQuote ((n+1)+(n+1)) 1).price +
      (addQuote (n*n) (2*n+1)).price

def price (n : Nat) : Pair := entryQuote.price + bodyPrice n

-- Computes: the body produces the value with exactly this spent pair.
theorem computesSquare (n : Nat) : Computes program [.nat n] body_square (.nat (n*n)) (bodyPrice n) := by
  induction n with
  | zero =>
    rw [body_square,bodyPrice]
    apply Computes.cast (computes_caseOf (computes_compare (computes_loc (i:=0) rfl) computes_lit) rfl computes_lit)
    apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote] <;> omega
  | succ n ih =>
    rw [body_square,bodyPrice]
    have hsub := computes_sub (P:=program) (env:=[.nat (n+1)]) (s:=⟨"square","smaller"⟩)
      (computes_loc (s:=⟨"square","n2"⟩) (i:=0) rfl)
      (computes_lit (s:=⟨"square","one1"⟩) (v:=.nat 1))
    rw [show n+1-1=n by omega] at hsub
    have hprev := computes_call (f:=0) (s:=⟨"square","previous"⟩)
      (obtains_cons hsub obtains_nil) (d:=definition_square) rfl rfl ih
    have htwice := computes_add (P:=program) (env:=[.nat (n+1)]) (s:=⟨"square","twice"⟩)
      (computes_loc (s:=⟨"square","n3"⟩) (i:=0) rfl)
      (computes_loc (s:=⟨"square","n4"⟩) (i:=0) rfl)
    have hodd := computes_sub (s:=⟨"square","odd"⟩) htwice (computes_lit (s:=⟨"square","one2"⟩) (v:=.nat 1))
    have hh : (n+1)+(n+1)-1=2*n+1 := by omega
    rw [hh] at hodd
    have hsum := computes_add (s:=⟨"square","sum"⟩) hprev hodd
    rw [show n*n+(2*n+1)=(n+1)*(n+1) by simp [Nat.add_mul,Nat.mul_add];omega] at hsum
    apply Computes.cast (computes_caseOf (computes_compare (computes_loc (i:=0) rfl) computes_lit)
      (by simp [analyse,findArm,order,orderOf,show ¬ n+1<0 by omega,show n+1≠0 by omega]) hsum)
    apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega

theorem exactPrice (n : Nat) : Returns program (.nat n) (.nat (n*n)) (price n) :=
  program_returns_whole (d:=definition_square) rfl rfl (computesSquare n)

#print axioms exactPrice
#eval price 0
#eval price 1
#eval price 4
#eval price 7
end Square
